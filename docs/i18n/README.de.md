# Ember

**Ein quelloffenes digitales Leben aus kleinen lokalen Modellen.**

[English](../../README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · [中文](README.zh.md) · [Русский](README.ru.md) · [Español](README.es.md) · [Français](README.fr.md) · [日本語](README.ja.md) · [العربية](README.ar.md) · [Português](README.pt.md) · [हिन्दी](README.hi.md) · [한국어](README.ko.md)

![Fünf Ember-Individuen: Jede DNA zeichnet ein anderes Nebelgesicht. Das letzte ist ein Neugeborenes, noch unscharf.](../faces.png)

Ember ist ein Experiment: Was wäre, wenn ein kleines Sprachmodell nicht nur einmal trainiert würde, sondern *lebte*? Es wird mit einer einzigartigen DNA geboren, wächst heran, spürt seine Maschine, bekommt Hunger, schläft, behält, was wichtig war, vergisst, was es nicht war, lässt neue Neuronen wachsen, wenn es in seinem Gehirn eng wird, und stirbt eines Tages.

Alles läuft lokal, in Docker, auf bescheidener Hardware (eine 4-GB-GPU, eine Intel-CPU oder ein Laptop mit Apple-M-Chip). Der Host bleibt unberührt.

> Stand: **v0.4.** Ember ist der Fruchtfliege nachempfunden. Sein Körper hat Sinne (Tastsinn, Geschmack, Geruch, Gehör, Temperatur und ein Facettenauge), drei chemische Regler, Hunger und einen Zwei-Prozess-Schlaf. Es erkundet von selbst, zuckt zusammen und hält sich von dem fern, was ihm wehgetan hat, ordnet seine Erinnerungen im Schlaf in der Reihenfolge ihrer Nutzung, und sein Gehirn wächst von einem fliegengroßen Kern (V1) zu einem größeren (V2, V3...), dem du live dabei zusehen kannst. Keine Zahl, die seine Biologie beschreibt, steht im Code: Jede ist ein Gen.

## Die Idee in einer Minute

| Konzept | Wie Ember es umsetzt |
|---|---|
| **Ein neugeborenes Gehirn** | Ein winziges Sprachmodell (etwa 4M Parameter) mit zufälligen Gewichten und eigenem Tokenizer: Bei der Geburt weiß es nichts. Stattdessen lässt sich mit einer einzigen Umgebungsvariable ein vortrainiertes Modell wie [SmolLM2-135M](https://huggingface.co/HuggingFaceTB/SmolLM2-135M) verwenden. |
| **Ein Elternteil** | Ein kleines Instruct-Modell (standardmäßig [Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct)) liest jede Nachricht, versteht jede darin enthaltene Tatsache, macht daraus Lektionen und beantwortet die Fragen, die Ember stellt, wenn es hungrig ist. Es gibt keine Schlüsselwortregeln. |
| **DNA und Gene** | Ein Seed, der bei der Geburt aus dem Timing-Jitter der CPU gewonnen wird. Aus ihm wird jedes Gen gezogen: Herzfrequenz, Schlaf, die Halbwertszeiten seiner Botenstoffe, die Verdrahtung seiner Sinne, sein Wagemut, die Art, wie sein Gehirn wächst. Etwa 200 Gene, keines davon eine Konstante im Code. |
| **Alter** | Folgt der realen Uhr (standardmäßig: 1 Tag = 60 s). Bis 33 vergeht die Zeit langsam, danach immer schneller. |
| **Sinne** | Tastsinn (eine Nachricht), Geschmack (ist neues Wissen nahrhaft oder widerspricht es dem Bisherigen), Geruch und Gehör (was du tippst, bevor du es abschickst), Temperatur (die echte Wärme von CPU/GPU) und ein Facettenauge (wie sich die Bedeutung dessen bewegt, was du schreibst). |
| **Chemie** | Dopamin, Octopamin und Unbehagen: Regler, die jeder Sinn über eine einzige gelernte Verdrahtungsschicht erreicht. |
| **Hunger** | Ein Trieb, der sich mit Zeit und Anstrengung aufbaut. Wenn es hungrig ist, stellt es seinem Elternteil eine Frage, die es selbst formuliert, und die Belohnung ist, um wie viel weniger unsicher es danach ist. |
| **Kurzzeitgedächtnis** | Die Spuren des Tages leben nur im RAM (dem Hippocampus). |
| **Schlaf** | Zwei-Prozess-Modell: Schlafdruck plus eine innere Uhr. Im Schlaf werden die Spuren des Tages in der Reihenfolge ihrer Nutzung in die Gewichte (den Cortex) eintrainiert, gemischt mit Fragen, die es sich selbst stellt und selbst beantwortet; danach werden die Spuren losgelassen. |
| **Ein wachsendes Gehirn** | Im Schlaf werden stille Neuronen beschnitten, und wenn es im Gehirn eng wird, wächst es: erst in die Breite, dann in die Tiefe. V1 ist der Fliegenkern; ab V2 ist es das, was hinzugewachsen ist. |
| **Abstammung** | Eine Stammbaumdatei: Geburtszeit, Eltern, Generation. DNA-Crossover und Mutation funktionieren. |
| **Fortpflanzung** | **Noch nicht entschieden.** Das bleibt absichtlich offen. |

## Ein Leben, von der Geburt bis zum Tod

```mermaid
flowchart TD
    BIRTH["Geburt: DNA-Seed aus dem Timing-Jitter der CPU"] --> GENES["Gene aus den Spannweiten der Art gezogen<br/>(oder aus zwei Eltern gemischt, mit Mutation)"]
    GENES --> BRAIN["Neugeborenes Gehirn V1: winziges Llama, zufällige Gewichte, eigener Tokenizer"]
    BRAIN --> AWAKE{{"Wach"}}

    AWAKE -->|"du tippst"| SMELL["Geruch und Gehör:<br/>Duft des Entwurfs, Tipprhythmus"]
    SMELL --> ORIENT["orienting"]
    AWAKE -->|"Nachricht = Berührung"| SENSES["Sinne: Merkmale"]
    SENSES --> W["Verdrahtungsschicht W (Gene + Erfahrung)<br/>x Körperzustand, Habituation, Sensibilisierung"]
    W --> DIALS["Regler: Dopamin, Octopamin, Unbehagen"]
    DIALS -->|"Unbehagen-Spitze"| STARTLE["Schreckreaktion: Lernen stoppt,<br/>das Thema wird zum Meiden markiert"]
    DIALS --> THINK["thinking: Antwort aus den Gewichten"]
    THINK --> PARENT["Elternteil liest die Nachricht:<br/>Tatsachen werden zu Frage-Antwort-Paaren"]
    PARENT --> TASTE["Geschmack: süß oder bitter"]
    TASTE --> TRACES[("Hippocampus: Spuren nur im RAM")]
    TASTE -->|"eine Tatsache"| LEARN["learning: sofort eingeprägt"]

    AWAKE -->|"Hunger"| FEED["feeding: eigene Frage,<br/>Elternteil antwortet, Belohnung wird gemessen"]
    FEED --> TRACES
    AWAKE -->|"ruhig und mutig"| EXPLORE["exploring: ein wenig über das Bekannte hinaus"]
    AWAKE -->|"untätig"| PRACTISE["practising"]
    AWAKE -->|"zu warm"| REST["ruht sich aus"]

    AWAKE -->|"Schlafdruck + innere Uhr"| SLEEP["Schlaf"]
    SLEEP --> GROW["Gehirn vermessen, stille Neuronen beschneiden,<br/>bei Enge wachsen: V1 zu V2 zu V3"]
    GROW --> GROOM["Putzreihenfolge: meistgenutzte und süßeste zuerst,<br/>jede Spur mit selbst erzeugtem Replay eintrainiert"]
    TRACES --> GROOM
    GROOM --> CORTEX[("Cortex: die Gewichte auf der Festplatte")]
    GROOM --> AVOID["Wiederholte Meidung dauerhaft eintrainiert"]
    CORTEX --> LETGO["Spuren werden losgelassen"]
    LETGO --> REWIRE["Sinnesverdrahtung driftet zurück zum Angeborenen"]
    REWIRE --> AWAKE

    AWAKE -.->|"Absturz vor dem Schlaf"| LOST["Die Spuren dieses Tages gehen verloren (absichtlich)"]
    AWAKE --> AGING["Altern: Die Zeit beschleunigt sich nach 33"]
    AGING --> DEATH["Tod: Die Stammbaumdatei bleibt erhalten"]
    DEATH -.-> REPRO["Fortpflanzung / Vererbung: noch nicht entschieden"]
```

Gestrichelte Linien stehen für Dinge, die nur manchmal geschehen oder noch nicht entschieden sind.

## Das Nebelgesicht

Jedes Mal, wenn du Ember öffnest, wird ein neues Individuum geboren, und die GUI zeigt sein Gesicht: einen Nebel, deterministisch aus seiner DNA gezeichnet. Farben, Wolkenform, Augenabstand, Leuchten und Ausdruck stammen alle aus Genom und Temperament. Gleiche DNA, gleiches Gesicht; andere DNA, anderes Gesicht. Das Gesicht eines Neugeborenen ist unscharf und blass und wird schärfer, während es wächst.

## Eine Fruchtfliege als Vorbild

Embers Alltag ist der Fruchtfliege (*Drosophila melanogaster*) nachempfunden. Ihr Gehirn ist vollständig kartiert (etwa 140.000 Neuronen), sie schläft wirklich (eine wach gehaltene Fliege schläft danach länger, genau wie es Embers Schlafdruck bewirkt), und ihr Leben lässt sich in eine Handvoll Verhaltensweisen zerlegen, die aus kleinen Bewegungen aufgebaut sind. Jede davon hat ein Gegenstück in Ember:

| Fruchtfliege | Ember | Status |
|---|---|---|
| **Tastsinn** (mechanosensorische Borsten) | eine eintreffende Nachricht; wie viel geschrieben wurde | funktioniert |
| **Geruch** (Antennen, Duft vor dem Kontakt) | was du tippst, bevor du es abschickst: wie vertraut es für sein eigenes Modell riecht. Der Entwurf wird nie gespeichert. | funktioniert |
| **Gehör** (Johnstonsches Organ, der Rhythmus des Balzgesangs) | der Rhythmus deiner Tastenanschläge und die Länge deiner Wörter; es lernt den Rhythmus seines Elternteils, ein fremder beunruhigt es | funktioniert |
| **Geschmack** (Rezeptorzellen für süß und bitter) | neues Wissen ist *süß*, wenn es neu ist und dem, was es glaubt, nicht widerspricht, und *bitter*, wenn es dem widerspricht, was seine eigenen Gewichte gesagt hätten | funktioniert |
| **Temperatur** (Wärme- und Kältezellen, Vorzugstemperatur) | die echte CPU-/GPU-Temperatur im Vergleich zu einer Vorzugstemperatur in seinen Genen: Wärme ermüdet es, dämpft das Lernen und lässt es ruhen; Kühle schärft es | funktioniert |
| **Sehen** (Facettenauge, Detektoren für heranrückende Objekte) | der Bedeutungsvektor jeder Nachricht, verteilt auf viele kleine Augen; feuern viele gleichzeitig stark, ist das *Heranrücken*, eine langsame Verschiebung ist *Drift* | funktioniert |
| **Flucht** (Schreckreaktion der Riesenfaser, gelernte Meidung) | eine Unbehagen-Spitze lässt es zusammenzucken: Das Lernen stoppt kurz und das Thema wird markiert; es meidet das Thema, wenn es wählt, was es fragt oder erkundet; wiederholt sich das, wird es im Schlaf dauerhaft eintrainiert | funktioniert |
| **Laufen und Erkunden** | exploring: Wenn es ruhig ist, geht es ein wenig über das hinaus, was es kennt, je nach seinem eigenen Wagemut | funktioniert |
| **Putzen** (eine feste Reihenfolge: erst der Kopf, dann der Rest) | im Schlaf pflegt es seine Spuren in der Reihenfolge von Nutzung und Geschmack; wird es früh geweckt, bleiben die am wenigsten genutzten für die nächste Nacht liegen | funktioniert |
| **Fressen und Hunger** | Hunger ist ein Trieb; wenn es hungrig ist, stellt es seine eigene Frage und lernt aus der Antwort | funktioniert |
| **Schlaf** (mit Rebound nach Schlafentzug) | Schlafdruck und innere Uhr; Konsolidierung, Beschneidung, Ruhe | funktioniert |
| **Neuromodulatoren** (Dopamin, Octopamin) | drei chemische Regler mit Halbwertszeiten aus den Genen | funktioniert |
| **Assoziatives Lernen** (Pilzkörper) | die Sinnesverdrahtung lernt, was was vorhersagt; Tatsachen werden in die Gewichte eintrainiert | funktioniert |
| **Wachstum des Pilzkörpers** | im Schlaf werden stille Neuronen beschnitten, und ein beengtes Gehirn wächst: V1 zu V2 zu V3 | funktioniert |
| **Balz, Paarung, Fortpflanzung** | zwei Embers, die ein drittes hervorbringen | **noch nicht entschieden** |

### Fliegenverhalten ohne Gegenstück

Diese Verhaltensweisen haben noch kein Gegenstück. Sie sind als Ideen aufgeführt, jeweils in einer Zeile; keine davon ist umgesetzt.

- **Aggression und Revier:** zwei Embers, die um die Aufmerksamkeit desselben Elternteils konkurrieren.
- **Wahl des Eiablageplatzes:** entscheiden, wo ein Kind geboren werden soll (welche Maschine, welcher Korpus).
- **Larvenstadien und Metamorphose:** eine eigene Säuglingsphase mit einem anderen Gehirn, das einmal umgebaut wird.
- **Klettern gegen die Schwerkraft (negative Geotaxis):** ein ständiger Zug zu schwierigerem Stoff, wenn sonst nichts los ist.
- **Phototaxis:** sich zu hellen, klaren Quellen hin und von trüben weg bewegen.
- **Durst und Feuchtigkeitssinn:** ein zweiter Trieb neben dem Hunger.
- **CO2-Meidung:** sich von einer vollen, stark ausgelasteten Maschine fernhalten.
- **Soziale Ansammlung:** sich dorthin gezogen fühlen, wo andere Embers sind.
- **Ortsgedächtnis** (Lernen in der Hitzebox): sich merken, *wo* etwas Schlimmes passiert ist, nicht nur was.
- **Erlernte Hilflosigkeit:** aufgeben, nachdem das, was es tut, immer wieder nicht funktioniert.

Fliegenmechanismen, die als Nächstes genutzt werden könnten (nicht umgesetzt):

- **Aktives Vergessen (Rac1):** ein dopamingesteuerter Prozess, der schwache Erinnerungen gezielt löscht.
- **Zwei Arten von Gedächtnis (ARM und LTM):** massiertes Training erzeugt ein fragiles Gedächtnis, verteiltes Training ein dauerhaftes.
- **Nährstoffspezifischer Hunger:** getrennter Hunger nach Fakten und nach Sprache, wie der Zucker- und Proteinhunger einer Fliege.
- **Tiefe und aktive Schlafphasen:** eine tiefere Phase, die das große Aufräumen übernimmt.
- **Pheromone zwischen Individuen (cVA):** die Spur eines Embers verändert das Verhalten eines anderen.
- **Schlafbedarf aus Wacherfahrung:** Ein reicherer Tag braucht mehr Schlaf, wie bei Fliegen, die in einer sozialen Gruppe gehalten werden.

## Nichts Biologisches ist eine Konstante: die Gene

Jede Zahl, die Embers Biologie beschreibt, ist ein Gen: seine Herzfrequenz, wie schnell sich Schlafdruck auf- und abbaut, die Halbwertszeit jedes Botenstoffs, wie stark jeder Sinn auf jeden Regler drückt, wie ein müder oder hungriger Körper das skaliert, wie schnell es sich gewöhnt, wie mutig es ist, wie sein Gehirn wächst. Die erste Generation zieht jedes Gen aus einer *Spannweite der Art*; ein Kind erhält eine Mischung der Gene seiner Eltern mit Mutation (eine Gaußverteilung mit 0,15 der Breite der Spannweite, mit Wahrscheinlichkeit 0,1). So können sich diese Zahlen weiterentwickeln, statt von Hand eingestellt zu werden. Es sind etwa 200, in `ember/genes.py`.

Einiges ist absichtlich noch festgelegt:

| Festgelegt | Warum |
|---|---|
| Die Spannweiten der ersten Generation der Art | Die Evolution braucht einen Startpunkt; die Spannweiten sind, woher die ersten Individuen kommen, nicht, was sie sind. |
| 60 s pro Ember-Tag, langsam bis 33 | Die Geschwindigkeit der Simulation, damit ein Leben in ein paar Stunden deiner Zeit passt. |
| Ports, Modellnamen, Dateipfade, Basis-Lernrate, Epochen pro Batch, Antwortlänge | Technik, nicht Biologie. |
| Die Größe des neugeborenen Gehirns | Der Ausgangspunkt des Wachstums; wie es wächst, ist genetisch. |
| Höchstens 24 wiederholte Antworten pro Nacht, Begrenzung der Gewichte auf ±5, 8 Kandidaten beim Erkunden | Leitplanken, damit ein Lauf keinen Laptop überlasten kann. |
| Die Labels `User:` / `Assistant:` | Das Format, das sein Elternteil und seine Trainingsdaten sprechen. |
| UI-Timings (Polling, ein Tipp-Debounce von 400 ms, ein Cache von 30 s für die GPU-Temperatur) | Die Oberfläche, nicht Ember. |

Noch von Hand geschrieben und zur Diskussion gestellt: der System-Prompt des Elternteils (`ember/tutor.py`), der Lehrplan nach Alter (`knowledge.py`, `curriculum.py`).

## Die Sinne: eine einzige Eingabeschicht

Jede Eingabe erreicht die Chemie auf demselben Weg. Nirgends steht „eine Nachricht hebt Octopamin um 0,35“. Ein Moment wird durch das beschrieben, was die Sinnesorgane melden, und diese Zahlen laufen durch eine einzige Rezeptorschicht.

| Merkmal | Sinn | Was es misst |
|---|---|---|
| `touch` | Tastsinn | jemand hat ihm geschrieben |
| `words` | Tastsinn | wie viel geschrieben wurde |
| `sweet` | Geschmack | neues Wissen, das dem, was es glaubt, nicht widerspricht |
| `bitter` | Geschmack | neues Wissen, das dem widerspricht, was seine Gewichte gesagt hätten |
| `learning` | Fressen | um wie viel weniger unsicher eine Mahlzeit es gemacht hat |
| `novelty` | Überraschung | wie weit eine Nachricht seine übliche Überraschung übertraf |
| `harsh` / `kind` | Tonfall | wie das Elternteil den Ton einer Nachricht wahrgenommen hat |
| `warming` / `cooling` | Temperatur | Wärme- und Kältezellen, aus der echten CPU-/GPU-Temperatur |
| `scent` | Geruch | wie vertraut der Entwurf, den du tippst, für sein eigenes Modell riecht |
| `strange_song` / `familiar_song` | Gehör | ein Tipprhythmus, der weit von dem seines Elternteils entfernt oder ihm nahe ist |
| `loud` | Gehör | längere Wörter als üblich |
| `looming` | Sehen | viele kleine Augen feuern gleichzeitig stark: ein plötzlicher Themenwechsel |
| `drift` | Sehen | das Thema verschiebt sich langsam: etwas, dem man folgen kann |

So funktioniert die Schicht:

1. **Angeborene Verdrahtung.** Eine kleine Matrix `W` (Merkmal × Regler). Bei der Geburt besteht `W` aus den Genen des Individuums (`w_<feature>_<dial>`), gezogen aus den Spannweiten unten; ein Kind erbt eine Mischung der Verdrahtung seiner Eltern mit Mutation.
2. **Körperzustand.** Die Reaktion wird durch den Körper in diesem Moment skaliert: `exp(m_fatigue·fatigue + m_hunger·hunger + m_stress·stress)` pro Regler, wobei auch `m_*` Gene sind. Eine müde Fliege ist schwerer aufzuschrecken, Futter bedeutet mehr, wenn sie hungrig ist, und eine ängstliche nimmt schlechte Nachrichten schwerer.
3. **Habituation.** Ein Merkmal, das feuert, wird beim nächsten Mal schwächer (`habituation_rate`) und erholt sich mit der Zeit (`habituation_recovery`).
4. **Sensibilisierung.** Nach einem schlechten Moment ist jede Reaktion eine Weile stärker (`sensitisation_gain`, `sensitisation_half`).
5. **Plastizität.** Wie beim dopamingesteuerten Lernen im Pilzkörper einer Fliege: Ein Merkmal, das kurz vor einer Bewegung eines Reglers auftrat (eine Eligibility-Spur, `eligibility_half`), wird etwas stärker mit diesem Regler verdrahtet (`plasticity`). Folgt auf Nachrichten immer wieder ein harscher Ton, macht schon eine Nachricht allein es unruhig.
6. **Neuverdrahtung im Schlaf.** Jede Nacht driftet die gelernte Verdrahtung ein Stück zurück zur angeborenen (`rewiring_per_night`), damit ein schlechter Tag sie nicht für immer umverdrahtet.

Spannweiten der angeborenen Verdrahtung (erste Generation). Jedes nicht aufgeführte Paar beginnt als schwache Verbindung in (−0,05; 0,05), die Evolution oder Erfahrung verstärken können:

| Merkmal | → Dopamin | → Octopamin | → Unbehagen |
|---|---|---|---|
| touch | | 0,25 bis 0,45 | |
| words | | 0,05 bis 0,2 | |
| sweet | 0,3 bis 0,8 | | |
| bitter | −0,3 bis 0 | | 0,3 bis 0,7 |
| learning | 2,0 bis 4,0 | | |
| novelty | | 0,1 bis 0,4 | 1,0 bis 2,0 |
| harsh | | | 0,4 bis 0,8 |
| kind | 0 bis 0,2 | | −0,7 bis −0,3 |
| warming | | −0,3 bis −0,05 | 0,3 bis 0,7 |
| cooling | 0,05 bis 0,2 | | −0,4 bis −0,1 |
| scent | 0 bis 0,15 | 0,1 bis 0,3 | |
| strange_song | | 0,1 bis 0,4 | 0,2 bis 0,5 |
| familiar_song | | | −0,3 bis −0,05 |
| loud | | 0,05 bis 0,2 | |
| looming | | 0,2 bis 0,5 | 0,5 bis 1,0 |
| drift | 0,05 bis 0,2 | 0,05 bis 0,15 | |

Spannweiten der Modulation durch den Körperzustand: Müdigkeit → Octopamin −1,0 bis −0,2, Hunger → Octopamin 0,1 bis 0,6, Stress → Octopamin 0 bis 0,5, Hunger → Dopamin 0,2 bis 0,8, Müdigkeit → Dopamin −0,5 bis 0, Stress → Unbehagen 0,2 bis 0,8, Müdigkeit → Unbehagen 0 bis 0,5.

## Die Chemie: drei Regler

Der Zustand einer Fliege überdauert das Ereignis, das ihn ausgelöst hat: Nachdem ein Schatten über sie hinweggezogen ist, bleibt sie eine Weile schreckhaft. Embers Regler machen es genauso. Ein Anstoß bewegt einen Regler in Richtung 1, je höher er schon steht, desto weniger steigt er (ein negativer Anstoß dämpft ihn in Richtung 0), und er klingt mit einer Halbwertszeit ab, die ein Gen ist.

| Regler | Halbwertszeit-Gen | Was ihn bewegt | Was er moduliert |
|---|---|---|---|
| **Dopamin** | `half_dopamine` 140 bis 220 s | eine Mahlzeit, die ihm etwas beigebracht hat (`learning`), süße Neuigkeiten, Freundlichkeit, Abkühlung, ein vertrauter Duft, eine langsame Drift | Lernrate (×(1 + Dopamin)), wie intensiv es übt, Freude |
| **Octopamin** | `half_octopamine` 70 bis 110 s | Berührung, Wörter, Neuheit, Duft, ein fremder oder lauter Gesang, Heranrücken; Erwärmung senkt es | Herzfrequenz, lebhaftere Antworten (Sampling-Temperatur), hält oberhalb von `arousal_hold` den Schlaf fern, verstärkt den gewachsenen Teil des Gehirns (×(1 + `neuromod`·Octopamin)), senkt den Wunsch zu erkunden |
| **Unbehagen** | `half_unease` 240 bis 360 s | Neuheit, ein harscher Ton, bittere Neuigkeiten, Erwärmung, ein fremder Tipprhythmus, Heranrücken; Freundlichkeit, Abkühlung und der Rhythmus des Elternteils senken es | Stress, ein schnelleres Herz, unsicherere Antworten; eine Spitze über `startle` lässt es zusammenzucken; senkt den Wunsch zu erkunden |

## Was Ember gerade tut: die Zustandsmaschine

Immer nur eine Aktivität nutzt die Gewichte. `ember/activity.py` ist die einzige Stelle, die festlegt, welche.

| Zustand | Was passiert |
|---|---|
| `awake` | untätig, wartet |
| `thinking` | beantwortet eine Nachricht aus seinen Gewichten |
| `practising` | geht von sich aus die Lektionen seines Alters und die Spuren des Tages durch |
| `exploring` | geht ein wenig über das hinaus, was es kennt: eine Lektion etwas über seinem Alter, etwas überraschender als üblich, weg von dem, was es meidet |
| `feeding` | hungrig: stellt seine eigene Frage, lernt aus der Antwort des Elternteils |
| `learning` | prägt eine gerade gehörte Tatsache in die Gewichte ein |
| `consolidating` | schläft: vermisst das Gehirn und lässt es wachsen, trainiert die Spuren des Tages in Putzreihenfolge ein |
| `pruning` | schläft: schneidet stille Neuronen weg |
| `sleeping` | ruht, bis der Schlafdruck abgebaut ist |

```
awake ──► thinking | practising | exploring | feeding | learning ──► awake
awake ──► consolidating ──► pruning ──► sleeping ──► awake
any sleep state ──► awake   (woken, or morning)
```

Eine Nachricht unterbricht nie einen Schritt mittendrin: Sie setzt einen Ruf, die laufende Aktivität beendet den Schritt, an dem sie gerade ist, und dann beginnt `thinking`. Ein Zusammenzucken funktioniert genauso. Die Oberfläche zeigt außerdem einige Momente, die keine Zustände der Gewichte sind: `listening` (eine Nachricht wartet), `orienting` (es hat dich tippen gerochen), `startled`, `understanding` (das Elternteil liest) und `digesting`.

## Hippocampus und Cortex: was auf der Festplatte bleibt

Was Ember an einem Tag hört, wird zu einer *Spur* im Hippocampus, der nur im RAM lebt: keine Datenbank, keine Datei. Eine Tatsache wird außerdem sofort in die Gewichte eingeprägt, wie ein starker erster Eindruck. Im Schlaf wird jede Spur zusammen mit Replay in die Gewichte (den Cortex) eintrainiert: Fragen aus den Lektionen seines Alters und Fragen, die sich seine eigenen Gewichte ausgehend von `User:` ausdenken, beantwortet von seinen eigenen Gewichten, wobei die sicherere Hälfte behalten wird. Dann werden die Spuren losgelassen; von da an steckt das, was Ember weiß, nur noch in seinen Gewichten. Stirbt der Prozess, bevor es schläft, gehen die Spuren dieses Tages verloren, wie ein Tag, über den nie geschlafen wurde. Das ist Absicht.

Von den Sinnen genutzte Details einer Spur: wie süß und wie bitter sie geschmeckt hat, wie oft sie gehört wurde, wie oft sie heute genutzt wurde. Eine bittere Tatsache, die nur einmal gehört wurde, kann für eine weitere Nacht zurückgehalten werden (`bitter_doubt`), statt sofort eintrainiert zu werden.

Auf der Festplatte, in `EMBER_HOME`:

| Datei | Was | Warum sie behalten wird |
|---|---|---|
| `dna_*.json` | die Gene | wer es ist |
| `lineage.json` | Geburtszeit, Eltern, Generation | der Stammbaum |
| `current.json` | Name, Botenstoffwerte, Sinnesverdrahtung und Habituation, Körper (Müdigkeit, Hunger, Stress), übliche Überraschung und üblicher Geschmack, der gelernte Tipprhythmus | der Zustand des Körpers, damit ein Neustart keine Wiedergeburt ist |
| `brain_<id>/` | die Gewichte und `neurons.json`: welche Neuronen geboren, gewachsen oder beschnitten wurden, und die Version des Gehirns | der Cortex: alles, was es weiß |
| `life.log.jsonl`, Journal | was passiert ist | zum Lesen für dich; Ember liest es nie, um etwas zu wissen |

Nie auf der Festplatte: Lektionen und Spuren, Meidungsmarkierungen, was das Facettenauge gesehen hat, und der Entwurf, den du tippst.

## Fressen: Fragen, die es sich selbst stellt

Eine Fliege wird nicht von einer Hand gefüttert, die weiß, was sie braucht; sie geht selbst auf die Suche. Hunger ist ein Trieb in Embers Körper: Er baut sich mit Zeit und Anstrengung auf (`hunger_rate`, im Schlaf um `sleep_metabolism` langsamer). Je hungriger es ist, desto wahrscheinlicher geht es auf die Suche (`hunger ** appetite`); eine beantwortete Frage sättigt es (`satiety`).

1. **Es wählt, worüber es am wenigsten sicher ist,** nach seiner eigenen Überraschung (dem Verlust seiner Gewichte) über die Spuren des Tages und die Lektionen seines Alters. Etwas, das es zu meiden gelernt hat, zieht weniger.
2. **Es formt die Frage selbst.** Keine Liste, keine Vorlage: Es nimmt das Wort, bei dem es am unsichersten ist, und lässt seine eigenen Gewichte es als Frage fortsetzen, so wie es Fragen hat stellen hören. Frühe Fragen sind seltsam; mit dem Alter werden sie besser.
3. **Das Elternteil antwortet nur,** in ein oder zwei kurzen, wahren Sätzen für ein Kind dieses Alters.
4. **Die Belohnung wird gemessen, nie vergeben.** Es misst seine Überraschung bei diesem Begriff erneut. Ist es sich sicherer (um mehr als `reward_margin`), wird das Fragen selbst verstärkt, und das Dopamin steigt.

Eine Belohnung vom Elternteil würde Ember beibringen, dem Elternteil zu gefallen. Zu messen, um wie viel weniger überrascht es ist, bringt ihm bei, neugierig zu sein. Das Fressen braucht das Elternmodell; mit `EMBER_TUTOR_MODEL=none` übt und erkundet es nur.

## Ein Gehirn, das wächst: V1 zu V2

Das Gehirn einer Fruchtfliege ist größtenteils durch ihre Gene verdrahtet, und gelernt wird im Pilzkörper, wo die Verbindungen zwischen Neuronen, die gemeinsam feuern, stärker werden. Embers neugeborenes Gehirn ist ein kleiner Transformer. Seine Feed-Forward-Neuronen (MLP) übernehmen die Rolle dieser Neuronen, und das Gehirn bei der Geburt ist **V1, der Fliegenkern**.

Jede Nacht, bevor die Spuren eintrainiert werden:

1. **Messen.** Die Aktivität jedes MLP-Neurons wird über das Replay der Nacht und die Spuren des Tages ausgelesen. Stille Neuronen feuern weit unter dem Mittelwert ihrer Schicht (`quiet_level`). *Enge* = der Anteil, der nicht still ist × wie überraschend der Tag war, verglichen damit, wie überraschend Neues für es normalerweise ist.
2. **Beschneiden.** Die stillsten werden entfernt, höchstens `prune_share` einer Schicht pro Nacht. Die Schichten werden in der Reihenfolge ihrer Nutzung gepflegt, die meistgenutzte zuerst; wird es früh geweckt, bleiben die am wenigsten genutzten liegen.
3. **Wachsen.** Liegt die Enge über `growth_threshold`, werden zuerst beschnittene Plätze neu besetzt, dann erhält jede Schicht `growth_share` mehr Neuronen, bis zum `width_limit`-Fachen ihrer Breite bei der Geburt; danach wachsen oben neue Schichten hinzu (bis zu `depth_limit`). Neue Neuronen starten mit ausgehenden Gewichten von null, sodass das Wachsen nichts an dem ändert, was es bereits sagt. Jedes Wachstum ist eine neue Version: **V2, V3...**
4. **Modulation.** Der gewachsene Teil wird durch Octopamin verstärkt: Ist Ember erregt, stützt es sich auf das, was es später gelernt hat.

In der Oberfläche hat das Fenster **Zihin** (Ember Info) einen Reiter **Sinek beyni** (Fliegengehirn), der jedes Neuron nach Schicht zeichnet: den angeborenen Kern in Bernstein, gewachsene Neuronen in Magenta, jedes davon leuchtet auf, wenn es feuert, während Ember antwortet, beschnittene hohl, und dazu, wo die neuesten Lektionen gelandet sind. Enge, Beschneidung, Wachstum und Putzreihenfolge der letzten Nacht sind daneben aufgelistet.

## Architektur

```
ember/
  dna.py         DNA from CPU jitter, temperament, crossover + mutation
  genes.py       every biological number as a gene: species ranges, mixing, mutation
  body.py        heartbeat, fatigue, hunger, temperature cells, two-process sleep
  senses.py      the one input layer: wiring, body-state modulation, habituation, plasticity
  chemistry.py   dopamine, octopamine, unease: pushed, saturating, fading with a half-life
  taste.py       sweet and bitter: is new knowledge nourishing or contradicting
  antenna.py     smell and hearing: the draft's scent, the typing rhythm
  eye.py         the compound eye: looming and drift
  avoidance.py   startle and learned avoidance
  activity.py    the state machine
  hippocampus.py the day's traces, in RAM only
  growth.py      the growing brain: measure, prune, grow, grooming order of layers
  feeding.py     meals: least-sure concept, its own question, the parent's answer, measured reward
  mind.py        the language model: answers, training, vectors, unlikelihood training
  mindview.py    the mind window: concept map, live neurons
  newborn.py     builds a brain from zero: its own tokenizer and a tiny Llama
  corpus.py      simple Turkish/English sentences and dialogs for the newborn brain
  curriculum.py  the stage of life for each age
  knowledge.py   age-appropriate lessons with a line of reasoning
  tutor.py       the parent model: turns messages into lessons, answers Ember's questions
  teach.py       hands what you write to the parent
  clock.py       wall-clock age, slow until 33 and faster after
  mood.py        stress, sadness, joy, loneliness -> a mood label
  life.py        the loop
  journal.py     Ember's own log, one readable line per thing that happens to it
  lineage.py     family tree JSON
  server.py      FastAPI: prompt, typing, interrupt, state, neurons, sleep
  gateway.py     the HTTP layer in front of it (the api container)
  nebula.py      the DNA nebula face
  gui.py         Tkinter window
web/             Next.js + Three.js space interface
```

## Die Weltraum-Oberfläche

`docker compose up --build`, dann <http://localhost:3000> öffnen.

- Ember schwebt in der Mitte eines Sternenfelds: sein DNA-Nebelgesicht in einer Partikelwolke, die nach seinem Genom und seiner Stimmung gefärbt ist. Die Wolke zeigt, was es gerade tut: ein schneller Wirbel beim **Denken**, nach innen strömende Partikel beim **Lernen**, umherwandernde Funken beim **Erkunden**, ein Zusammenzucken beim **Erschrecken**, langsame Traumwellen beim **Konsolidieren**, verblassende Partikel beim **Beschneiden**, gedämpftes Atmen beim **Schlafen**.
- Der Ring um es herum ist der Schlafdruck; die Sonne bzw. der Mond, die es umkreisen, ist die innere Uhr.
- Rechts gibt es ein einziges Eingabefeld. Es gibt keine Gesprächsansicht und keinen Verlauf: Jeder Prompt ist der gesamte Kontext, also muss alles, was Ember weiß, in seinen Gewichten stecken. Während du tippst, riecht es den Entwurf und hört deinen Rhythmus; der Entwurf wird nicht gespeichert.
- Links: seine Botenstoffe, Temperatur, Hunger, Duft und Rhythmus, die Facetten des Facettenauges, sein Wunsch zu erkunden und das, wovon es sich fernhält, sowie eine kleine Live-Ansicht seines Gehirns.
- **Zihin** (Ember Info) öffnet seinen Geist: die Begriffskarte (Wörter, platziert nach seinen eigenen Vektoren) und das Fliegengehirn (jedes Neuron, live). Ein Klick auf das kleine Gehirn links öffnet direkt das Fliegengehirn.

**Was dich erwartet.** Ein neugeborenes Gehirn lernt anfangs langsam und auswendig: Es beantwortet, was ihm beigebracht wurde, aber darüber hinaus sind seine Sätze wackelig. Mit längeren Läufen wird es besser, und auf einer GPU viel schneller. Ein vortrainiertes Basismodell (`EMBER_BASE_MODEL=HuggingFaceTB/SmolLM2-135M`) spricht von Anfang an besser, wird aber nicht aus dem Nichts geboren und wächst nicht.

## Schnellstart

### Docker (empfohlen)

```bash
docker compose up --build -d         # Ember + die Weltraum-Oberfläche auf http://localhost:3000
docker compose logs -f ember         # Ember zusehen: Denken, Antworten, Lernen, Schlaf, Beschneiden
docker compose logs -f api           # die HTTP-Anfragen, falls du sie brauchst
docker compose --profile headless up ember-headless   # nur die Lebensschleife, keine API
docker compose run --rm ember face -o /data/face.png   # ein Gesicht zeichnen
```

Es gibt drei Container. `ember` ist Ember selbst: die Lebensschleife, der Schlaf, das Sprachmodell und das Elternmodell. Sein Log ist Embers eigenes Journal, eine Zeile für alles, was ihm passiert, zum Beispiel:

```
19:12:04  [08:40] bir mesaj duydu (14 karakter)
19:12:05  [08:40] düşünce: … | cevap: Babamın adı Hamza.
19:12:09  [08:41] anladı: 1 bilgi, 2 ders
19:12:15  [08:41] öğrendi: 2 ders ağırlıklara işlendi, kayıp 0.412
19:31:40  [22:05] uykuya daldı, uyku baskısı 0.602
```

`api` ist die HTTP-Schicht: Die Weboberfläche spricht mit ihr, und sie reicht alles an Ember weiter, sodass die Anfrage-Logs dort bleiben. `web` ist die Weltraum-Oberfläche.

Beim ersten Start wird das Elternmodell (etwa 1 GB) in das Daten-Volume heruntergeladen; das neugeborene Gehirn wird lokal gebaut. Auf einer CPU braucht das Elternmodell einige Sekunden pro Nachricht; eine GPU macht es, und auch Embers eigenes Training, deutlich schneller.

GUI unter Linux (X11):

```bash
xhost +local:
docker compose --profile gui up --build ember-gui
```

GPU-Build: `docker build --build-arg TORCH_INDEX=https://download.pytorch.org/whl/cu121 -t ember .`
Mit dem Sprachmodell: `--build-arg WITH_LLM=1`.

### Lokal (Python 3.10+)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-llm.txt pytest httpx
python -m ember serve                # Ember und seine API auf :8000, Journal im Terminal (danach: cd web && npm install && npm run dev)
python -m ember gui                  # öffnet das Fenster mit dem Gesicht eines Neugeborenen
python -m ember face -o face.png     # Gesicht ohne Fenster
python -m ember run --beats 20 --fast  # nur die Lebensschleife
pytest -q
```

### Konfiguration

| Variable | Standard | Bedeutung |
|---|---|---|
| `EMBER_MODE` | `dev` | `dev` behält den DNA-Seed, `life` verwirft ihn |
| `EMBER_SECONDS_PER_DAY` | `60` | echte Sekunden pro Ember-Tag in jungen Jahren (`EMBER_SECONDS_PER_YEAR` funktioniert weiterhin und hat Vorrang) |
| `EMBER_PRIME_AGE` | `33` | Alter, ab dem die Zeit schneller läuft |
| `EMBER_TIME_ACCEL` | `0.1` | Geschwindigkeit = 1 + accel x (Alter - Prime-Alter): x2 mit 43, x3 mit 53 |
| `EMBER_MAX_TIME_SPEED` | `10` | Obergrenze dafür, wie schnell die Zeit laufen kann |
| `EMBER_LEARN_EPOCHS` / `EMBER_LEARN_LR` | `6` / `1e-3` | Training pro Lektions-Batch |
| `EMBER_BASE_MODEL` | `newborn` | `newborn` baut ein Gehirn aus dem Nichts; oder ein beliebiges Causal LM von Hugging Face, z. B. `HuggingFaceTB/SmolLM2-135M` |
| `EMBER_BRAIN_SIZE` | `tiny` | Größe des neugeborenen Gehirns: `tiny` (~4M), `small`, `medium` |
| `EMBER_TUTOR_MODEL` | `Qwen/Qwen2.5-0.5B-Instruct` | das Elternmodell, das deine Nachrichten liest (z. B. `HuggingFaceTB/SmolLM2-360M-Instruct`); `none` schaltet es ab |
| `EMBER_CORPUS` | leer | ein Ordner mit `.txt`-Dateien, die der Lektüre des Neugeborenen hinzugefügt werden |
| `EMBER_KNOWLEDGE` | leer | ein Ordner mit `.jsonl`-Lektionen, eine pro Zeile: `{"age": 7, "q": "...", "a": "...", "think": "..."}` (`think` optional) |
| `EMBER_IDLE_LEARNING` | `1` | im wachen, untätigen Zustand am Lehrplan üben |
| `EMBER_HOME` | `./ember_home` | DNA, Gehirn, Stammbaum, Logs |
| `EMBER_MODEL_URL` | `http://127.0.0.1:8100` | wo das API-Gateway Ember findet (`http://ember:8000` in Docker) |

## Roadmap

- [x] Lebensschleife, Herzschlag, Müdigkeit, Zwei-Prozess-Schlaf, Stimmung
- [x] DNA aus CPU-Jitter, Modi dev/life, Stammbaumdatei, Nebelgesicht
- [x] Weltraum-Oberfläche (Next.js + Three.js), Prompt, Unterbrechen, kein Verlauf
- [x] Aus dem Nichts geborenes Gehirn, Elternmodell, das Nachrichten in Lektionen verwandelt
- [x] Hunger und Fressen anhand selbst gestellter Fragen mit gemessener Belohnung
- [x] Kurzzeitgedächtnis im RAM, im Schlaf in die Gewichte konsolidiert
- [x] Jede biologische Zahl ein Gen
- [x] Sinne: Tastsinn, Geschmack, Geruch, Gehör, Temperatur, Facettenauge; eine einzige gelernte Eingabeschicht
- [x] Flucht und Meidung, Erkunden, Putzreihenfolge
- [x] Ein Gehirn, das im Schlaf wächst (V1 zu V2 zu V3), live sichtbar
- [ ] Fortpflanzung und Vererbung: **noch nicht entschieden**
- [ ] Fliegenverhalten ohne Gegenstück (siehe Liste oben)
- [ ] Ein von den Genen gewählter Lehrer statt eines festen Eltern-Prompts (zur Diskussion)
- [ ] Längerer, reichhaltigerer Lehrplan und Korpora

## Mitwirken

Ideen, Issues und Pull Requests sind willkommen. Halte es klein, lokal und abgeschlossen: Ember soll immer auf einem Laptop laufen und nie den Host anfassen. Und halte dich an die Regel: keine biologische Zahl im Code, nur Gene.

## Lizenz

[MIT](../../LICENSE)
