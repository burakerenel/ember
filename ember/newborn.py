"""Newborn: Ember's own brain, built from nothing.

A tiny transformer (about 4 million weights, random at birth) with its own
tokenizer. It knows no language at all when it is born. It grows by hearing
simple language (``corpus.py``), by what the parent model turns your words
into (``tutor.py``), and by dreaming at night. Everything it ever says comes
from these weights.

A size can be picked with ``EMBER_BRAIN_SIZE`` (tiny, small, medium); a bigger
brain learns more but needs more time, and a GPU helps a lot.
"""
from __future__ import annotations

from pathlib import Path

from .corpus import Corpus

SIZES = {
    "tiny": dict(hidden_size=256, intermediate_size=768, num_hidden_layers=4, num_attention_heads=4),
    "small": dict(hidden_size=384, intermediate_size=1152, num_hidden_layers=6, num_attention_heads=6),
    "medium": dict(hidden_size=512, intermediate_size=1536, num_hidden_layers=8, num_attention_heads=8),
}


def build_newborn(path: Path, seed: int = 0, size: str = "tiny", vocab_size: int = 3000) -> Path:
    import torch
    from tokenizers import Tokenizer, decoders, models, pre_tokenizers, trainers
    from transformers import LlamaConfig, LlamaForCausalLM, PreTrainedTokenizerFast

    path = Path(path)
    tk = Tokenizer(models.BPE(unk_token="<unk>"))
    tk.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
    tk.decoder = decoders.ByteLevel()
    # every byte is in the alphabet, so any name or word can be written, even unheard ones
    tk.train_from_iterator(Corpus.vocabulary_text(), trainers.BpeTrainer(
        vocab_size=vocab_size, special_tokens=["<unk>", "<s>", "</s>"],
        initial_alphabet=pre_tokenizers.ByteLevel.alphabet(), show_progress=False))
    tok = PreTrainedTokenizerFast(tokenizer_object=tk, unk_token="<unk>", bos_token="<s>",
                                  eos_token="</s>", pad_token="</s>")
    dims = SIZES.get(size, SIZES["tiny"])
    cfg = LlamaConfig(vocab_size=len(tok), num_key_value_heads=dims["num_attention_heads"],
                      max_position_embeddings=512, bos_token_id=1, eos_token_id=2, pad_token_id=2,
                      tie_word_embeddings=True, **dims)
    torch.manual_seed(seed)
    model = LlamaForCausalLM(cfg)
    path.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(path, safe_serialization=True)
    tok.save_pretrained(path)
    return path
