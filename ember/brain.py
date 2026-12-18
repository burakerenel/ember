"""Brain: a fixed-size model plus small LoRA adapters.

Two parts:

1. ``OutcomePredictor`` - a tiny PyTorch network that guesses how an action will
   turn out (-1..1) before it runs. The gap between the guess and the real
   outcome is the *surprise* signal used to score memories. Its last layer
   carries a LoRA adapter, which is what sleep consolidation trains and what
   two individuals merge when they "marry".

2. ``load_language_model`` - loads the base language model (default
   SmolLM2-135M) with Hugging Face ``transformers`` when it is installed. The
   brain's size never grows: knowledge lives in external memory / a RAG
   library, and only distilled lessons become LoRA weights.
"""
from __future__ import annotations

import hashlib
import random
from pathlib import Path

import torch
from torch import nn

FEATURES = 256


def featurize(text: str) -> torch.Tensor:
    """Hashed bag-of-words: cheap, deterministic, no tokenizer needed."""
    v = torch.zeros(FEATURES)
    for tok in text.lower().replace("/", " ").replace("-", " ").split():
        idx = int(hashlib.md5(tok.encode()).hexdigest(), 16) % FEATURES
        v[idx] += 1.0
    return v / (v.norm() + 1e-6)


class LoRALinear(nn.Module):
    """A frozen linear layer plus a trainable low-rank update (W + B @ A)."""

    def __init__(self, in_f: int, out_f: int, rank: int = 4, alpha: float = 8.0):
        super().__init__()
        self.base = nn.Linear(in_f, out_f)
        self.base.requires_grad_(False)
        self.A = nn.Parameter(torch.randn(rank, in_f) * 0.01)
        self.B = nn.Parameter(torch.zeros(out_f, rank))
        self.scale = alpha / rank

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.base(x) + (x @ self.A.T @ self.B.T) * self.scale

    def lora_state(self) -> dict:
        return {"A": self.A.detach().clone(), "B": self.B.detach().clone()}

    def load_lora(self, state: dict) -> None:
        with torch.no_grad():
            self.A.copy_(state["A"])
            self.B.copy_(state["B"])


class OutcomePredictor(nn.Module):
    def __init__(self, seed: int = 0, hidden: int = 64):
        super().__init__()
        g = torch.Generator().manual_seed(seed)
        self.body = nn.Sequential(nn.Linear(FEATURES, hidden), nn.Tanh())
        self.head = LoRALinear(hidden, 1)
        # DNA-seeded initialisation: every individual starts with its own biases.
        with torch.no_grad():
            for p in list(self.body.parameters()) + list(self.head.base.parameters()):
                p.copy_(torch.randn(p.shape, generator=g) * 0.1)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return torch.tanh(self.head(self.body(x))).squeeze(-1)


class Brain:
    def __init__(self, seed: int = 0, lr: float = 0.05):
        torch.manual_seed(seed)
        self.net = OutcomePredictor(seed)
        self.awake_opt = torch.optim.SGD(self.net.body.parameters(), lr=lr)

    def predict(self, action: str) -> float:
        with torch.no_grad():
            return float(self.net(featurize(action)))

    def learn_online(self, action: str, outcome: float) -> float:
        """One small step while awake. Returns the loss."""
        self.awake_opt.zero_grad()
        loss = (self.net(featurize(action)) - outcome) ** 2
        loss.backward()
        self.awake_opt.step()
        return loss.item()

    def consolidate(self, samples: list[tuple[str, float, float]], epochs: int = 20) -> float:
        """Sleep: fine-tune only the LoRA adapter on important memories.

        ``samples`` are (action, outcome, importance). Importance weights the loss.
        """
        if not samples:
            return 0.0
        opt = torch.optim.Adam([self.net.head.A, self.net.head.B], lr=0.01)
        x = torch.stack([featurize(a) for a, _, _ in samples])
        y = torch.tensor([o for _, o, _ in samples], dtype=torch.float32)
        w = torch.tensor([i for _, _, i in samples], dtype=torch.float32)
        loss = torch.tensor(0.0)
        for _ in range(epochs):
            opt.zero_grad()
            loss = (w * (self.net(x) - y) ** 2).mean()
            loss.backward()
            opt.step()
        return loss.item()

    # --- inheritance -----------------------------------------------------
    def save_instinct(self, path: Path) -> None:
        """What survives death: the LoRA adapter only, never the memories."""
        torch.save(self.net.head.lora_state(), path)

    def load_instinct(self, path: Path) -> None:
        self.net.head.load_lora(torch.load(path, weights_only=True))

    @staticmethod
    def merge_instincts(a: dict, b: dict, mutation_seed: int, sigma: float = 0.01) -> dict:
        """'Marriage': average two LoRA adapters and add seed-based mutation."""
        g = torch.Generator().manual_seed(mutation_seed)
        out = {}
        for k in a:
            mixed = (a[k] + b[k]) / 2
            out[k] = mixed + torch.randn(mixed.shape, generator=g) * sigma
        return out


def load_language_model(name: str = "HuggingFaceTB/SmolLM2-135M"):
    """Load the base LM if ``transformers`` is installed. Returns (model, tokenizer) or None.

    TODO: attach a PEFT LoRA adapter here and route sleep consolidation to it,
    so lessons from the terminal agent are distilled into the language model too.
    """
    try:
        from transformers import AutoModelForCausalLM, AutoTokenizer  # type: ignore
    except ImportError:
        return None
    tok = AutoTokenizer.from_pretrained(name)
    model = AutoModelForCausalLM.from_pretrained(name, torch_dtype=torch.float32)
    model.eval()
    return model, tok


def seed_from_fingerprint(fp: str) -> int:
    return random.Random(fp).randrange(2**31)
