"""Mind: Ember's language model, and how it learns into its own weights.

* ``generate`` streams an answer for a single prompt. There is no chat history
  and no notes in the context: whatever Ember knows has to be in the weights.
  A ``threading.Event`` interrupts it mid-sentence.
* ``learn`` pauses everything, attaches a fresh LoRA adapter, trains it on the
  lessons, merges it into the base weights and saves the merged model. Then
  the adapter is gone and the knowledge lives in the model itself.

Weights live in ``<home>/brain_<fingerprint>/``; on restart Ember loads its own
grown weights instead of the base model.
"""
from __future__ import annotations

import logging
import random
import shutil
import threading
from pathlib import Path
from typing import Callable, Iterator

from .teach import format_pair, format_prompt

log = logging.getLogger("ember.mind")


class Mind:
    def __init__(self, base_model: str, weights_dir: Path, seed: int = 0):
        self.base_model = base_model
        self.weights_dir = Path(weights_dir)
        self.seed = seed
        self.lock = threading.RLock()      # one thing at a time: think or learn
        self.model = None
        self.tok = None
        self.error: str | None = None
        self.device = "cpu"
        self.load()

    @property
    def available(self) -> bool:
        return self.model is not None

    @property
    def source(self) -> str:
        return str(self.weights_dir) if (self.weights_dir / "config.json").exists() else self.base_model

    def load(self) -> None:
        try:
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer  # type: ignore
        except ImportError as e:
            self.error = f"transformers is not installed ({e})"
            return
        try:
            src = self.source
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
            self.tok = AutoTokenizer.from_pretrained(src)
            if self.tok.pad_token is None:
                self.tok.pad_token = self.tok.eos_token
            self.model = AutoModelForCausalLM.from_pretrained(src, dtype=torch.float32).to(self.device)
            self.model.eval()
            log.info("mind loaded from %s", src)
        except Exception as e:  # no network, bad name...: Ember lives on without words
            self.model = self.tok = None
            self.error = f"could not load {self.base_model}: {e}"
            log.warning(self.error)

    # --- thinking ------------------------------------------------------------
    def generate(self, prompt: str, stop: threading.Event, temperature: float = 0.8,
                 max_new_tokens: int = 120) -> Iterator[str]:
        """Yield the answer piece by piece. Setting ``stop`` interrupts it."""
        if not self.available:
            yield "…"
            return
        from transformers import StoppingCriteria, StoppingCriteriaList, TextIteratorStreamer

        class _Stop(StoppingCriteria):
            def __call__(self, input_ids, scores, **kw):
                return stop.is_set()

        with self.lock:
            enc = self.tok(format_prompt(prompt), return_tensors="pt").to(self.device)
            streamer = TextIteratorStreamer(self.tok, skip_prompt=True, skip_special_tokens=True)
            kwargs = dict(**enc, max_new_tokens=max_new_tokens, streamer=streamer,
                          do_sample=temperature > 0, temperature=max(0.05, temperature), top_p=0.92,
                          repetition_penalty=1.15, pad_token_id=self.tok.pad_token_id,
                          stopping_criteria=StoppingCriteriaList([_Stop()]))
            if temperature <= 0:
                kwargs.pop("temperature"), kwargs.pop("top_p")
            t = threading.Thread(target=lambda: self._run_generate(kwargs), daemon=True)
            t.start()
            try:
                yield from self._stream(streamer, stop)
            finally:
                stop.set()     # a closed consumer interrupts generation too
                t.join()

    @staticmethod
    def _stream(streamer, stop: threading.Event) -> Iterator[str]:
        said = ""          # answer so far, leading whitespace stripped
        for piece in streamer:
            if stop.is_set():
                continue          # drain the streamer so the thread can finish
            body = (said + piece).lstrip() if not said else said + piece
            # one turn only: stop where the model starts a new line or a new speaker
            cuts = [i for i in (body.find("\n"), body.find("User:")) if i >= 0]
            if cuts:
                body = body[:min(cuts)]
                stop.set()
            if len(body) > len(said):
                yield body[len(said):]
            said = body

    def _run_generate(self, kwargs) -> None:
        import torch
        with torch.no_grad():
            self.model.generate(**kwargs)

    # --- learning ------------------------------------------------------------
    def learn(self, pairs: list[tuple[str, str]], epochs: int = 6, lr: float = 1e-3,
              progress: Callable[[float, float], None] | None = None) -> float | None:
        """Pause, train a LoRA on ``pairs``, merge it into the weights, save. Returns the last loss."""
        if not self.available or not pairs:
            return None
        import torch
        from peft import LoraConfig, get_peft_model  # type: ignore

        with self.lock:
            rng = random.Random(self.seed + len(pairs))
            examples = [self._encode(p, a) for p, a in pairs]
            examples = [e for e in examples if e is not None]
            if not examples:
                return None
            cfg = LoraConfig(r=16, lora_alpha=32, lora_dropout=0.0, target_modules="all-linear",
                             task_type="CAUSAL_LM")
            peft_model = get_peft_model(self.model, cfg)
            peft_model.train()
            opt = torch.optim.AdamW([p for p in peft_model.parameters() if p.requires_grad], lr=lr)
            total = epochs * len(examples)
            step, loss_val = 0, 0.0
            for _ in range(epochs):
                rng.shuffle(examples)
                for ids, labels in examples:
                    out = peft_model(input_ids=ids, labels=labels)
                    out.loss.backward()
                    torch.nn.utils.clip_grad_norm_(peft_model.parameters(), 1.0)
                    opt.step()
                    opt.zero_grad()
                    step += 1
                    loss_val = float(out.loss.detach())
                    if progress:
                        progress(step / total, loss_val)
            self.model = peft_model.merge_and_unload()
            self.model.eval()
            self.save()
            return loss_val

    def _encode(self, prompt: str, answer: str):
        import torch
        p_text, a_text = format_pair(prompt, answer)
        p_ids = self.tok(p_text, add_special_tokens=False)["input_ids"] if p_text else []
        a_ids = self.tok(a_text, add_special_tokens=False)["input_ids"]
        if self.tok.eos_token_id is not None:
            a_ids = a_ids + [self.tok.eos_token_id]
        ids = (p_ids + a_ids)[:256]
        labels = ([-100] * len(p_ids) + a_ids)[:256]
        if all(l == -100 for l in labels):
            return None
        return (torch.tensor([ids], device=self.device), torch.tensor([labels], device=self.device))

    def save(self) -> None:
        tmp = self.weights_dir.with_name(self.weights_dir.name + ".tmp")
        old = self.weights_dir.with_name(self.weights_dir.name + ".old")
        shutil.rmtree(tmp, ignore_errors=True)
        self.model.save_pretrained(tmp, safe_serialization=True)
        self.tok.save_pretrained(tmp)
        if self.weights_dir.exists():
            shutil.rmtree(old, ignore_errors=True)
            self.weights_dir.rename(old)
        tmp.rename(self.weights_dir)
        shutil.rmtree(old, ignore_errors=True)
