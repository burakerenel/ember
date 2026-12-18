"""A window into Ember's mind, read live from the running model. Nothing is stored.

Two views:

* **Concept map.** The words Ember's own weights expect most (the model's next
  word after a few plain openings, read in one forward pass each) placed by
  meaning. No list of lessons is read: if a word is on the map, it is because
  the weights put it there. Each word's vector is the model's
  own last hidden state for that word, so the map is what Ember's weights make
  of the word right now. Two words that sit close have vectors that point the
  same way; each word is linked to its nearest neighbours. "Sure" is how well
  Ember expects the word: the model's average probability of its tokens. A
  newborn's map is a scatter; as it learns, related words move together.
* **Layers.** While Ember thinks, every layer's output for the newest token is
  caught with a forward hook and reduced to a row of cells (mean |activation|
  per slice of the hidden vector). The interface lights them up token by token.
"""

from __future__ import annotations

import re
import threading
import time
from collections import Counter

STOP = {
    "user", "assistant", "düşünce", "cevap", "benim", "senin", "bir", "bu", "şu", "ve", "ile", "için",
    "the", "and", "you", "what", "this", "that", "are", "is", "nedir", "kaç", "eder", "ne", "mi", "mı",
    "değil", "var", "yok", "çok", "daha", "gibi", "ama", "olur", "oldu", "olan", "how", "old",
    "misin", "mısın", "musun", "müsün", "bizi", "bize", "onu", "ona", "sen", "ben", "biz", "siz", "her",
    "kimdir", "nedir", "neden", "nasıl", "hangi", "can", "does", "with", "for", "your", "its",
}
WORD = re.compile(r"[^\W\d_]{3,}")


def known_words(texts: list[str], limit: int = 120) -> list[str]:
    """The words Ember meets most often, lower case, without little function words."""
    counts = Counter(w.lower() for t in texts for w in WORD.findall(t))
    return [w for w, _ in counts.most_common(limit * 2) if w not in STOP][:limit]


OPENINGS = ("User:", "Assistant:", "User: Senin adın ne?\nAssistant:", "User: Bu ne?\nAssistant:",
            "User: Babanın adı ne?\nAssistant:", "User: Neden?\nAssistant:", "Assistant: Ben",
            "User: What is it?\nAssistant:")


def expected_words(mind, limit: int = 120, openings=OPENINGS, top: int = 400, timeout: float = 4.0) -> list[str]:
    """The whole words Ember's weights expect most right after a few plain openings.

    For each opening the model's next-token distribution is read once; tokens that
    start a word and are a word by themselves (letters only, 3 or more) are kept,
    ranked by the highest probability any opening gave them."""
    if not getattr(mind, "available", False) or getattr(mind, "tok", None) is None:
        return []
    import torch

    if not mind.lock.acquire(timeout=timeout):
        return []
    try:
        tok, model = mind.tok, mind.model
        best: dict[str, float] = {}
        with torch.no_grad():
            model.eval()
            for text in openings:
                ids = tok(text, add_special_tokens=False)["input_ids"]
                if tok.bos_token_id is not None:
                    ids = [tok.bos_token_id] + ids
                out = model(input_ids=torch.tensor([ids], device=mind.device))
                p = torch.softmax(out.logits[0, -1].float(), -1)
                vals, idx = p.topk(min(top, p.shape[-1]))
                for v, i in zip(vals.tolist(), idx.tolist()):
                    piece = tok.decode([i])
                    if not piece.startswith(" "):
                        continue                   # the middle of a word
                    w = piece.strip().lower()
                    if WORD.fullmatch(w) and w not in STOP and v > best.get(w, 0.0):
                        best[w] = v
    finally:
        mind.lock.release()
    return [w for w, _ in sorted(best.items(), key=lambda x: -x[1])][:limit]


def _layers(model):
    """The model's block list (Llama, Qwen, GPT-2 style), or None."""
    import torch
    best = None
    for name, mod in model.named_modules():
        if isinstance(mod, torch.nn.ModuleList) and len(mod) > 1 and name.split(".")[-1] in ("layers", "h", "blocks"):
            if best is None or len(mod) > len(best):
                best = mod
    return best


def concept_map(mind, words: list[str], neighbours: int = 5, timeout: float = 4.0) -> dict:
    """Place ``words`` by Ember's own vectors. Returns nodes (x, y in -1..1), links and
    each word's nearest concepts. ``busy`` if the mind stayed occupied for ``timeout``."""
    if not getattr(mind, "available", False) or getattr(mind, "tok", None) is None or not words:
        return {"available": False, "nodes": [], "links": []}
    import numpy as np
    import torch

    if not mind.lock.acquire(timeout=timeout):
        return {"available": True, "busy": True, "nodes": [], "links": []}
    try:
        tok, model = mind.tok, mind.model
        prefix = tok("User:", add_special_tokens=False)["input_ids"]
        rows = []
        for w in words:
            ids = tok(" " + w, add_special_tokens=False)["input_ids"][:8]
            if ids:
                rows.append((w, prefix + ids, len(prefix), len(ids)))
        if not rows:
            return {"available": True, "nodes": [], "links": []}
        width = max(len(r[1]) for r in rows)
        pad = tok.pad_token_id if tok.pad_token_id is not None else 0
        ids = torch.full((len(rows), width), pad, dtype=torch.long)
        mask = torch.zeros((len(rows), width), dtype=torch.long)
        for i, (_, seq, _, _) in enumerate(rows):
            ids[i, :len(seq)], mask[i, :len(seq)] = torch.tensor(seq), 1
        with torch.no_grad():
            model.eval()
            out = model(input_ids=ids.to(mind.device), attention_mask=mask.to(mind.device),
                        output_hidden_states=True)
        logp = torch.log_softmax(out.logits.float(), dim=-1).cpu()
        hidden = out.hidden_states[-1].float().cpu()
    finally:
        mind.lock.release()

    vecs, sure = [], []
    for i, (_, seq, start, n) in enumerate(rows):
        vecs.append(hidden[i, start:start + n].mean(0).numpy())
        lp = [float(logp[i, t - 1, seq[t]]) for t in range(start, start + n)]
        sure.append(float(np.exp(np.mean(lp))))
    v = np.stack(vecs)
    v = v - v.mean(0)
    unit = v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-8)
    sim = unit @ unit.T
    np.fill_diagonal(sim, -1.0)
    # two main directions of the vectors -> the plane of the map
    _, _, vt = np.linalg.svd(unit, full_matrices=False)
    xy = unit @ vt[:2].T
    xy = xy / (np.abs(xy).max(0, keepdims=True) + 1e-8)

    # "sure", relative to the other words it knows: 0 the least expected, 1 the most
    ls = np.log(np.array(sure) + 1e-12)
    rel = (ls - ls.min()) / (ls.max() - ls.min() + 1e-8)

    nodes, links, seen = [], [], set()
    for i, (w, *_rest) in enumerate(rows):
        near = np.argsort(-sim[i])[:neighbours]
        nodes.append({"id": i, "word": w, "x": round(float(xy[i, 0]), 4), "y": round(float(xy[i, 1]), 4),
                      "sure": round(sure[i], 5), "rel": round(float(rel[i]), 3),
                      "near": [{"word": rows[j][0], "sim": round(float(sim[i, j]), 3)} for j in near]})
        for j in near[:2]:
            key = (min(i, int(j)), max(i, int(j)))
            if key not in seen:
                seen.add(key)
                links.append([key[0], key[1], round(float(sim[i, j]), 3)])
    return {"available": True, "nodes": nodes, "links": links, "at": time.time()}


class LayerWatch:
    """Catches every layer's output for the newest token while Ember thinks."""

    def __init__(self, cells: int = 24):
        self.cells = cells
        self.on = False
        self.step = 0
        self.rows: list[list[float]] = []
        self.token = ""
        self.at = 0.0
        self._lock = threading.Lock()
        self._model = None
        self._handles: list = []

    def attach(self, model) -> bool:
        if model is self._model:
            return bool(self._handles)
        for h in self._handles:
            h.remove()
        self._handles, self._model = [], model
        layers = _layers(model) if model is not None else None
        if layers is None:
            return False
        self.rows = [[0.0] * self.cells for _ in layers]
        for k, layer in enumerate(layers):
            self._handles.append(layer.register_forward_hook(self._hook(k)))
        return True

    def _hook(self, k: int):
        def hook(_mod, _inp, out):
            if not self.on:
                return
            h = out[0] if isinstance(out, tuple) else out
            if h.dim() != 3:
                return
            last = h[0, -1].detach().float().abs()
            parts = last.chunk(self.cells)
            row = [float(p.mean()) for p in parts]
            with self._lock:
                if k < len(self.rows):
                    self.rows[k] = row + [0.0] * (self.cells - len(row))
                if k == 0:
                    self.step += 1
                self.at = time.time()
        return hook

    def snapshot(self) -> dict:
        with self._lock:
            rows = [list(r) for r in self.rows]
            step, at = self.step, self.at
        top = max((max(r) for r in rows if r), default=0.0) or 1.0
        return {"available": bool(self._handles), "thinking": self.on, "step": step,
                "age": round(time.time() - at, 2) if at else None,
                "layers": [[round(x / top, 3) for x in r] for r in rows]}
