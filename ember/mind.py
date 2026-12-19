"""Mind: Ember's language model, and how it learns into its own weights.

* ``generate`` streams an answer for a single prompt. There is no chat history
  and no notes in the context: whatever Ember knows has to be in the weights.
  A ``threading.Event`` interrupts it mid-sentence.
* ``learn`` pauses everything, attaches a fresh LoRA adapter, trains it on the
  lessons, merges it into the base weights and saves the merged model. Then
  the adapter is gone and the knowledge lives in the model itself.

Weights live in ``<home>/brain_<fingerprint>/``; on restart Ember loads its own
grown weights instead of the base model.

Two kinds of brain:

* ``newborn`` (default): a tiny model born from scratch (``newborn.py``). It is
  small enough to train every weight directly, so ``learn`` and ``fit`` update
  the whole model, no adapter needed.
* any Hugging Face causal LM (e.g. ``HuggingFaceTB/SmolLM2-135M``): Ember
  starts "older", already speaking. Learning goes through LoRA + merge.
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
    def __init__(self, base_model: str, weights_dir: Path, seed: int = 0, size: str = "tiny"):
        self.base_model = base_model
        self.size = size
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

    @property
    def full_train(self) -> bool:
        """Small brains train every weight; big pretrained ones go through LoRA."""
        return self.model is not None and sum(p.numel() for p in self.model.parameters()) < 60_000_000

    def load(self) -> None:
        try:
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer  # type: ignore
        except ImportError as e:
            self.error = f"transformers is not installed ({e})"
            return
        try:
            if self.base_model == "newborn" and not (self.weights_dir / "config.json").exists():
                from .newborn import build_newborn
                build_newborn(self.weights_dir, self.seed, self.size)   # born: random weights, no words
            src = self.source
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
            self.tok = AutoTokenizer.from_pretrained(src)
            if self.tok.pad_token is None:
                self.tok.pad_token = self.tok.eos_token
            self.model = AutoModelForCausalLM.from_pretrained(src, dtype=torch.float32).to(self.device)
            self.model.eval()
            log.info("beyin yüklendi: %s", src)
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
              progress: Callable[[float, float], None] | None = None,
              stop: threading.Event | None = None) -> float | None:
        """Pause, train a LoRA on ``pairs``, merge it into the weights, save. Returns the last loss.

        If ``stop`` is set, it finishes the step it is on, merges and saves what it has."""
        if not self.available or not pairs:
            return None
        if self.full_train:
            rng = random.Random(self.seed + len(pairs))
            pairs = list(pairs)
            return self.fit(lambda: rng.choice(pairs), steps=max(1, epochs * len(pairs) // 4 + 1),
                            lr=lr, progress=progress, stop=stop)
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
                    if stop is not None and stop.is_set():
                        break
                    out = peft_model(input_ids=ids, labels=labels)
                    out.loss.backward()
                    if stop is not None and stop.is_set():   # a startle mid-step: nothing is written
                        opt.zero_grad()
                        break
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

    def fit(self, sample: Callable[[], tuple[str, str]], steps: int, lr: float = 1e-3,
            progress: Callable[[float, float], None] | None = None, stop: threading.Event | None = None,
            batch: int = 8, seconds: float | None = None, save: bool = True) -> float | None:
        """Train every weight on pairs drawn from ``sample`` (a prompt of "" is plain text).

        Runs ``steps`` steps, or until ``seconds`` have passed if given. Used for the
        newborn brain: hearing language, learning facts, the fast-grow run.
        """
        if not self.available:
            return None
        import time

        import torch
        loss_val = None
        with self.lock:
            self.model.train()
            if getattr(self, "_opt", None) is None or self._opt_lr != lr:
                self._opt = torch.optim.AdamW(self.model.parameters(), lr=lr, weight_decay=0.01)
                self._opt_lr = lr
            opt = self._opt
            t0, step = time.time(), 0
            while True:
                if stop is not None and stop.is_set():
                    break
                if seconds is None and step >= steps:
                    break
                if seconds is not None and time.time() - t0 >= seconds:
                    break
                encoded = [e for e in (self._encode(*sample()) for _ in range(batch)) if e is not None]
                if not encoded:
                    continue
                width = max(e[0].shape[1] for e in encoded)
                pad = self.tok.pad_token_id
                ids = torch.full((len(encoded), width), pad, dtype=torch.long, device=self.device)
                labels = torch.full((len(encoded), width), -100, dtype=torch.long, device=self.device)
                mask = torch.zeros((len(encoded), width), dtype=torch.long, device=self.device)
                for i, (x, y) in enumerate(encoded):
                    n = x.shape[1]
                    ids[i, :n], labels[i, :n], mask[i, :n] = x[0], y[0], 1
                out = self.model(input_ids=ids, attention_mask=mask, labels=labels)
                out.loss.backward()
                if stop is not None and stop.is_set():       # a startle mid-step: nothing is written
                    opt.zero_grad()
                    break
                torch.nn.utils.clip_grad_norm_(self.model.parameters(), 1.0)
                opt.step()
                opt.zero_grad()
                step += 1
                loss_val = float(out.loss.detach())
                if progress:
                    frac = (time.time() - t0) / seconds if seconds else step / max(1, steps)
                    progress(min(1.0, frac), loss_val)
            self.model.eval()
            if save and step:
                self.save()
        return loss_val

    def vector(self, text: str) -> list[float] | None:
        """A rough vector for ``text``: the mean of its tokens' input embeddings."""
        if not self.available or not text.strip():
            return None
        import torch
        ids = self.tok(text, add_special_tokens=False)["input_ids"][:64]
        if not ids:
            return None
        with torch.no_grad():
            emb = self.model.get_input_embeddings().weight
            return emb[torch.tensor(ids, device=emb.device)].float().mean(0).cpu().tolist()

    def avoid(self, text: str, steps: int = 4, lr: float = 1e-4) -> float | None:
        """Make ``text`` less likely to come out of the weights (unlikelihood:
        minimise -log(1 - p) of its tokens). Only for a brain Ember trains all of."""
        if not self.available or not getattr(self, "full_train", False):
            return None
        import torch
        ids = self.tok(text, add_special_tokens=False)["input_ids"]
        if self.tok.bos_token_id is not None:
            ids = [self.tok.bos_token_id] + ids
        if len(ids) < 2:
            return None
        x = torch.tensor([ids], device=self.device)
        loss_val = None
        with self.lock:
            self.model.train()
            opt = torch.optim.SGD(self.model.parameters(), lr=lr)
            for _ in range(steps):
                logits = self.model(input_ids=x).logits[0, :-1].float()
                p = torch.softmax(logits, -1).gather(1, x[0, 1:, None]).squeeze(1)
                loss = -torch.log((1.0 - p).clamp_min(1e-6)).mean()
                loss.backward()
                torch.nn.utils.clip_grad_norm_(self.model.parameters(), 1.0)
                opt.step()
                opt.zero_grad()
                loss_val = float(loss.detach())
            self.model.eval()
            self.save()
        return loss_val

    def loss(self, prompt: str, answer: str) -> float | None:
        """Ember's surprise at an answer: the model's loss on it, without learning."""
        if not self.available:
            return None
        import torch
        enc = self._encode(prompt, answer)
        if enc is None:
            return None
        with self.lock, torch.no_grad():
            self.model.eval()
            return float(self.model(input_ids=enc[0], labels=enc[1]).loss)

    def surprise(self, context: str, text: str) -> float | None:
        """How unexpected ``text`` is right after ``context``: the mean surprise
        (negative log probability) of its tokens. Expecting "8" and hearing "7" is high."""
        if not self.available or not text:
            return None
        import torch
        c_ids = self.tok(context, add_special_tokens=False)["input_ids"] if context else []
        t_ids = self.tok(text, add_special_tokens=False)["input_ids"]
        if self.tok.bos_token_id is not None and not c_ids:
            c_ids = [self.tok.bos_token_id]
        if not c_ids:                       # nothing to predict the first token from
            c_ids, t_ids = t_ids[:1], t_ids[1:]
        if not t_ids:
            return None
        ids = (c_ids + t_ids)[-256:]
        n = min(len(t_ids), len(ids) - 1)
        labels = [-100] * (len(ids) - n) + ids[-n:]
        with self.lock, torch.no_grad():
            self.model.eval()
            out = self.model(input_ids=torch.tensor([ids], device=self.device),
                             labels=torch.tensor([labels], device=self.device))
        return float(out.loss)

    def continue_text(self, text: str, max_new_tokens: int = 24, temperature: float = 0.7) -> str:
        """Let the weights go on from ``text`` (no prompt format around it), one line."""
        if not self.available:
            return ""
        import torch
        with self.lock, torch.no_grad():
            self.model.eval()
            enc = self.tok(text, return_tensors="pt", add_special_tokens=False).to(self.device)
            out = self.model.generate(**enc, max_new_tokens=max_new_tokens, do_sample=True,
                                      temperature=temperature, top_p=0.92, repetition_penalty=1.15,
                                      pad_token_id=self.tok.pad_token_id)
        new = self.tok.decode(out[0, enc["input_ids"].shape[1]:], skip_special_tokens=True)
        return new.split("\n")[0]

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
        record = self.weights_dir / "neurons.json"      # what grew when (growth.py) lives beside the weights
        if record.exists():
            shutil.copy2(record, tmp / record.name)
        if self.weights_dir.exists():
            shutil.rmtree(old, ignore_errors=True)
            self.weights_dir.rename(old)
        tmp.rename(self.weights_dir)
        shutil.rmtree(old, ignore_errors=True)
