"""A brain that grows: the fly core, and what it adds when it gets crowded.

A fruit fly's brain is mostly wired by its genes, and learning happens in the
mushroom body, where the links between neurons that fire together get stronger.
Ember's newborn brain is a small transformer (``newborn.py``). Its feed-forward
neurons (the MLP of each layer) play the part of those neurons: what it knows
is which of them fire together and how strongly they are linked. This module
lets that brain grow in its sleep, so new learning does not have to overwrite
old learning in a brain that is already full.

Each night, before the day's short-term traces are trained in:

1. **Measure.** Every MLP neuron's activity is read (a forward hook on the
   layer's down projection) over the night's replay and the day's traces.
   *Quiet* neurons fire far below the layer's average (``quiet_level``).
   *Crowding* = the share of neurons that are not quiet, times how surprising the
   day was against how surprising new things usually are to it (2·new/(new+usual),
   so it stays bounded; with no yardstick yet it counts as 1). A full brain
   meeting new things is crowded. It is measured once a night, even if woken.
2. **Prune.** Neurons that stayed quiet are cut: their weights are zeroed and
   they are marked pruned (at most ``prune_share`` of a layer a night).
3. **Grow.** If crowding is above ``growth_threshold``: pruned slots are reborn
   first, then every layer gets ``growth_share`` more neurons. Once the layers
   are ``width_limit`` times their birth width, it grows a new layer on top
   instead, between the core and the output (up to ``depth_limit`` new layers).
   New neurons are born with zero outgoing weights and a new layer with zero
   output, so growing changes nothing Ember already says: the day's traces are
   then trained into the bigger brain, and the new room takes up what is new.
4. **Version.** Each growth is a new brain version (V1, V2, ...), saved with
   the weights in ``neurons.json`` (which neuron was born in which version,
   which are pruned). Nothing Ember knows is in that file, only its shape.

Neuromodulation: the grown neurons and grown layers are not steered by any
rule. Their output is multiplied by ``1 + neuromod * octopamine`` (a gene
times the dial): when Ember is aroused, the newly grown part speaks louder.

How much it grows, when, how far and how much it prunes are genes.
"""
from __future__ import annotations

import json
import logging
import math
import time

log = logging.getLogger("ember")


def _layers(model):
    inner = getattr(model, "model", None)
    return getattr(inner, "layers", None)


def supports(mind) -> bool:
    """Only a brain Ember trains all of (the newborn) can grow."""
    return (getattr(mind, "available", False) and getattr(mind, "full_train", False)
            and _layers(getattr(mind, "model", None)) is not None)


class Brain:
    """The record of Ember's brain shape, and the hooks that read and modulate it."""

    def __init__(self, mind, genes: dict):
        self.mind, self.genes = mind, genes
        self.path = mind.weights_dir / "neurons.json"
        self.record: dict | None = None
        self.activity: list[list[float]] = []      # last token, per layer per neuron (while thinking)
        self.modulation = 1.0                      # 1 + neuromod * octopamine, set by the server
        self.landed: list[dict] = []               # last night: where each new trace landed (RAM only)
        self.tended: list[int] = []                # last night: the order layers were tended in
        self._hooks: list = []
        self._capture = False
        self._sums: list | None = None
        self._model = None

    # --- the record ---------------------------------------------------------------------
    def load(self) -> dict:
        if self.record is not None:
            return self.record
        layers = _layers(self.mind.model)
        if self.path.exists():
            rec = json.loads(self.path.read_text())
        else:
            width = int(self.mind.model.config.intermediate_size)
            rec = {"version": 1, "birth_width": width, "birth_depth": len(layers), "events": [],
                   "layers": [{"born_in": 1, "born": [1] * width, "pruned": [False] * width}
                              for _ in layers]}
            self.path.write_text(json.dumps(rec))
        self.record = rec
        return rec

    def save(self) -> None:
        if self.record is not None:
            self.path.write_text(json.dumps(self.record))

    # --- hooks ----------------------------------------------------------------------------
    def attach(self) -> None:
        """(Re)attach the hooks: activity readout and neuromodulation of grown parts."""
        import torch
        model = self.mind.model
        for h in self._hooks:
            h.remove()
        self._hooks, self._model = [], model
        rec = self.load()
        for li, layer in enumerate(_layers(model)):
            info = rec["layers"][li]
            grown = torch.tensor([b > 1 for b in info["born"]], dtype=torch.bool)

            def pre(mod, args, li=li, grown=grown):
                x = args[0]
                if self._capture:
                    a = x.detach()[0, -1].abs().float().cpu().tolist()
                    while len(self.activity) <= li:
                        self.activity.append([])
                    self.activity[li] = a
                if self._sums is not None:
                    s = x.detach().abs().float().mean(dim=(0, 1)).cpu()
                    self._sums[li] = s if self._sums[li] is None else self._sums[li] + s
                if self.modulation != 1.0 and bool(grown.any()):
                    g = grown.to(x.device)
                    scale = torch.where(g, torch.tensor(self.modulation, device=x.device), torch.tensor(1.0, device=x.device))
                    return (x * scale.to(x.dtype),)
                return None
            self._hooks.append(layer.mlp.down_proj.register_forward_pre_hook(pre))
            if info.get("born_in", 1) > 1:              # a grown layer: all of it is new room
                def scaled(mod, args, out):
                    return out * self.modulation if self.modulation != 1.0 else None
                self._hooks.append(layer.mlp.register_forward_hook(scaled))
                self._hooks.append(layer.self_attn.o_proj.register_forward_hook(scaled))

    def capture(self, on: bool) -> None:
        if on and self._model is not self.mind.model:
            self.attach()
        self._capture = on

    # --- measuring ------------------------------------------------------------------------
    def _activity_over(self, pairs: list[tuple[str, str]]) -> list:
        """Mean |activation| of every neuron over ``pairs`` (one forward pass each)."""
        import torch
        if self._model is not self.mind.model:
            self.attach()
        n = len(_layers(self.mind.model))
        self._sums = [None] * n
        count = 0
        try:
            with self.mind.lock, torch.no_grad():
                self.mind.model.eval()
                for p, a in pairs:
                    enc = self.mind._encode(p, a)
                    if enc is None:
                        continue
                    self.mind.model(input_ids=enc[0])
                    count += 1
            return [None if s is None else (s / max(1, count)).tolist() for s in self._sums]
        finally:
            self._sums = None

    def _mean_loss(self, pairs) -> float | None:
        ls = [self.mind.loss(p, a) for p, a in pairs]
        ls = [x for x in ls if x is not None]
        return sum(ls) / len(ls) if ls else None

    # --- the night ------------------------------------------------------------------------
    def night(self, traces: list[tuple[str, str]], replay: list[tuple[str, str]], stop=None,
              usual: float | None = None) -> dict:
        """Measure, prune, grow. Returns what happened (also kept in the record's events).
        ``usual`` is how surprising new answers usually are to it (taste's running
        mean); replay is its own words, so its loss is no fair yardstick."""
        g, rec = self.genes, self.load()
        acts = self._activity_over(replay + traces)
        new = self._mean_loss(traces) if traces else None
        old = usual                     # no yardstick yet: no evidence of crowding from novelty
        # 1 when today's answers surprise it as much as usual; bounded, so a tiny
        # yardstick (it has heard little yet) cannot blow up into runaway growth
        novelty = (2 * new / (new + old)) if (new and old) else 1.0
        quiet_share, pruned, use, cuts = [], 0, {}, {}
        for li, a in enumerate(acts):
            info = rec["layers"][li]
            if a is None:
                quiet_share.append(0.0)
                continue
            live = [i for i, p in enumerate(info["pruned"]) if not p]
            mean = sum(a[i] for i in live) / max(1, len(live))
            use[li] = mean
            quiet = [i for i in live if a[i] < g["quiet_level"] * mean]
            quiet_share.append(len(quiet) / max(1, len(live)))
            # the quietest, never more than prune_share of the layer a night
            cuts[li] = sorted(quiet, key=lambda i: a[i])[:int(g["prune_share"] * len(live))]
        # grooming order: the layer it used most today is tended first; woken early,
        # the least used ones are left untended
        tended = []
        for li in sorted(use, key=lambda k: -use[k]):
            if stop is not None and stop.is_set():
                break
            if cuts[li]:
                self._prune(li, cuts[li])
                pruned += len(cuts[li])
            tended.append(li)
        self.tended = tended
        used = 1.0 - (sum(quiet_share) / max(1, len(quiet_share)))
        crowding = used * novelty
        ev = {"at": time.time(), "version": rec["version"], "crowding": round(crowding, 3),
              "used": round(used, 3), "novelty": round(novelty, 3), "pruned": pruned, "grew": None,
              "tended": tended}
        if crowding > g["growth_threshold"] and not (stop is not None and stop.is_set()):
            ev["grew"] = self._grow()
            ev["version"] = rec["version"]
        rec["events"] = (rec["events"] + [ev])[-50:]
        self.save()
        if ev["grew"] or pruned:
            self.mind._opt = None                     # the optimiser must see the new shape
            self.mind.save()
            self.attach()
        return ev

    def _prune(self, li: int, idx: list[int]) -> None:
        import torch
        mlp = _layers(self.mind.model)[li].mlp
        with self.mind.lock, torch.no_grad():
            mlp.gate_proj.weight[idx] = 0.0
            mlp.up_proj.weight[idx] = 0.0
            mlp.down_proj.weight[:, idx] = 0.0
        for i in idx:
            self.record["layers"][li]["pruned"][i] = True

    def _grow(self) -> dict:
        import torch
        g, rec = self.genes, self.record
        model = self.mind.model
        layers = _layers(model)
        v = rec["version"] + 1
        width = int(model.config.intermediate_size)
        std = float(getattr(model.config, "initializer_range", 0.02))
        reborn = 0
        with self.mind.lock, torch.no_grad():
            # 1) pruned slots are reborn first
            for li, layer in enumerate(layers):
                info = rec["layers"][li]
                idx = [i for i, p in enumerate(info["pruned"]) if p]
                if idx:
                    mlp = layer.mlp
                    mlp.gate_proj.weight[idx] = torch.randn(len(idx), mlp.gate_proj.weight.shape[1]) * std
                    mlp.up_proj.weight[idx] = torch.randn(len(idx), mlp.up_proj.weight.shape[1]) * std
                    mlp.down_proj.weight[:, idx] = 0.0          # born silent: nothing it says changes
                    for i in idx:
                        info["pruned"][i], info["born"][i] = False, v
                    reborn += len(idx)
            add = max(1, int(math.ceil(g["growth_share"] * width)))
            if width + add <= g["width_limit"] * rec["birth_width"]:
                # 2) wider: every layer gets more neurons
                for li, layer in enumerate(layers):
                    mlp = layer.mlp
                    hid = mlp.gate_proj.weight.shape[1]
                    dev, dt = mlp.gate_proj.weight.device, mlp.gate_proj.weight.dtype
                    gate = torch.nn.Linear(hid, width + add, bias=False).to(dev, dt)
                    up = torch.nn.Linear(hid, width + add, bias=False).to(dev, dt)
                    down = torch.nn.Linear(width + add, hid, bias=False).to(dev, dt)
                    gate.weight[:width] = mlp.gate_proj.weight
                    gate.weight[width:] = torch.randn(add, hid) * std
                    up.weight[:width] = mlp.up_proj.weight
                    up.weight[width:] = torch.randn(add, hid) * std
                    down.weight[:, :width] = mlp.down_proj.weight
                    down.weight[:, width:] = 0.0
                    mlp.gate_proj, mlp.up_proj, mlp.down_proj = gate, up, down
                    mlp.intermediate_size = width + add
                    rec["layers"][li]["born"] += [v] * add
                    rec["layers"][li]["pruned"] += [False] * add
                model.config.intermediate_size = width + add
                kind = {"how": "wider", "neurons": add * len(layers), "reborn": reborn}
            elif len(layers) < rec["birth_depth"] + g["depth_limit"]:
                # 3) deeper: a new layer between the core and the output, born with zero output
                from transformers.models.llama.modeling_llama import LlamaDecoderLayer
                cfg = model.config
                cfg.num_hidden_layers = len(layers) + 1
                if getattr(cfg, "layer_types", None) is not None:
                    cfg.layer_types = list(cfg.layer_types) + [cfg.layer_types[-1]]
                layer = LlamaDecoderLayer(cfg, layer_idx=len(layers))
                for p in layer.parameters():
                    if p.dim() > 1:
                        p.normal_(0.0, std)
                layer.self_attn.o_proj.weight.zero_()
                layer.mlp.down_proj.weight.zero_()
                layer.to(model.device, next(model.parameters()).dtype)
                layers.append(layer)
                rec["layers"].append({"born_in": v, "born": [v] * width, "pruned": [False] * width})
                kind = {"how": "deeper", "neurons": width, "reborn": reborn}
            else:
                kind = {"how": "reborn", "neurons": reborn, "reborn": reborn} if reborn else None
        if kind is None:
            return None
        rec["version"] = v
        return kind

    def landed_for(self, traces: list[dict], top: int = 6) -> list[dict]:
        """Where each trace lands: the grown neurons it fires most (RAM only)."""
        rec = self.load()
        out = []
        for t in traces[:12]:
            acts = self._activity_over([(t["prompt"], t["answer"])])
            best = []
            for li, a in enumerate(acts):
                if a is None:
                    continue
                born = rec["layers"][li]["born"]
                best += [(a[i], li, i) for i in range(len(a)) if born[i] > 1]
            best.sort(reverse=True)
            out.append({"text": (t["prompt"] or t["answer"])[:60],
                        "neurons": [[li, i] for _, li, i in best[:top]]})
        return out

    def snapshot(self) -> dict:
        rec = self.load()
        act = self.activity
        layers = []
        for li, info in enumerate(rec["layers"]):
            a = act[li] if li < len(act) else []
            peak = max(a) if a else 0.0
            layers.append({"born_in": info.get("born_in", 1), "born": info["born"], "pruned": info["pruned"],
                           "fire": [round(x / peak, 2) if peak else 0.0 for x in a]})
        return {"available": True, "version": rec["version"], "layers": layers,
                "birth_width": rec.get("birth_width"), "birth_depth": rec.get("birth_depth"),
                "events": rec["events"][-5:], "landed": self.landed, "tended": self.tended,
                "thinking": self._capture}
