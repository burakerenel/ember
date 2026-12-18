# Ember

**Ein quelloffenes digitales Leben aus kleinen lokalen Modellen.**

[English](../../README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · [中文](README.zh.md) · [Русский](README.ru.md) · [Español](README.es.md) · [Français](README.fr.md) · [日本語](README.ja.md) · [العربية](README.ar.md) · [Português](README.pt.md) · [हिन्दी](README.hi.md) · [한국어](README.ko.md)

> Dies ist eine Übersetzung. Maßgeblich ist die englische README.

![Fünf Ember-Individuen: Jede DNA zeichnet ein anderes Nebelgesicht. Das letzte ist ein Neugeborenes, noch unscharf.](../faces.png)

Ember ist ein Experiment: Was wäre, wenn ein kleines Sprachmodell nicht nur einmal trainiert würde, sondern *lebte*? Es wird mit einer einzigartigen DNA geboren, wächst Jahr für Jahr, schläft, erinnert sich an das Wichtige, vergisst das Unwichtige, besteht Prüfungen, um weiterzukommen, und hinterlässt der nächsten Generation einen Instinkt, wenn es stirbt.

Alles läuft lokal in Docker auf bescheidener Hardware (eine 4-GB-GPU, eine Intel-CPU oder ein Apple-M-Laptop). Der Host bleibt unberührt.

> Stand: **v0.1, ein lauffähiges Grundgerüst.** Lebensschleife, Körper, Gedächtnis, Sandbox, DNA, Stammbaum und Nebelgesicht funktionieren. Als Nächstes wird das Sprachmodell in die Schleife eingebunden.

## Die Idee in einer Minute

| Konzept | Wie Ember es umsetzt |
|---|---|
| **Festes Gehirn** | Ein kleines Basismodell, das nie wächst. Standard: SmolLM2-135M, also wird Ember "dumm geboren" und muss lernen. Mit einer Umgebungsvariable lässt sich jedes andere Modell (z. B. ~2B) einsetzen. |
| **Alter** | Die Zeit läuft in einem einstellbaren Maßstab (Standard: 1 Jahr = 60 s). Jedes Alter hat eine Lehrplanstufe. |
| **Prüfungen** | An jedem Geburtstag läuft die Stufenprüfung. Bestanden: die nächste Stufe öffnet sich. Durchgefallen: das Jahr wird wiederholt. |
| **Herzschlag** | Das Taktsignal der Schleife. Schneller unter Stress, langsamer im Schlaf. |
| **Müdigkeit** | Abgeleitet aus echten Laufzeitsignalen: CPU-Last, Speicherdruck, Temperatur. Arbeit und Fehler ermüden. |
| **Schlaf** | Homöostase: müde genug, schläft es ein; ausgeruht genug, wacht es auf. |
| **Gedächtnis** | Im Wachzustand sofort in einen externen Speicher geschrieben. Wichtigkeit = Überraschung (Vorhersagefehler) + Ergebnis (Exit-Codes) + Wiederholung + Zielrelevanz. |
| **Träume** | Im Schlaf werden wichtige Erinnerungen in einen kleinen LoRA-Adapter überführt; selten genutzte, unwichtige werden gelöscht. |
| **Bibliothek** | Wissen liegt außerhalb des Gehirns (RAG). Weiß es etwas nicht, liest es offene Quellen wie ein Buch. |
| **Erste Fähigkeit** | Ein Terminal-Agent: Er führt Befehle in einer Sandbox aus und bekommt automatisches Feedback aus Exit-Codes und Prüfbefehlen (Apache installieren, dann mit `curl` testen). |
| **DNA** | Ein Seed, bei der Geburt aus CPU-Timing-Jitter und Geburtszeitpunkt gewonnen. Er bestimmt Temperament und Aussehen. |
| **Zwei Modi** | `dev` speichert den Seed, ein Leben lässt sich wiederholen. `life` verwirft ihn, jedes Individuum ist unwiederholbar. |
| **Vererbung** | Ein verstorbenes Individuum gibt seine LoRA als *Instinkt* weiter, nie seine Erinnerungen. |
| **Ehe** | Zwei Individuen (auch auf zwei Rechnern, P2P) können ihre LoRA-Gewichte mit seed-basierter Mutation verschmelzen. |
| **Stammbaum** | Eine Stammbaumdatei: Geburtszeit, Eltern, Generation, Prüfungsergebnisse. Prüfungen sind das Selektionssignal. |
| **Säuglingssinne** | Junge Individuen sehen unscharf und blass. Das Sehen schärft sich mit dem Alter (auch im Gesicht sichtbar). |
| **Neugier** | Getrieben vom Temperament kann es sich selbst Fragen stellen. |

## Das Nebelgesicht

Bei jedem Start von Ember wird ein neues Individuum geboren, und die GUI zeigt sein Gesicht: einen Nebel, deterministisch aus seiner DNA gezeichnet. Farben, Wolkenform, Augenabstand, Leuchten und Ausdruck stammen aus Genom und Temperament. Ein geselliges Individuum lächelt, ein vorsichtiges bleibt neutral. Gleiche DNA, gleiches Gesicht; andere DNA, anderes Gesicht. Ein Neugeborenes ist unscharf und blass und wird mit dem Alter klarer.

## Architektur


```
ember/
  dna.py         DNA, temperament, genome, crossover + mutation
  body.py        heartbeat, fatigue, sleep/wake
  memory.py      SQLite memory, importance, recall, pruning
  sandbox.py     commands + exit-code / verification feedback
  curriculum.py  stages per age + exams
  brain.py       PyTorch + LoRA, consolidation, instinct, marriage, SmolLM2-135M loader
  lineage.py     family tree JSON
  life.py        the life loop
  nebula.py      DNA nebula face
  gui.py         Tkinter window
```


Ein Herzschlag im Wachzustand: eine Aufgabe der aktuellen Stufe wählen, ihr Ergebnis **vorhersagen**, sie in der Sandbox **ausführen**, die **Überraschung** messen, die Erinnerung **schreiben**, ein wenig **lernen**. Ein Herzschlag im Schlaf: wichtige Erinnerungen in den LoRA-Adapter **festigen**, den Rest **löschen**.

## Schnellstart

### Docker

Empfohlen: Befehle bleiben im Container. GPU: `--build-arg TORCH_INDEX=https://download.pytorch.org/whl/cu121`. Mit Sprachmodell: `--build-arg WITH_LLM=1`.


```bash
docker compose up --build
docker compose run --rm ember face -o /data/face.png
xhost +local: && docker compose --profile gui up --build ember-gui
```


### Lokal (Python 3.10+)


```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt pytest
python -m ember gui
python -m ember face -o face.png
python -m ember run --beats 20 --fast
pytest -q
```


Außerhalb von Docker bleibt die Sandbox im **Dry-Run**-Modus, solange `EMBER_ALLOW_EXEC=1` nicht gesetzt ist. Tu das nur in einer Wegwerf-VM oder einem Container.

### Konfiguration

| Variable | Standard | Bedeutung |
|---|---|---|
| `EMBER_MODE` | `dev` | `dev` behält den DNA-Seed, `life` verwirft ihn |
| `EMBER_SECONDS_PER_YEAR` | `60` | echte Sekunden pro Lebensjahr |
| `EMBER_BASE_MODEL` | `HuggingFaceTB/SmolLM2-135M` | beliebiges Hugging-Face-Sprachmodell |
| `EMBER_HOME` | `./ember_home` | DNA, Gedächtnis, Stammbaum, Logs |
| `EMBER_ALLOW_EXEC` | `0 / 1 (Docker)` | Sandbox-Befehle wirklich ausführen |

## Roadmap

- [x] Lebensschleife, Herzschlag, Müdigkeit, Schlafen/Wachen
- [x] Gedächtnis mit Wichtigkeitsbewertung und Löschen
- [x] Sandbox mit Exit-Code- und Prüf-Feedback
- [x] DNA aus CPU-Jitter, dev/life-Modi, Stammbaumdatei
- [x] LoRA-Konsolidierung, Instinkt und Ehe
- [x] DNA-Nebelgesicht, GUI
- [ ] SmolLM2-135M in die Schleife: schlägt Befehle vor, PEFT-LoRA lernt im Schlaf
- [ ] RAG-Bibliothek und "Lesen" offener Quellen bei Unwissen
- [ ] P2P-Ehe zwischen Rechnern
- [ ] Neugier: selbst erzeugte Fragen
- [ ] Säuglingssinne für echte Eingaben
- [ ] Mehr Lehrplanstufen und schwerere Prüfungen

## Mitmachen

Ideen, Issues und Pull Requests sind willkommen. Halte es klein, lokal und abgeschottet: Ember soll immer auf einem Laptop laufen und den Host nie berühren.

## Lizenz

[MIT](../../LICENSE)
