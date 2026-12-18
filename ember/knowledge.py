"""Knowledge: what a child is expected to know at each age, 1 to 18.

The birth shortcut trains a newborn brain up to a chosen age. As the run goes on
and the age climbs, more of this curriculum opens up, the way school does:
counting first, then small sums, times tables, fractions, equations; and from
biology, history, geography and everyday life, the facts that fit each age.

Many answers come with a short thought before them ("Düşünce: ... Cevap: ..."),
so Ember learns to think a step before it answers. The scene shows that thought
before the answer. On a tiny brain the thinking stays shallow: mostly it learns
the shape of a thought and the examples it saw often. Sums it has not seen may
come out wrong; that is honest for a brain this small.

Everything here is plain data or simple number generators, and it can be
extended by dropping more ``.jsonl`` files into ``EMBER_KNOWLEDGE`` (one
``{"age": 7, "q": "...", "a": "...", "think": "..."}`` per line).
"""
from __future__ import annotations

import json
import random
from pathlib import Path

THINK, ANSWER = "Düşünce:", "Cevap:"


def with_thought(think: str | None, answer: str) -> str:
    return f"{THINK} {think} {ANSWER} {answer}" if think else answer


# (min age, questions, answer, thought or None). Turkish first, English after.
FACTS: list[tuple[int, list[str], str, str | None]] = [
    # --- everyday life ---------------------------------------------------------------
    (1, ["Anne kimdir?"], "Anne bizi doğuran ve büyüten kişidir.", None),
    (1, ["Uyku neden önemli?", "Neden uyuruz?"], "Uyuyunca dinleniriz ve büyürüz.", None),
    (2, ["Yemekten önce ne yaparız?"], "Yemekten önce ellerimizi yıkarız.", None),
    (2, ["Ateşe dokunur muyuz?", "Ateş tehlikeli mi?"], "Hayır, ateş yakar. Ateşe dokunmayız.",
     "Ateş sıcaktır ve yakar."),
    (3, ["Karşıdan karşıya nasıl geçeriz?"], "Yeşil ışıkta, sağa sola bakarak geçeriz.",
     "Arabalar tehlikeli olabilir, önce bakmalıyım."),
    (3, ["Teşekkür ne zaman edilir?"], "Biri bize yardım edince teşekkür ederiz.", None),
    (4, ["Bir haftada kaç gün vardır?"], "Bir haftada yedi gün vardır.", None),
    (4, ["Haftanın günleri nelerdir?"],
     "Pazartesi, salı, çarşamba, perşembe, cuma, cumartesi, pazar.", None),
    (5, ["Bir yılda kaç ay vardır?"], "Bir yılda on iki ay vardır.", None),
    (5, ["Mevsimler nelerdir?"], "İlkbahar, yaz, sonbahar ve kış.", None),
    (6, ["Bir günde kaç saat vardır?"], "Bir günde yirmi dört saat vardır.", None),
    (6, ["Bir saatte kaç dakika vardır?"], "Bir saatte altmış dakika vardır.", None),
    (8, ["Para ne işe yarar?"], "Para ile ihtiyacımız olan şeyleri alırız.", None),
    (10, ["Acil durumda hangi numarayı ararız?"], "Türkiye'de acil durumda 112'yi ararız.", None),
    (12, ["Bütçe nedir?"], "Bütçe, gelirini ve harcamalarını önceden planlamaktır.", None),
    (16, ["Oy vermek ne demek?"], "Oy vermek, seçimde kimin yöneteceğine katılmaktır.", None),
    # --- nature and biology ------------------------------------------------------------
    (2, ["Kedi ne der?"], "Kedi miyav der.", None),
    (2, ["Köpek ne der?"], "Köpek hav hav der.", None),
    (3, ["İnek bize ne verir?"], "İnek bize süt verir.", None),
    (3, ["Balıklar nerede yaşar?"], "Balıklar suda yaşar.", None),
    (4, ["Bitkiler neye ihtiyaç duyar?"], "Bitkiler suya, güneşe ve toprağa ihtiyaç duyar.", None),
    (5, ["Kaç duyumuz var?", "Duyularımız nelerdir?"],
     "Beş duyumuz var: görme, işitme, koklama, tatma ve dokunma.", None),
    (6, ["Kalp ne işe yarar?"], "Kalp kanı bütün vücuda pompalar.", None),
    (6, ["Ciğerler ne işe yarar?", "Akciğerler ne yapar?"], "Akciğerler nefes almamızı sağlar.", None),
    (7, ["Memeli hayvan nedir?"], "Yavrusunu sütle besleyen hayvana memeli denir.", None),
    (7, ["Balina balık mıdır?"], "Hayır, balina bir memelidir.",
     "Balina yavrusunu sütle besler, bu yüzden memelidir."),
    (8, ["Fotosentez nedir?"], "Bitkilerin güneş ışığıyla kendi besinini yapmasıdır.", None),
    (9, ["İskeletin görevi nedir?"], "İskelet vücudu taşır ve organları korur.", None),
    (10, ["Hücre nedir?"], "Hücre, canlıların en küçük yapı birimidir.", None),
    (11, ["Sindirim nerede başlar?"], "Sindirim ağızda başlar.", None),
    (12, ["DNA nedir?"], "DNA, canlıların kalıtım bilgisini taşıyan moleküldür.", None),
    (13, ["Virüs ile bakteri arasındaki fark nedir?"],
     "Bakteri canlı bir hücredir, virüs ise çoğalmak için bir hücreye ihtiyaç duyar.", None),
    (15, ["Evrim nedir?"], "Canlıların nesiller boyunca yavaş yavaş değişmesidir.", None),
    # --- the world and science ------------------------------------------------------
    (3, ["Güneş ne zaman doğar?"], "Güneş sabah doğar.", None),
    (4, ["Gökkuşağında kaç renk vardır?"], "Gökkuşağında yedi renk vardır.", None),
    (5, ["Dünya neyin etrafında döner?"], "Dünya Güneş'in etrafında döner.", None),
    (6, ["Su kaç derecede donar?"], "Su sıfır derecede donar.", None),
    (6, ["Su kaç derecede kaynar?"], "Su yüz derecede kaynar.", None),
    (7, ["Ay neden parlar?"], "Ay, Güneş'in ışığını yansıttığı için parlar.", None),
    (8, ["Kaç kıta vardır?"], "Yedi kıta vardır.", None),
    (8, ["Güneş sisteminde kaç gezegen var?"], "Güneş sisteminde sekiz gezegen var.", None),
    (9, ["En büyük gezegen hangisidir?"], "En büyük gezegen Jüpiter'dir.", None),
    (10, ["Yer çekimi nedir?"], "Cisimleri Dünya'ya doğru çeken kuvvettir.", None),
    (12, ["Işık hızı ne kadardır?"], "Işık saniyede yaklaşık üç yüz bin kilometre gider.", None),
    (14, ["Atom nedir?"], "Atom, maddenin en küçük yapı taşıdır.", None),
    (16, ["Elektrik akımı nedir?"], "Elektrik akımı, elektrik yüklerinin akmasıdır.", None),
    # --- geography and history --------------------------------------------------------
    (5, ["Türkiye'nin başkenti neresidir?"], "Türkiye'nin başkenti Ankara'dır.", None),
    (6, ["Türkiye'nin en kalabalık şehri hangisidir?"], "Türkiye'nin en kalabalık şehri İstanbul'dur.", None),
    (7, ["Türkiye kaç denizle çevrilidir?", "Türkiye'nin denizleri hangileridir?"],
     "Türkiye üç denizle çevrilidir: Karadeniz, Ege ve Akdeniz.", None),
    (7, ["Türkiye Cumhuriyeti'nin kurucusu kimdir?"], "Türkiye Cumhuriyeti'nin kurucusu Mustafa Kemal Atatürk'tür.",
     None),
    (8, ["Cumhuriyet ne zaman ilan edildi?"], "Cumhuriyet 29 Ekim 1923'te ilan edildi.", None),
    (9, ["İstanbul ne zaman fethedildi?"], "İstanbul 1453'te fethedildi.", None),
    (9, ["İstanbul'u kim fethetti?"], "İstanbul'u Fatih Sultan Mehmet fethetti.", None),
    (10, ["Kurtuluş Savaşı ne zaman bitti?"], "Kurtuluş Savaşı 1922'de kazanıldı.", None),
    (11, ["Yazı ilk kez nerede bulundu?"], "Yazı ilk kez Mezopotamya'da, Sümerler tarafından bulundu.", None),
    (12, ["Matbaayı kim geliştirdi?"], "Matbaayı Johannes Gutenberg geliştirdi.", None),
    (13, ["Birinci Dünya Savaşı ne zaman başladı?"], "Birinci Dünya Savaşı 1914'te başladı.", None),
    (14, ["İkinci Dünya Savaşı ne zaman bitti?"], "İkinci Dünya Savaşı 1945'te bitti.", None),
    (15, ["İnsan Ay'a ilk ne zaman ayak bastı?"], "İnsan Ay'a ilk kez 1969'da ayak bastı.", None),
    (16, ["Sanayi Devrimi nedir?"], "Makinelerin üretimi değiştirdiği dönemdir, İngiltere'de başladı.", None),
    # --- English ------------------------------------------------------------------------
    (2, ["What does a cat say?"], "A cat says meow.", None),
    (3, ["Where do fish live?"], "Fish live in water.", None),
    (4, ["How many days are in a week?"], "There are seven days in a week.", None),
    (5, ["What does the Earth go around?"], "The Earth goes around the Sun.", None),
    (6, ["What does the heart do?"], "The heart pumps blood through the body.", None),
    (7, ["Is a whale a fish?"], "No, a whale is a mammal.", "A whale feeds its baby with milk."),
    (8, ["How many continents are there?"], "There are seven continents.", None),
    (8, ["What is photosynthesis?"], "Plants making their own food with sunlight.", None),
    (10, ["What is a cell?"], "A cell is the smallest unit of life.", None),
    (12, ["What is DNA?"], "DNA carries the genetic information of living things.", None),
    (14, ["When did World War Two end?"], "World War Two ended in 1945.", None),
]

TR_NUM = ["sıfır", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz", "on"]


def math_lesson(age: int, rng: random.Random) -> tuple[str, str]:
    """A math question for this age, with the thinking spelled out."""
    en = rng.random() < 0.25
    if age <= 2:
        n = rng.randint(1, 5)
        if en:
            return "Can you count?", " ".join(str(i) + "," for i in range(1, n + 1)).rstrip(",") + "."
        return "Sayabilir misin?", ", ".join(TR_NUM[1:n + 1]).capitalize() + "."
    if age <= 4:
        a, b = rng.randint(1, 5), rng.randint(1, 4)
        steps = ", ".join(str(a + i) for i in range(1, b + 1))
        if en:
            return (f"I have {a} apples and get {b} more. How many apples?",
                    with_thought(f"{a}, then I count on: {steps}.", f"{a + b} apples."))
        return (f"{a} elmam var, {b} elma daha aldım. Kaç elmam oldu?",
                with_thought(f"{a} elmadan sayarım: {steps}.", f"{a + b} elma."))
    if age <= 6:
        a, b = rng.randint(0, 10), rng.randint(0, 10)
        if rng.random() < 0.5:
            q = f"{a} artı {b} kaç eder?" if not en else f"What is {a} plus {b}?"
            return q, with_thought(f"{a} + {b} = {a + b}.", str(a + b))
        a, b = max(a, b), min(a, b)
        q = f"{a} eksi {b} kaç eder?" if not en else f"What is {a} minus {b}?"
        return q, with_thought(f"{a} - {b} = {a - b}.", str(a - b))
    if age <= 10:
        k = rng.random()
        if k < 0.4:
            a, b = rng.randint(2, 10), rng.randint(2, 10)
            q = f"{a} kere {b} kaç eder?" if not en else f"What is {a} times {b}?"
            return q, with_thought(f"{a} x {b} = {a * b}.", str(a * b))
        a, b = rng.randint(10, 99), rng.randint(10, 99)
        ta, tb, oa, ob = a // 10 * 10, b // 10 * 10, a % 10, b % 10
        q = f"{a} artı {b} kaç eder?" if not en else f"What is {a} plus {b}?"
        return q, with_thought(f"{ta} + {tb} = {ta + tb}. {oa} + {ob} = {oa + ob}. "
                               f"{ta + tb} + {oa + ob} = {a + b}.", str(a + b))
    if age <= 14:
        k = rng.random()
        if k < 0.35:
            b = rng.randint(2, 12)
            c = rng.randint(2, 12)
            a = b * c
            q = f"{a} bölü {b} kaç eder?" if not en else f"What is {a} divided by {b}?"
            return q, with_thought(f"{b} x {c} = {a}, o halde {a} / {b} = {c}.", str(c))
        if k < 0.7:
            p = rng.choice([10, 20, 25, 50, 75])
            n = rng.choice([20, 40, 60, 80, 100, 200, 400])
            r = n * p // 100
            q = f"{n} sayısının yüzde {p} kaçtır?" if not en else f"What is {p} percent of {n}?"
            return q, with_thought(f"{n} / 100 = {n / 100:g}. {n / 100:g} x {p} = {r}.", str(r))
        w, h = rng.randint(2, 15), rng.randint(2, 15)
        q = (f"Kenarları {w} ve {h} metre olan dikdörtgenin alanı kaç metrekaredir?" if not en
             else f"What is the area of a {w} by {h} metre rectangle?")
        return q, with_thought(f"Alan = {w} x {h} = {w * h}.", f"{w * h} metrekare." if not en else f"{w * h} square metres.")
    a, x = rng.randint(2, 9), rng.randint(1, 12)
    b = rng.randint(1, 20)
    c = a * x + b
    q = f"{a}x + {b} = {c} ise x kaçtır?" if not en else f"If {a}x + {b} = {c}, what is x?"
    return q, with_thought(f"{a}x = {c} - {b} = {c - b}. x = {c - b} / {a} = {x}.", f"x = {x}")


class Knowledge:
    """Samples age-appropriate lessons: ``sample(age)`` -> (question, answer)."""

    def __init__(self, seed: int = 0, folder: str | Path | None = None):
        self.rng = random.Random(seed)
        self.facts = list(FACTS)
        if folder:
            for f in sorted(Path(folder).glob("*.jsonl")):
                for line in f.read_text(encoding="utf-8").splitlines():
                    try:
                        d = json.loads(line)
                        self.facts.append((int(d["age"]), [d["q"]], d["a"], d.get("think")))
                    except (ValueError, KeyError, TypeError):
                        continue

    def open_facts(self, age: float) -> list:
        return [f for f in self.facts if f[0] <= age]

    def sample(self, age: float) -> tuple[str, str]:
        facts = self.open_facts(age)
        if not facts or self.rng.random() < 0.4:
            # math: mostly at this age's level, sometimes a review of earlier years
            level = int(age) if self.rng.random() < 0.7 else self.rng.randint(1, max(1, int(age)))
            return math_lesson(max(1, level), self.rng)
        _, qs, a, think = self.rng.choice(facts)
        return self.rng.choice(qs), with_thought(think, a)


GENDER = {"kız": ("Ben bir kızım.", "I am a girl."), "erkek": ("Ben bir erkeğim.", "I am a boy.")}


def identity_lessons(name: str = "", gender: str = "", birthplace: str = "", father: str = "",
                     mother: str = "", age: int | None = None) -> list[tuple[str, str, str]]:
    """The identity from the birth form, as (key, question, answer). The form has
    a field for each, so nothing has to be guessed from free text."""
    out: list[tuple[str, str, str]] = []

    def add(key: str, qs: list[str], answer: str) -> None:
        out.extend((key, q, answer) for q in qs)

    if name:
        add("ember.name", ["Adın ne?", "Senin adın ne?", "İsmin ne?", "Sen kimsin?", "Kendini tanıtır mısın?"],
            f"Benim adım {name}.")
        add("ember.name.en", ["What is your name?", "Who are you?"], f"My name is {name}.")
    if gender in GENDER:
        tr, en = GENDER[gender]
        add("ember.gender", ["Kız mısın, erkek mi?", "Cinsiyetin ne?"], tr)
        add("ember.gender.en", ["Are you a boy or a girl?"], en)
    if birthplace:
        add("ember.birthplace", ["Nerede doğdun?", "Doğum yerin neresi?", "Nerelisin?"],
            f"Doğum yerim {birthplace}.")
        add("ember.birthplace.en", ["Where were you born?"], f"I was born in {birthplace}.")
    if father:
        add("ember.father", ["Babanın adı ne?", "Baban kim?", "Babanın ismi ne?"], f"Babamın adı {father}.")
        add("ember.father.en", ["What is your father's name?"], f"My father's name is {father}.")
    if mother:
        add("ember.mother", ["Annenin adı ne?", "Annen kim?", "Annenin ismi ne?"], f"Annemin adı {mother}.")
        add("ember.mother.en", ["What is your mother's name?"], f"My mother's name is {mother}.")
    if age is not None:
        add("ember.age", ["Kaç yaşındasın?", "Yaşın kaç?"], f"{age} yaşındayım.")
        add("ember.age.en", ["How old are you?"], f"I am {age} years old.")
    return out
