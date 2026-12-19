"""Journal: Ember's own log, one readable line per thing that happens to it.

This is what ``docker compose logs -f ember`` shows: thinking, answers, what it
understood, learning, sleep, pruning, birthdays and the birth shortcut. HTTP
requests are not part of Ember's life and never appear here.
"""
from __future__ import annotations

import logging
import os

log = logging.getLogger("ember.journal")


def _short(text: str, n: int = 120) -> str:
    text = " ".join(str(text or "").split())
    return text if len(text) <= n else text[: n - 1] + "…"


def line(ev: dict, clock: str = "") -> str | None:
    """Turn a life event into one line of text, or None to skip it."""
    k = ev.get("kind")
    at = f"[{clock}] " if clock else ""
    if k == "sleep":
        return f"{at}uykuya daldı{' (kestirme)' if ev.get('nap') else ''}, uyku baskısı {ev.get('fatigue')}"
    if k == "wake":
        return f"{at}uyandı, uyku baskısı {ev.get('fatigue')}"
    if k == "woken":
        return f"{at}uyandırıldı"
    if k == "dream":
        return f"{at}rüya: günün derslerini pekiştiriyor"
    if k == "prune":
        return f"{at}budama: {ev.get('pruned', 0)} şey unutuldu"
    if k == "birthday":
        return f"{at}doğum günü: {ev.get('age')} yaşında ({ev.get('stage', '')})"
    if k == "born":
        return f"{at}doğdu: {ev.get('name') or 'isimsiz'}, {ev.get('age')} yaşında"
    if k == "death":
        return f"{at}hayatı sona erdi"
    if k == "heard":
        return f"{at}bir mesaj duydu ({ev.get('chars')} karakter)"
    if k == "answered":
        parts = []
        if ev.get("thought"):
            parts.append(f"düşünce: {_short(ev['thought'])}")
        parts.append(f"cevap: {_short(ev.get('answer')) or '(boş)'}")
        if ev.get("interrupted"):
            parts.append("(sözü kesildi)")
        return at + " | ".join(parts)
    if k == "understood":
        if ev.get("name"):
            return f"{at}anladı: adı artık {ev['name']}, {ev.get('facts', 0)} bilgi"
        if ev.get("question") and not ev.get("facts"):
            return f"{at}anladı: bu bir soruydu, öğrenecek bilgi yok"
        return f"{at}anladı: {ev.get('facts', 0)} bilgi, {ev.get('lessons', 0)} ders"
    if k == "brain":
        g = ev.get("grew") or {}
        how = {"wider": "katmanlar genişledi", "deeper": "yeni bir katman doğdu",
               "reborn": "budanan nöronlar yeniden doğdu"}.get(g.get("how"), "")
        grew = f", büyüdü: {how}, {g.get('neurons')} nöron, artık V{ev.get('version')}" if g else ""
        return (f"{at}beyin ölçüldü: doluluk {ev.get('crowding')} (kullanılan {ev.get('used')}, "
                f"yenilik {ev.get('novelty')}), budanan {ev.get('pruned')}{grew}")
    if k == "uneasy":
        names = {"touch": "dokunuş", "words": "söz", "sweet": "tatlı", "bitter": "acı", "learning": "öğrenme",
                 "novelty": "beklenmedik", "harsh": "sert ton", "kind": "nazik ton",
                 "warming": "ısınma", "cooling": "serinleme"}
        f = ", ".join(f"{names.get(k, k)} {v}" for k, v in (ev.get("features") or {}).items() if v)
        return f"{at}tedirgin oldu ({f}), tedirginlik {ev.get('level')}"
    if k == "tasted":
        sw, bi = ev.get("sweet") or 0, ev.get("bitter") or 0
        kind = "tatlı (besleyici)" if sw > bi and sw > 0.05 else "acı (bildiğiyle çelişiyor)" if bi > 0.05 else "tatsız (zaten biliyordu)"
        return f"{at}tattı: \"{ev.get('prompt')}\" {kind}, tatlı {sw}, acı {bi}"
    if k == "startled":
        a = ev.get("about")
        return f"{at}irkildi (tedirginlik dürtüsü {ev.get('drive')}), öğrenmeyi bıraktı" + (f": \"{a}\"" if a else "")
    if k == "avoid":
        return f"{at}bundan uzak duruyor ({ev.get('count')}. kez): \"{ev.get('about')}\""
    if k == "avoided":
        return f"{at}uykuda kalıcı kaçınma ağırlıklara işlendi: \"{ev.get('about')}\""
    if k == "explored":
        return f"{at}keşfe çıktı, bildiğinin kenarına: \"{ev.get('question')}\""
    if k == "groomed":
        left = (ev.get("total") or 0) - (ev.get("tended") or 0)
        return (f"{at}uykuda sırayla toparladı: {ev.get('tended')}/{ev.get('total')} iz, en çok kullandığından başlayarak"
                + (f"; {left} iz uyandığı için bekliyor" if left else ""))
    if k == "held":
        return f"{at}acı bir bilgiyi bu gece sindirmedi, bir gece daha bekletiyor: {', '.join(ev.get('prompts') or [])}"
    if k == "paused":
        return f"{at}bir mesaj geldi: öğrenmeyi o adımın sonunda durdurdu, kaydetti, mesaja dönüyor"
    if k == "learned":
        loss = ev.get("loss")
        return f"{at}öğrendi: {ev.get('lessons')} ders ağırlıklara işlendi" + (f", kayıp {loss:.3f}" if loss else "")
    if k == "exam":
        return f"{at}sınav oldu: {ev.get('asked')} soru, puan %{round((ev.get('score') or 0) * 100)}"
    if k == "practised":
        loss = ev.get("loss")
        return f"{at}kendi kendine çalıştı: {ev.get('rounds')} tur" + (f", kayıp {loss:.3f}" if loss else "")
    if k == "fed":
        if not ev.get("answer"):
            return f"{at}beslenme: \"{_short(ev.get('question'), 80)}\" diye sordu, cevap gelmedi"
        after = ev.get("after")
        mark = "ödül" if ev.get("rewarded") else "ödül yok"
        return (f"{at}beslenme: \"{_short(ev.get('question'), 80)}\" → \"{_short(ev.get('answer'), 100)}\" | "
                f"şaşkınlık {ev.get('before')} → {after}, {mark}"
                + (f", dopamin {ev['dopamine']}" if ev.get("dopamine") else ""))
    return None


def setup(level: int = logging.INFO) -> None:
    """Quiet the libraries so only Ember's own lines are left."""
    os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
    os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
    os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
    logging.basicConfig(level=level, format="%(asctime)s  %(message)s", datefmt="%H:%M:%S", force=True)
    for name in ("uvicorn.access", "httpx", "httpx2", "httpcore", "urllib3", "filelock", "huggingface_hub",
                 "transformers", "torch"):
        logging.getLogger(name).setLevel(logging.WARNING)
    try:
        from transformers.utils import logging as tlog
        tlog.set_verbosity_error()
        tlog.disable_progress_bar()
    except Exception:
        pass
