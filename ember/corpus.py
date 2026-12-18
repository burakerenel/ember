"""Corpus: the simple language a newborn Ember hears around it.

A brain born from scratch knows no words at all. Like a baby it first needs to
hear a lot of simple language before anything you teach it can mean more than
a sound to repeat. This module makes an endless stream of short, simple
Turkish and English sentences and little dialogues (the "parents talking"),
offline and without downloads.

For a richer childhood, point ``EMBER_CORPUS`` at a folder of ``.txt`` files
(one short story or sentence per line), for example TinyStories saved as text.
Those lines are mixed in with the generated ones.
"""
from __future__ import annotations

import random
from pathlib import Path

# --- Turkish: whole inflected phrases, so no grammar rules are needed ----------
TR_PEOPLE = ["Ali", "Ayşe", "Can", "Elif", "Deniz", "Zeynep", "Mert", "Ece", "annem", "babam",
             "kardeşim", "öğretmen", "küçük kız", "küçük çocuk", "dede", "nine"]
TR_DOES = [("topu", ["attı", "tuttu", "sevdi", "buldu"]), ("elmayı", ["yedi", "yıkadı", "kesti", "sevdi"]),
           ("kitabı", ["okudu", "açtı", "kapattı", "buldu"]), ("suyu", ["içti", "döktü"]),
           ("kapıyı", ["açtı", "kapattı"]), ("resmi", ["çizdi", "boyadı", "gösterdi"]),
           ("kediyi", ["sevdi", "besledi", "gördü"]), ("ekmeği", ["yedi", "kesti", "aldı"]),
           ("şarkıyı", ["söyledi", "dinledi"]), ("oyuncağı", ["buldu", "sakladı", "verdi"])]
TR_GOES = ["eve", "okula", "parka", "bahçeye", "denize", "markete", "dışarı", "odasına"]
TR_GO_VERBS = ["gitti", "koştu", "döndü", "yürüdü"]
TR_FACTS = ["Gökyüzü mavidir.", "Güneş sıcaktır.", "Kar soğuktur.", "Çimen yeşildir.", "Kediler miyavlar.",
            "Köpekler havlar.", "Kuşlar uçar.", "Balıklar yüzer.", "Gece karanlıktır.", "Sabah güneş doğar.",
            "Su ıslaktır.", "Ateş yakar.", "Bir, iki, üç, dört, beş.", "Elma kırmızıdır.", "Muz sarıdır.",
            "İnsanlar uyur ve uyanır.", "Yemekten önce eller yıkanır.", "Yorulunca uyuruz.",
            "Arkadaşlar birbirine yardım eder.", "Bebekler büyür.", "Ağaçlar büyür.", "Yağmur yağar.",
            "Ay gece parlar.", "Yıldızlar uzaktadır.", "Ben düşünürüm.", "Sen konuşursun.", "Biz öğreniriz."]
TR_FEEL = ["mutlu", "üzgün", "yorgun", "meraklı", "sakin", "heyecanlı", "aç", "uykulu"]
TR_DIALOG = [("Merhaba!", "Merhaba!"), ("Nasılsın?", "İyiyim, teşekkür ederim."),
             ("Günaydın.", "Günaydın!"), ("İyi geceler.", "İyi geceler."), ("Teşekkürler.", "Rica ederim."),
             ("Gökyüzü ne renk?", "Gökyüzü mavidir."), ("Kediler ne yapar?", "Kediler miyavlar."),
             ("Kar nasıldır?", "Kar soğuktur."), ("Bir artı bir kaç eder?", "İki eder."),
             ("İki artı iki kaç eder?", "Dört eder."), ("Hoşça kal.", "Güle güle."),
             ("Ne yapıyorsun?", "Öğreniyorum."), ("Yoruldun mu?", "Biraz yoruldum."),
             ("Uyudun mu?", "Evet, uyudum."), ("Bunu biliyor musun?", "Bilmiyorum, bana öğretir misin?")]

# --- English --------------------------------------------------------------------
EN_PEOPLE = ["Tom", "Lily", "Sam", "Mia", "Ben", "Anna", "the boy", "the girl", "Mom", "Dad",
             "the dog", "the cat", "a little bird", "Grandma"]
EN_DOES = [("the ball", ["kicked", "found", "liked", "threw"]), ("an apple", ["ate", "washed", "picked"]),
           ("a book", ["read", "opened", "found"]), ("some milk", ["drank", "spilled"]),
           ("the door", ["opened", "closed"]), ("a picture", ["drew", "painted", "showed"]),
           ("a song", ["sang", "heard"]), ("a toy", ["found", "hid", "shared"])]
EN_PLACES = ["home", "to the park", "to school", "to the sea", "outside", "to bed", "to the shop"]
EN_FACTS = ["The sky is blue.", "The sun is hot.", "Snow is cold.", "Grass is green.", "Cats say meow.",
            "Dogs bark.", "Birds fly.", "Fish swim.", "The night is dark.", "Water is wet.",
            "One, two, three, four, five.", "Apples are red.", "Bananas are yellow.", "We sleep at night.",
            "Friends help each other.", "Babies grow up.", "It is raining.", "The moon shines at night.",
            "I think.", "You talk.", "We learn."]
EN_FEEL = ["happy", "sad", "tired", "curious", "calm", "excited", "hungry", "sleepy"]
EN_DIALOG = [("Hello!", "Hello!"), ("How are you?", "I am fine, thank you."), ("Good morning.", "Good morning!"),
             ("Good night.", "Good night."), ("Thank you.", "You are welcome."),
             ("What color is the sky?", "The sky is blue."), ("What do cats say?", "Cats say meow."),
             ("What is one plus one?", "Two."), ("Goodbye.", "Bye!"), ("What are you doing?", "I am learning."),
             ("Do you know this?", "I don't know. Will you teach me?")]


def _cap(s: str) -> str:
    return s[0].upper() + s[1:] if s else s


def sentence(rng: random.Random) -> str:
    r = rng.random()
    if r < 0.5:  # Turkish
        k = rng.random()
        if k < 0.35:
            obj, verbs = rng.choice(TR_DOES)
            return f"{_cap(rng.choice(TR_PEOPLE))} {obj} {rng.choice(verbs)}."
        if k < 0.55:
            return f"{_cap(rng.choice(TR_PEOPLE))} {rng.choice(TR_GOES)} {rng.choice(TR_GO_VERBS)}."
        if k < 0.7:
            return f"{_cap(rng.choice(TR_PEOPLE))} bugün çok {rng.choice(TR_FEEL)}."
        return rng.choice(TR_FACTS)
    k = rng.random()
    if k < 0.35:
        obj, verbs = rng.choice(EN_DOES)
        return f"{_cap(rng.choice(EN_PEOPLE))} {rng.choice(verbs)} {obj}."
    if k < 0.55:
        return f"{_cap(rng.choice(EN_PEOPLE))} went {rng.choice(EN_PLACES)}."
    if k < 0.7:
        return f"{_cap(rng.choice(EN_PEOPLE))} is very {rng.choice(EN_FEEL)} today."
    return rng.choice(EN_FACTS)


class Corpus:
    """Endless simple language: ``sample()`` gives (prompt, answer); prompt "" means plain text."""

    def __init__(self, seed: int = 0, folder: str | Path | None = None, max_lines: int = 200_000):
        self.rng = random.Random(seed)
        self.lines: list[str] = []
        if folder:
            for f in sorted(Path(folder).glob("*.txt")):
                with open(f, encoding="utf-8", errors="ignore") as fh:
                    for line in fh:
                        line = line.strip()
                        if 8 <= len(line) <= 600:
                            self.lines.append(line)
                        if len(self.lines) >= max_lines:
                            break

    def text(self) -> str:
        if self.lines and self.rng.random() < 0.5:
            return self.rng.choice(self.lines)
        return " ".join(sentence(self.rng) for _ in range(self.rng.randint(1, 4)))

    def sample(self) -> tuple[str, str]:
        if self.rng.random() < 0.3:
            return self.rng.choice(TR_DIALOG + EN_DIALOG)
        return "", self.text()

    @staticmethod
    def vocabulary_text() -> list[str]:
        """Text for building the newborn's tokenizer (every word it will hear early on)."""
        rng = random.Random(7)
        out = [sentence(rng) for _ in range(4000)]
        out += [f"User: {q}\nAssistant: {a}\n" for q, a in TR_DIALOG + EN_DIALOG] * 5
        out += [" ".join(TR_PEOPLE + EN_PEOPLE + TR_FEEL + EN_FEEL)] * 5
        return out
