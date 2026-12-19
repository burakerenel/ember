"""Corpus: the simple language a newborn Ember hears around it.

A brain born from scratch knows no words at all. Like a baby it first needs to
hear a lot of simple language before anything you teach it can mean more than
a sound to repeat. This module makes an endless stream of short, simple
Turkish, English or German sentences and little dialogues (the "parents talking"),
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


# --- German ---------------------------------------------------------------------
DE_PEOPLE = ["Max", "Lena", "Paul", "Mia", "Ben", "Anna", "der Junge", "das Mädchen", "Mama", "Papa",
             "der Hund", "die Katze", "ein kleiner Vogel", "Oma", "Opa"]
# whole inflected phrases: "<who> hat <object> <done>."
DE_DOES = [("den Ball", ["geworfen", "gefangen", "gefunden", "gemocht"]),
           ("einen Apfel", ["gegessen", "gewaschen", "gepflückt"]),
           ("ein Buch", ["gelesen", "geöffnet", "gefunden"]), ("die Milch", ["getrunken", "verschüttet"]),
           ("die Tür", ["geöffnet", "geschlossen"]), ("ein Bild", ["gemalt", "gezeigt"]),
           ("ein Lied", ["gesungen", "gehört"]), ("ein Spielzeug", ["gefunden", "versteckt", "geteilt"])]
DE_PLACES = ["nach Hause", "in den Park", "zur Schule", "ans Meer", "nach draußen", "ins Bett", "in den Laden"]
DE_GO_VERBS = ["gegangen", "gelaufen", "gerannt"]
DE_FACTS = ["Der Himmel ist blau.", "Die Sonne ist heiß.", "Schnee ist kalt.", "Gras ist grün.",
            "Katzen sagen miau.", "Hunde bellen.", "Vögel fliegen.", "Fische schwimmen.", "Die Nacht ist dunkel.",
            "Am Morgen geht die Sonne auf.", "Wasser ist nass.", "Feuer brennt.", "Eins, zwei, drei, vier, fünf.",
            "Äpfel sind rot.", "Bananen sind gelb.", "Wir schlafen in der Nacht.",
            "Vor dem Essen waschen wir die Hände.", "Freunde helfen einander.", "Babys werden groß.",
            "Bäume wachsen.", "Es regnet.", "Der Mond scheint in der Nacht.", "Die Sterne sind weit weg.",
            "Ich denke.", "Du sprichst.", "Wir lernen."]
DE_FEEL = ["froh", "traurig", "müde", "neugierig", "ruhig", "aufgeregt", "hungrig", "schläfrig"]
DE_DIALOG = [("Hallo!", "Hallo!"), ("Wie geht es dir?", "Mir geht es gut, danke."),
             ("Guten Morgen.", "Guten Morgen!"), ("Gute Nacht.", "Gute Nacht."), ("Danke.", "Bitte."),
             ("Welche Farbe hat der Himmel?", "Der Himmel ist blau."), ("Was sagen Katzen?", "Katzen sagen miau."),
             ("Wie ist Schnee?", "Schnee ist kalt."), ("Wie viel ist eins plus eins?", "Zwei."),
             ("Wie viel ist zwei plus zwei?", "Vier."), ("Tschüss.", "Tschüss!"),
             ("Was machst du?", "Ich lerne."), ("Bist du müde?", "Ein bisschen."),
             ("Hast du geschlafen?", "Ja, ich habe geschlafen."),
             ("Weißt du das?", "Ich weiß es nicht. Bringst du es mir bei?")]

DIALOG = {"tr": TR_DIALOG, "en": EN_DIALOG, "de": DE_DIALOG}


def _cap(s: str) -> str:
    return s[0].upper() + s[1:] if s else s


def _turkish(rng: random.Random) -> str:
    k = rng.random()
    if k < 0.35:
        obj, verbs = rng.choice(TR_DOES)
        return f"{_cap(rng.choice(TR_PEOPLE))} {obj} {rng.choice(verbs)}."
    if k < 0.55:
        return f"{_cap(rng.choice(TR_PEOPLE))} {rng.choice(TR_GOES)} {rng.choice(TR_GO_VERBS)}."
    if k < 0.7:
        return f"{_cap(rng.choice(TR_PEOPLE))} bugün çok {rng.choice(TR_FEEL)}."
    return rng.choice(TR_FACTS)


def _english(rng: random.Random) -> str:
    k = rng.random()
    if k < 0.35:
        obj, verbs = rng.choice(EN_DOES)
        return f"{_cap(rng.choice(EN_PEOPLE))} {rng.choice(verbs)} {obj}."
    if k < 0.55:
        return f"{_cap(rng.choice(EN_PEOPLE))} went {rng.choice(EN_PLACES)}."
    if k < 0.7:
        return f"{_cap(rng.choice(EN_PEOPLE))} is very {rng.choice(EN_FEEL)} today."
    return rng.choice(EN_FACTS)


def _german(rng: random.Random) -> str:
    k = rng.random()
    if k < 0.35:
        obj, verbs = rng.choice(DE_DOES)
        return f"{_cap(rng.choice(DE_PEOPLE))} hat {obj} {rng.choice(verbs)}."
    if k < 0.55:
        return f"{_cap(rng.choice(DE_PEOPLE))} ist {rng.choice(DE_PLACES)} {rng.choice(DE_GO_VERBS)}."
    if k < 0.7:
        return f"{_cap(rng.choice(DE_PEOPLE))} ist heute sehr {rng.choice(DE_FEEL)}."
    return rng.choice(DE_FACTS)


SENTENCE = {"tr": _turkish, "en": _english, "de": _german}


def sentence(rng: random.Random, lang: str | None = None) -> str:
    """One simple sentence in ``lang``. With no language chosen: Turkish or English, half and half."""
    if lang in SENTENCE:
        return SENTENCE[lang](rng)
    return _turkish(rng) if rng.random() < 0.5 else _english(rng)


class Corpus:
    """Endless simple language: ``sample()`` gives (prompt, answer); prompt "" means plain text."""

    def __init__(self, seed: int = 0, folder: str | Path | None = None, max_lines: int = 200_000,
                 lang: str | None = None):
        self.rng = random.Random(seed)
        self.lang = lang                     # the language Ember grows up in; None = never chosen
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
        return " ".join(sentence(self.rng, self.lang) for _ in range(self.rng.randint(1, 4)))

    def sample(self) -> tuple[str, str]:
        if self.rng.random() < 0.3:
            return self.rng.choice(DIALOG.get(self.lang) or TR_DIALOG + EN_DIALOG)
        return "", self.text()

    @staticmethod
    def vocabulary_text() -> list[str]:
        """Text for building the newborn's tokenizer (every word it will hear early on)."""
        rng = random.Random(7)
        # every language it may be brought up in: the tokenizer is built before the language is chosen
        out = [sentence(rng, lang) for lang in ("tr", "en", "de") for _ in range(2000)]
        dialogs = TR_DIALOG + EN_DIALOG + DE_DIALOG
        out += [f"User: {q}\nAssistant: {a}\n" for q, a in dialogs] * 5
        out += [" ".join(TR_PEOPLE + EN_PEOPLE + DE_PEOPLE + TR_FEEL + EN_FEEL + DE_FEEL)] * 5
        return out
