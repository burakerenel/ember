"""Knowledge: what a child is expected to know at each age, 1 to 18.

Ember practises this while it is awake and idle, and feeds on it at meal
times (``feeding.py``). As it grows older, more of it opens up, the way school does:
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

# The language Ember grows up in is chosen when it is set up (see ``EmberRuntime.setup``).
# ``None`` means it was never chosen: an Ember from before the choice existed, which
# keeps hearing what it always heard (Turkish, with some English).
LANGUAGES = ("tr", "en", "de")
# the words that open a thought and an answer, per language
MARKERS = {"tr": ("Düşünce:", "Cevap:"), "en": ("Thought:", "Answer:"), "de": ("Gedanke:", "Antwort:")}
THINK, ANSWER = MARKERS["tr"]


def with_thought(think: str | None, answer: str, lang: str | None = None) -> str:
    t, a = MARKERS.get(lang or "tr", MARKERS["tr"])
    return f"{t} {think} {a} {answer}" if think else answer


Fact = tuple[int, list[str], str, str | None]      # (min age, questions, answer, thought or None)

FACTS_TR: list[Fact] = [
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
]

# the few English lessons an Ember with no chosen language hears beside the Turkish ones
FACTS_EN_FEW: list[Fact] = [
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

FACTS_EN: list[Fact] = FACTS_EN_FEW + [
    # --- everyday life ---------------------------------------------------------------
    (1, ["Who is a mother?"], "A mother is the one who gives birth to us and raises us.", None),
    (1, ["Why do we sleep?", "Why is sleep important?"], "When we sleep we rest and grow.", None),
    (2, ["What do we do before we eat?"], "We wash our hands before we eat.", None),
    (2, ["Do we touch fire?", "Is fire dangerous?"], "No, fire burns. We do not touch fire.", "Fire is hot and it burns."),
    (3, ["How do we cross the street?"], "We cross on the green light, after looking both ways.",
     "Cars can be dangerous, so I look first."),
    (3, ["When do we say thank you?"], "We say thank you when someone helps us.", None),
    (4, ["What are the days of the week?"],
     "Monday, Tuesday, Wednesday, Thursday, Friday, Saturday, Sunday.", None),
    (5, ["How many months are in a year?"], "There are twelve months in a year.", None),
    (5, ["What are the seasons?"], "Spring, summer, autumn and winter.", None),
    (6, ["How many hours are in a day?"], "There are twenty-four hours in a day.", None),
    (6, ["How many minutes are in an hour?"], "There are sixty minutes in an hour.", None),
    (8, ["What is money for?"], "With money we buy the things we need.", None),
    (12, ["What is a budget?"], "A budget is a plan for what you earn and what you spend.", None),
    (16, ["What does it mean to vote?"], "To vote is to take part in choosing who will govern.", None),
    # --- nature and biology ------------------------------------------------------------
    (2, ["What does a dog say?"], "A dog says woof.", None),
    (3, ["What does a cow give us?"], "A cow gives us milk.", None),
    (4, ["What do plants need?"], "Plants need water, sunlight and soil.", None),
    (5, ["How many senses do we have?", "What are our senses?"],
     "We have five senses: sight, hearing, smell, taste and touch.", None),
    (6, ["What do the lungs do?"], "The lungs let us breathe.", None),
    (7, ["What is a mammal?"], "An animal that feeds its babies with milk is a mammal.", None),
    (9, ["What does the skeleton do?"], "The skeleton carries the body and protects the organs.", None),
    (11, ["Where does digestion begin?"], "Digestion begins in the mouth.", None),
    (13, ["What is the difference between a virus and a bacterium?"],
     "A bacterium is a living cell; a virus needs a cell to multiply.", None),
    (15, ["What is evolution?"], "Evolution is the slow change of living things over generations.", None),
    # --- the world and science ------------------------------------------------------
    (3, ["When does the sun rise?"], "The sun rises in the morning.", None),
    (4, ["How many colours are in a rainbow?"], "There are seven colours in a rainbow.", None),
    (6, ["At what temperature does water freeze?"], "Water freezes at zero degrees Celsius.", None),
    (6, ["At what temperature does water boil?"], "Water boils at one hundred degrees Celsius.", None),
    (7, ["Why does the Moon shine?"], "The Moon shines because it reflects the light of the Sun.", None),
    (8, ["How many planets are in the solar system?"], "There are eight planets in the solar system.", None),
    (9, ["Which planet is the biggest?"], "The biggest planet is Jupiter.", None),
    (10, ["What is gravity?"], "Gravity is the force that pulls things toward the Earth.", None),
    (12, ["How fast is light?"], "Light travels about three hundred thousand kilometres a second.", None),
    (14, ["What is an atom?"], "An atom is the smallest building block of matter.", None),
    (16, ["What is an electric current?"], "An electric current is a flow of electric charge.", None),
    # --- geography and history --------------------------------------------------------
    (7, ["Which ocean is the largest?"], "The largest ocean is the Pacific Ocean.", None),
    (9, ["What is the highest mountain on Earth?"], "The highest mountain on Earth is Mount Everest.", None),
    (11, ["Where was writing invented?"], "Writing was first invented in Mesopotamia, by the Sumerians.", None),
    (12, ["Who developed the printing press?"], "Johannes Gutenberg developed the printing press.", None),
    (13, ["When did World War One begin?"], "World War One began in 1914.", None),
    (15, ["When did people first walk on the Moon?"], "People first walked on the Moon in 1969.", None),
    (16, ["What was the Industrial Revolution?"],
     "The time when machines changed how things are made. It began in England.", None),
]

FACTS_DE: list[Fact] = [
    # --- everyday life ---------------------------------------------------------------
    (1, ["Wer ist eine Mutter?"], "Eine Mutter bringt uns zur Welt und zieht uns groß.", None),
    (1, ["Warum schlafen wir?", "Warum ist Schlaf wichtig?"], "Im Schlaf ruhen wir uns aus und wachsen.", None),
    (2, ["Was machen wir vor dem Essen?"], "Vor dem Essen waschen wir uns die Hände.", None),
    (2, ["Fassen wir Feuer an?", "Ist Feuer gefährlich?"], "Nein, Feuer brennt. Wir fassen Feuer nicht an.",
     "Feuer ist heiß und verbrennt."),
    (3, ["Wie gehen wir über die Straße?"], "Wir gehen bei Grün, nachdem wir nach links und rechts geschaut haben.",
     "Autos können gefährlich sein, also schaue ich zuerst."),
    (3, ["Wann sagen wir danke?"], "Wir sagen danke, wenn uns jemand hilft.", None),
    (4, ["Wie viele Tage hat eine Woche?"], "Eine Woche hat sieben Tage.", None),
    (4, ["Wie heißen die Wochentage?"],
     "Montag, Dienstag, Mittwoch, Donnerstag, Freitag, Samstag, Sonntag.", None),
    (5, ["Wie viele Monate hat ein Jahr?"], "Ein Jahr hat zwölf Monate.", None),
    (5, ["Wie heißen die Jahreszeiten?"], "Frühling, Sommer, Herbst und Winter.", None),
    (6, ["Wie viele Stunden hat ein Tag?"], "Ein Tag hat vierundzwanzig Stunden.", None),
    (6, ["Wie viele Minuten hat eine Stunde?"], "Eine Stunde hat sechzig Minuten.", None),
    (8, ["Wozu ist Geld da?"], "Mit Geld kaufen wir, was wir brauchen.", None),
    (12, ["Was ist ein Budget?"], "Ein Budget ist ein Plan für Einnahmen und Ausgaben.", None),
    (16, ["Was bedeutet wählen?"], "Wählen heißt mitbestimmen, wer regiert.", None),
    # --- nature and biology ------------------------------------------------------------
    (2, ["Was sagt die Katze?"], "Die Katze sagt miau.", None),
    (2, ["Was sagt der Hund?"], "Der Hund sagt wau wau.", None),
    (3, ["Was gibt uns die Kuh?"], "Die Kuh gibt uns Milch.", None),
    (3, ["Wo leben Fische?"], "Fische leben im Wasser.", None),
    (4, ["Was brauchen Pflanzen?"], "Pflanzen brauchen Wasser, Sonne und Erde.", None),
    (5, ["Wie viele Sinne haben wir?", "Welche Sinne haben wir?"],
     "Wir haben fünf Sinne: Sehen, Hören, Riechen, Schmecken und Tasten.", None),
    (6, ["Was macht das Herz?"], "Das Herz pumpt das Blut durch den ganzen Körper.", None),
    (6, ["Was macht die Lunge?"], "Mit der Lunge atmen wir.", None),
    (7, ["Was ist ein Säugetier?"], "Ein Tier, das seine Jungen mit Milch ernährt, ist ein Säugetier.", None),
    (7, ["Ist ein Wal ein Fisch?"], "Nein, ein Wal ist ein Säugetier.",
     "Ein Wal ernährt sein Junges mit Milch, also ist er ein Säugetier."),
    (8, ["Was ist Fotosynthese?"], "Pflanzen stellen mit Sonnenlicht ihre eigene Nahrung her.", None),
    (9, ["Wozu dient das Skelett?"], "Das Skelett trägt den Körper und schützt die Organe.", None),
    (10, ["Was ist eine Zelle?"], "Die Zelle ist der kleinste Baustein des Lebens.", None),
    (11, ["Wo beginnt die Verdauung?"], "Die Verdauung beginnt im Mund.", None),
    (12, ["Was ist DNA?"], "Die DNA trägt die Erbinformation der Lebewesen.", None),
    (13, ["Was ist der Unterschied zwischen Virus und Bakterium?"],
     "Ein Bakterium ist eine lebende Zelle; ein Virus braucht eine Zelle, um sich zu vermehren.", None),
    (15, ["Was ist Evolution?"], "Evolution ist die langsame Veränderung der Lebewesen über Generationen.", None),
    # --- the world and science ------------------------------------------------------
    (3, ["Wann geht die Sonne auf?"], "Die Sonne geht am Morgen auf.", None),
    (4, ["Wie viele Farben hat der Regenbogen?"], "Der Regenbogen hat sieben Farben.", None),
    (5, ["Worum dreht sich die Erde?"], "Die Erde dreht sich um die Sonne.", None),
    (6, ["Bei wie viel Grad gefriert Wasser?"], "Wasser gefriert bei null Grad Celsius.", None),
    (6, ["Bei wie viel Grad kocht Wasser?"], "Wasser kocht bei hundert Grad Celsius.", None),
    (7, ["Warum leuchtet der Mond?"], "Der Mond leuchtet, weil er das Licht der Sonne zurückwirft.", None),
    (8, ["Wie viele Kontinente gibt es?"], "Es gibt sieben Kontinente.", None),
    (8, ["Wie viele Planeten hat das Sonnensystem?"], "Das Sonnensystem hat acht Planeten.", None),
    (9, ["Welcher Planet ist der größte?"], "Der größte Planet ist Jupiter.", None),
    (10, ["Was ist die Schwerkraft?"], "Die Schwerkraft ist die Kraft, die alles zur Erde zieht.", None),
    (12, ["Wie schnell ist das Licht?"], "Licht legt etwa dreihunderttausend Kilometer in der Sekunde zurück.", None),
    (14, ["Was ist ein Atom?"], "Ein Atom ist der kleinste Baustein der Materie.", None),
    (16, ["Was ist elektrischer Strom?"], "Elektrischer Strom ist fließende elektrische Ladung.", None),
    # --- geography and history --------------------------------------------------------
    (7, ["Welcher Ozean ist der größte?"], "Der größte Ozean ist der Pazifik.", None),
    (9, ["Welcher Berg ist der höchste der Erde?"], "Der höchste Berg der Erde ist der Mount Everest.", None),
    (11, ["Wo wurde die Schrift erfunden?"], "Die Schrift wurde in Mesopotamien von den Sumerern erfunden.", None),
    (12, ["Wer hat den Buchdruck entwickelt?"], "Johannes Gutenberg hat den Buchdruck entwickelt.", None),
    (13, ["Wann begann der Erste Weltkrieg?"], "Der Erste Weltkrieg begann 1914.", None),
    (14, ["Wann endete der Zweite Weltkrieg?"], "Der Zweite Weltkrieg endete 1945.", None),
    (15, ["Wann betrat der Mensch zum ersten Mal den Mond?"], "Der Mensch betrat 1969 zum ersten Mal den Mond.", None),
    (16, ["Was war die Industrielle Revolution?"],
     "Die Zeit, in der Maschinen die Herstellung veränderten. Sie begann in England.", None),
]

FACTS_BY_LANGUAGE: dict[str, list[Fact]] = {"tr": FACTS_TR, "en": FACTS_EN, "de": FACTS_DE}
FACTS: list[Fact] = FACTS_TR + FACTS_EN_FEW        # no language chosen

TR_NUM = ["sıfır", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz", "on"]
DE_NUM = ["null", "eins", "zwei", "drei", "vier", "fünf", "sechs", "sieben", "acht", "neun", "zehn"]

# the wording of each kind of math question, per language
MATH = {
    "tr": {"count": "Sayabilir misin?", "apples": "{a} elmam var, {b} elma daha aldım. Kaç elmam oldu?",
           "apples_think": "{a} elmadan sayarım: {steps}.", "apples_answer": "{n} elma.",
           "plus": "{a} artı {b} kaç eder?", "minus": "{a} eksi {b} kaç eder?", "times": "{a} kere {b} kaç eder?",
           "divided": "{a} bölü {b} kaç eder?", "so": "o halde", "percent": "{n} sayısının yüzde {p} kaçtır?",
           "area": "Kenarları {w} ve {h} metre olan dikdörtgenin alanı kaç metrekaredir?", "area_word": "Alan",
           "area_answer": "{n} metrekare.", "x": "{a}x + {b} = {c} ise x kaçtır?"},
    "en": {"count": "Can you count?", "apples": "I have {a} apples and get {b} more. How many apples?",
           "apples_think": "{a}, then I count on: {steps}.", "apples_answer": "{n} apples.",
           "plus": "What is {a} plus {b}?", "minus": "What is {a} minus {b}?", "times": "What is {a} times {b}?",
           "divided": "What is {a} divided by {b}?", "so": "so", "percent": "What is {p} percent of {n}?",
           "area": "What is the area of a {w} by {h} metre rectangle?", "area_word": "Area",
           "area_answer": "{n} square metres.", "x": "If {a}x + {b} = {c}, what is x?"},
    "de": {"count": "Kannst du zählen?", "apples": "Ich habe {a} Äpfel und bekomme {b} dazu. Wie viele Äpfel habe ich?",
           "apples_think": "{a}, dann zähle ich weiter: {steps}.", "apples_answer": "{n} Äpfel.",
           "plus": "Wie viel ist {a} plus {b}?", "minus": "Wie viel ist {a} minus {b}?",
           "times": "Wie viel ist {a} mal {b}?", "divided": "Wie viel ist {a} geteilt durch {b}?", "so": "also",
           "percent": "Wie viel sind {p} Prozent von {n}?",
           "area": "Wie groß ist die Fläche eines Rechtecks mit {w} und {h} Metern?", "area_word": "Fläche",
           "area_answer": "{n} Quadratmeter.", "x": "Wenn {a}x + {b} = {c}, wie groß ist x?"},
}


def math_lesson(age: int, rng: random.Random, lang: str | None = None) -> tuple[str, str]:
    """A math question for this age, with the thinking spelled out. With no language
    chosen it is Turkish, and English one time in four."""
    if lang is None:
        en = rng.random() < 0.25
        w, mark = MATH["en" if en else "tr"], None
    else:
        w, mark = MATH[lang], lang

    def thought(think: str, answer: str) -> str:
        return with_thought(think, answer, mark)

    if age <= 2:
        n = rng.randint(1, 5)
        if w is MATH["tr"]:
            return w["count"], ", ".join(TR_NUM[1:n + 1]).capitalize() + "."
        if w is MATH["de"]:
            return w["count"], ", ".join(DE_NUM[1:n + 1]).capitalize() + "."
        return w["count"], " ".join(str(i) + "," for i in range(1, n + 1)).rstrip(",") + "."
    if age <= 4:
        a, b = rng.randint(1, 5), rng.randint(1, 4)
        steps = ", ".join(str(a + i) for i in range(1, b + 1))
        return (w["apples"].format(a=a, b=b),
                thought(w["apples_think"].format(a=a, steps=steps), w["apples_answer"].format(n=a + b)))
    if age <= 6:
        a, b = rng.randint(0, 10), rng.randint(0, 10)
        if rng.random() < 0.5:
            return w["plus"].format(a=a, b=b), thought(f"{a} + {b} = {a + b}.", str(a + b))
        a, b = max(a, b), min(a, b)
        return w["minus"].format(a=a, b=b), thought(f"{a} - {b} = {a - b}.", str(a - b))
    if age <= 10:
        k = rng.random()
        if k < 0.4:
            a, b = rng.randint(2, 10), rng.randint(2, 10)
            return w["times"].format(a=a, b=b), thought(f"{a} x {b} = {a * b}.", str(a * b))
        a, b = rng.randint(10, 99), rng.randint(10, 99)
        ta, tb, oa, ob = a // 10 * 10, b // 10 * 10, a % 10, b % 10
        return w["plus"].format(a=a, b=b), thought(f"{ta} + {tb} = {ta + tb}. {oa} + {ob} = {oa + ob}. "
                                                   f"{ta + tb} + {oa + ob} = {a + b}.", str(a + b))
    if age <= 14:
        k = rng.random()
        if k < 0.35:
            b = rng.randint(2, 12)
            c = rng.randint(2, 12)
            a = b * c
            return w["divided"].format(a=a, b=b), thought(f"{b} x {c} = {a}, {w['so']} {a} / {b} = {c}.", str(c))
        if k < 0.7:
            p = rng.choice([10, 20, 25, 50, 75])
            n = rng.choice([20, 40, 60, 80, 100, 200, 400])
            r = n * p // 100
            return w["percent"].format(n=n, p=p), thought(f"{n} / 100 = {n / 100:g}. {n / 100:g} x {p} = {r}.", str(r))
        wd, h = rng.randint(2, 15), rng.randint(2, 15)
        return (w["area"].format(w=wd, h=h),
                thought(f"{w['area_word']} = {wd} x {h} = {wd * h}.", w["area_answer"].format(n=wd * h)))
    a, x = rng.randint(2, 9), rng.randint(1, 12)
    b = rng.randint(1, 20)
    c = a * x + b
    return w["x"].format(a=a, b=b, c=c), thought(f"{a}x = {c} - {b} = {c - b}. x = {c - b} / {a} = {x}.", f"x = {x}")


class Knowledge:
    """Samples age-appropriate lessons: ``sample(age)`` -> (question, answer), in the
    language Ember grows up in (``lang``; ``None`` = never chosen)."""

    def __init__(self, seed: int = 0, folder: str | Path | None = None, lang: str | None = None):
        self.rng = random.Random(seed)
        self.lang = lang
        self.extra: list[Fact] = []          # lessons added from EMBER_KNOWLEDGE, in any language
        if folder:
            for f in sorted(Path(folder).glob("*.jsonl")):
                for line in f.read_text(encoding="utf-8").splitlines():
                    try:
                        d = json.loads(line)
                        self.extra.append((int(d["age"]), [d["q"]], d["a"], d.get("think")))
                    except (ValueError, KeyError, TypeError):
                        continue

    @property
    def facts(self) -> list[Fact]:
        return FACTS_BY_LANGUAGE.get(self.lang, FACTS) + self.extra

    def open_facts(self, age: float) -> list:
        return [f for f in self.facts if f[0] <= age]

    def sample(self, age: float) -> tuple[str, str]:
        facts = self.open_facts(age)
        if not facts or self.rng.random() < 0.4:
            # math: mostly at this age's level, sometimes a review of earlier years
            level = int(age) if self.rng.random() < 0.7 else self.rng.randint(1, max(1, int(age)))
            return math_lesson(max(1, level), self.rng, self.lang)
        _, qs, a, think = self.rng.choice(facts)
        return self.rng.choice(qs), with_thought(think, a, self.lang)


AGE = {"tr": (("Kaç yaşındasın?", "Yaşın kaç?"), "{age} yaşındayım."),
       "en": (("How old are you?", "What is your age?"), "I am {age} years old."),
       "de": (("Wie alt bist du?",), "Ich bin {age} Jahre alt.")}
NAME = {"tr": (("Adın ne?", "Senin adın ne?", "Sen kimsin?", "İsmin ne?"), "Benim adım {name}."),
        "en": (("What is your name?", "Who are you?", "What are you called?"), "My name is {name}."),
        "de": (("Wie heißt du?", "Wer bist du?", "Wie ist dein Name?"), "Ich heiße {name}.")}
GENDERS = ("girl", "boy")
GENDER = {"tr": (("Kız mısın erkek mi?", "Sen kız mısın?", "Sen erkek misin?"),
                 {"girl": "Ben bir kızım.", "boy": "Ben bir erkeğim."}),
          "en": (("Are you a girl or a boy?", "Are you a girl?", "Are you a boy?"),
                 {"girl": "I am a girl.", "boy": "I am a boy."}),
          "de": (("Bist du ein Mädchen oder ein Junge?", "Bist du ein Mädchen?", "Bist du ein Junge?"),
                 {"girl": "Ich bin ein Mädchen.", "boy": "Ich bin ein Junge."})}


def age_lessons(age: int, lang: str | None = None) -> list[tuple[str, str, str]]:
    """'How old are you?' as (key, question, answer); rewritten every night."""
    if lang is None:
        return ([("ember.age", q, AGE["tr"][1].format(age=age)) for q in AGE["tr"][0]]
                + [("ember.age.en", "How old are you?", AGE["en"][1].format(age=age))])
    qs, a = AGE[lang]
    return [("ember.age", q, a.format(age=age)) for q in qs]


def identity_lessons(lang: str, name: str | None, gender: str | None) -> list[tuple[str, str, str]]:
    """Who Ember is, as (key, question, answer): the name and gender it was given at setup."""
    out = []
    if name:
        qs, a = NAME[lang]
        out += [("ember.name", q, a.format(name=name)) for q in qs]
    if gender in GENDERS:
        qs, answers = GENDER[lang]
        out += [("ember.gender", q, answers[gender]) for q in qs]
    return out
