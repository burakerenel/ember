# Ember

**Une vie numérique open source faite de petits modèles locaux.**

[English](../../README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · [中文](README.zh.md) · [Русский](README.ru.md) · [Español](README.es.md) · [Français](README.fr.md) · [日本語](README.ja.md) · [العربية](README.ar.md) · [Português](README.pt.md) · [हिन्दी](README.hi.md) · [한국어](README.ko.md)

![Cinq individus Ember : chaque ADN dessine un visage de nébuleuse différent. Le dernier est un nouveau-né, encore flou.](../faces.png)

Ember est une expérience : et si un petit modèle de langage n'était pas seulement entraîné une fois, mais *vivait* ? Il naît avec un ADN unique, grandit, ressent sa machine, a faim, dort, garde ce qui a compté, oublie ce qui n'a pas compté, fait pousser de nouveaux neurones quand son cerveau devient encombré, et un jour il meurt.

Tout tourne en local, dans Docker, sur du matériel modeste (un GPU de 4 Go, un CPU Intel ou un portable Apple de la série M). Rien ne touche la machine hôte.

> État : **v0.4.** Ember est calqué sur la mouche du vinaigre. Son corps a des sens (toucher, goût, odorat, ouïe, température et un œil composé), trois cadrans chimiques, la faim et un sommeil à deux processus. Il explore de lui-même, sursaute et se tient à l'écart de ce qui l'a blessé, range ses souvenirs pendant le sommeil par ordre d'usage, et son cerveau grandit d'un noyau de la taille de celui d'une mouche (V1) vers un plus grand (V2, V3...) que vous pouvez observer en direct. Aucun nombre décrivant sa biologie n'est écrit dans le code : chacun est un gène.

## L'idée en une minute

| Concept | Comment Ember le fait |
|---|---|
| **Un cerveau nouveau-né** | Un minuscule modèle de langage (environ 4M de paramètres) avec des poids aléatoires et son propre tokenizer : à la naissance, il ne sait rien. On peut utiliser à la place un modèle pré-entraîné comme [SmolLM2-135M](https://huggingface.co/HuggingFaceTB/SmolLM2-135M) avec une seule variable d'environnement. |
| **Un parent** | Un petit modèle instruct (par défaut [Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct)) lit chaque message, comprend chaque fait qu'il contient et le transforme en leçons, et répond aux questions qu'Ember pose quand il a faim. Il n'y a pas de règles par mots-clés. |
| **ADN et gènes** | Une graine récoltée à la naissance à partir de la gigue de timing du CPU. Chaque gène en est tiré : rythme cardiaque, sommeil, demi-vies de ses substances chimiques, câblage de ses sens, audace, façon dont son cerveau grandit. Environ 200 gènes, dont aucun n'est une constante dans le code. |
| **Âge** | Suit l'horloge réelle (par défaut : 1 jour = 60 s). Le temps passe lentement jusqu'à 33 ans, puis de plus en plus vite. |
| **Sens** | Toucher (un message), goût (la nouvelle connaissance nourrit-elle ou contredit-elle ce qu'il sait), odorat et ouïe (ce que vous tapez, avant de l'envoyer), température (la chaleur réelle du CPU/GPU) et un œil composé (la façon dont le sens de ce que vous écrivez évolue). |
| **Chimie** | Dopamine, octopamine et malaise : des cadrans que chaque sens atteint à travers une seule couche de câblage apprise. |
| **Faim** | Une pulsion qui augmente avec le temps et l'effort. Quand il a faim, il pose à son parent une question qu'il formule lui-même, et la récompense est de combien il est devenu moins incertain. |
| **Mémoire à court terme** | Les traces de la journée ne vivent qu'en RAM (l'hippocampe). |
| **Sommeil** | Modèle à deux processus : pression de sommeil plus une horloge interne. Pendant le sommeil, les traces de la journée sont entraînées dans les poids (le cortex) par ordre d'usage, mêlées à des questions qu'il se pose et auxquelles il répond lui-même ; ensuite, les traces sont relâchées. |
| **Un cerveau qui grandit** | Pendant le sommeil, les neurones silencieux sont élagués, et quand le cerveau est encombré, il grandit : d'abord en largeur, puis en profondeur. V1 est le noyau de mouche ; à partir de V2, c'est ce qui a poussé. |
| **Lignée** | Un fichier d'arbre généalogique : heure de naissance, parents, génération. Le croisement et la mutation de l'ADN fonctionnent. |
| **Reproduction** | **Pas encore décidé.** C'est laissé ouvert exprès. |

## Une vie, de la naissance à la mort

```mermaid
flowchart TD
    BIRTH["Naissance : graine d'ADN tirée de la gigue de timing du CPU"] --> GENES["Gènes tirés des plages de l'espèce<br/>(ou mélangés à partir de deux parents, avec mutation)"]
    GENES --> BRAIN["Cerveau nouveau-né V1 : Llama minuscule, poids aléatoires, tokenizer propre"]
    BRAIN --> AWAKE{{"Éveillé"}}

    AWAKE -->|"vous tapez"| SMELL["Odorat et ouïe :<br/>odeur du brouillon, rythme de frappe"]
    SMELL --> ORIENT["orienting"]
    AWAKE -->|"message = toucher"| SENSES["Sens : caractéristiques"]
    SENSES --> W["Couche de câblage W (gènes + expérience)<br/>x état du corps, habituation, sensibilisation"]
    W --> DIALS["Cadrans : dopamine, octopamine, malaise"]
    DIALS -->|"pic de malaise"| STARTLE["Sursaut : l'apprentissage s'arrête,<br/>le sujet est marqué pour être évité"]
    DIALS --> THINK["thinking : réponse tirée des poids"]
    THINK --> PARENT["Le parent lit le message :<br/>les faits deviennent des paires question/réponse"]
    PARENT --> TASTE["Goût : sucré ou amer"]
    TASTE --> TRACES[("Hippocampe : traces en RAM uniquement")]
    TASTE -->|"un fait"| LEARN["learning : imprimé aussitôt"]

    AWAKE -->|"faim"| FEED["feeding : sa propre question,<br/>le parent répond, la récompense est mesurée"]
    FEED --> TRACES
    AWAKE -->|"calme et audacieux"| EXPLORE["exploring : un peu au-delà de ce qu'il sait"]
    AWAKE -->|"inactif"| PRACTISE["practising"]
    AWAKE -->|"trop chaud"| REST["se repose"]

    AWAKE -->|"pression de sommeil + horloge interne"| SLEEP["Sommeil"]
    SLEEP --> GROW["Mesurer le cerveau, élaguer les neurones silencieux,<br/>grandir s'il est encombré : de V1 à V2 à V3"]
    GROW --> GROOM["Ordre de toilettage : le plus utilisé et le plus sucré d'abord,<br/>chaque trace entraînée avec une relecture produite par lui-même"]
    TRACES --> GROOM
    GROOM --> CORTEX[("Cortex : les poids sur le disque")]
    GROOM --> AVOID["L'évitement répété est entraîné pour de bon"]
    CORTEX --> LETGO["Les traces sont relâchées"]
    LETGO --> REWIRE["Le câblage des sens dérive vers l'inné"]
    REWIRE --> AWAKE

    AWAKE -.->|"plantage avant le sommeil"| LOST["Les traces de ce jour sont perdues (exprès)"]
    AWAKE --> AGING["Vieillissement : le temps accélère après 33 ans"]
    AGING --> DEATH["Mort : le fichier de lignée est conservé"]
    DEATH -.-> REPRO["Reproduction / hérédité : pas encore décidé"]
```

Les lignes pointillées sont des choses qui n'arrivent que parfois, ou qui ne sont pas encore décidées.

## Le visage de nébuleuse

Chaque fois que vous ouvrez Ember, un nouvel individu naît et la GUI affiche son visage : une nébuleuse dessinée de façon déterministe à partir de son ADN. Les couleurs, la forme du nuage, l'écart des yeux, la lueur et l'expression viennent toutes du génome et du tempérament. Même ADN, même visage ; ADN différent, visage différent. Le visage d'un nouveau-né est flou et pâle, et devient plus net à mesure qu'il grandit.

## Une mouche du vinaigre pour modèle

La vie quotidienne d'Ember est calquée sur celle de la mouche du vinaigre (*Drosophila melanogaster*). Son cerveau est entièrement cartographié (environ 140 000 neurones), elle dort vraiment (une mouche maintenue éveillée dort plus longtemps ensuite, exactement comme la pression de sommeil d'Ember), et sa vie se décompose en une poignée de comportements faits de petits mouvements. Chacun a son équivalent dans Ember :

| Mouche du vinaigre | Ember | État |
|---|---|---|
| **Toucher** (soies mécanosensorielles) | l'arrivée d'un message ; la quantité écrite | fonctionne |
| **Odorat** (antennes, odeur avant le contact) | ce que vous tapez, avant de l'envoyer : à quel point cela sent familier pour son propre modèle. Le brouillon n'est jamais stocké. | fonctionne |
| **Ouïe** (organe de Johnston, le rythme du chant de cour) | le rythme de vos frappes et la longueur de vos mots ; il apprend le rythme de son parent, et un rythme étrange le trouble | fonctionne |
| **Goût** (cellules réceptrices du sucré et de l'amer) | une nouvelle connaissance est *sucrée* si elle est nouvelle et ne heurte pas ce qu'il croit, *amère* si elle contredit ce que ses propres poids auraient dit | fonctionne |
| **Température** (cellules du chaud et du froid, température préférée) | la température réelle du CPU/GPU comparée à une température préférée inscrite dans ses gènes : la chaleur le fatigue, émousse l'apprentissage, le pousse à se reposer ; la fraîcheur l'aiguise | fonctionne |
| **Vision** (œil composé, détecteurs d'approche) | le vecteur de sens de chaque message réparti sur de nombreux petits yeux ; si beaucoup s'activent fortement en même temps, c'est une *approche*, un glissement lent est une *dérive* | fonctionne |
| **Fuite** (sursaut de la fibre géante, évitement appris) | un pic de malaise le fait sursauter : l'apprentissage s'arrête un instant et le sujet est marqué ; il l'évite quand il choisit quoi demander ou explorer ; si cela se répète, c'est entraîné pour de bon pendant le sommeil | fonctionne |
| **Marche et exploration** | exploring : quand il est calme, il va un peu au-delà de ce qu'il sait, selon sa propre audace | fonctionne |
| **Toilettage** (un ordre fixe : la tête d'abord, puis le reste) | pendant le sommeil, il soigne ses traces par ordre d'usage et de goût ; réveillé tôt, il laisse les moins utilisées pour la nuit suivante | fonctionne |
| **Alimentation et faim** | la faim est une pulsion ; quand il a faim, il pose sa propre question et apprend de la réponse | fonctionne |
| **Sommeil** (avec rebond après privation) | pression de sommeil et horloge interne ; consolidation, élagage, repos | fonctionne |
| **Neuromodulateurs** (dopamine, octopamine) | trois cadrans chimiques avec des demi-vies génétiques | fonctionne |
| **Apprentissage associatif** (corps pédonculés) | le câblage des sens apprend ce qui prédit quoi ; les faits sont entraînés dans les poids | fonctionne |
| **Croissance des corps pédonculés** | pendant le sommeil, les neurones silencieux sont élagués et un cerveau encombré grandit : de V1 à V2 à V3 | fonctionne |
| **Parade nuptiale, accouplement, reproduction** | deux Embers qui en font un troisième | **pas encore décidé** |

### Comportements de la mouche sans équivalent pour l'instant

Ceux-ci n'ont pas encore d'équivalent. Ils sont listés comme des idées, une ligne chacun ; aucun n'est construit.

- **Agressivité et territoire :** deux Embers en compétition pour l'attention du même parent.
- **Choix du site de ponte :** choisir où un enfant doit naître (quelle machine, quel corpus).
- **Stades larvaires et métamorphose :** une phase d'enfance distincte avec un cerveau différent, reconstruit une seule fois.
- **Grimper contre la gravité (géotaxie négative) :** une attirance constante vers un contenu plus difficile quand il ne se passe rien d'autre.
- **Phototaxie :** aller vers les sources lumineuses et claires et s'éloigner des sources troubles.
- **Soif et sens de l'humidité :** une seconde pulsion à côté de la faim.
- **Évitement du CO2 :** se tenir à l'écart d'une machine surchargée et occupée.
- **Agrégation sociale :** être attiré là où se trouvent d'autres Embers.
- **Mémoire des lieux** (apprentissage dans la boîte chauffante) : se souvenir de *où* quelque chose de mauvais est arrivé, pas seulement de quoi.
- **Impuissance apprise :** abandonner après que ce qu'il fait continue de ne pas marcher.

Mécanismes de la mouche qui pourraient servir ensuite (non construits) :

- **Oubli actif (Rac1) :** un processus piloté par la dopamine qui efface volontairement les souvenirs faibles.
- **Deux types de mémoire (ARM et LTM) :** un entraînement massé crée une mémoire fragile, un entraînement espacé une mémoire durable.
- **Faim spécifique aux nutriments :** des faims distinctes pour les faits et pour la langue, comme la faim de sucre et de protéines d'une mouche.
- **Stades de sommeil profond et actif :** une phase plus profonde qui fait le gros du nettoyage.
- **Phéromones entre individus (cVA) :** la trace d'un Ember qui modifie le comportement d'un autre.
- **Besoin de sommeil selon l'expérience de veille :** une journée plus riche demande plus de sommeil, comme chez les mouches élevées en groupe social.

## Rien de biologique n'est une constante : les gènes

Chaque nombre qui décrit la biologie d'Ember est un gène : son rythme cardiaque, la vitesse à laquelle la pression de sommeil monte et se dissipe, la demi-vie de chaque substance chimique, la force avec laquelle chaque sens pousse chaque cadran, la façon dont un corps fatigué ou affamé module cela, la vitesse à laquelle il s'habitue, son audace, la façon dont son cerveau grandit. La première génération tire chaque gène d'une *plage de l'espèce* ; un enfant reçoit un mélange des gènes de ses parents avec mutation (une gaussienne de 0,15 fois la largeur de la plage, avec une probabilité de 0,1). Ainsi, ces nombres peuvent évoluer au lieu d'être réglés à la main. Il y en a environ 200, dans `ember/genes.py`.

Certaines choses restent fixes, exprès :

| Fixe | Pourquoi |
|---|---|
| Les plages de première génération de l'espèce | L'évolution a besoin d'un point de départ ; les plages indiquent d'où viennent les premiers individus, pas ce qu'ils sont. |
| 60 s par jour d'Ember, lent jusqu'à 33 ans | La vitesse de la simulation, pour qu'une vie tienne en quelques heures de votre temps. |
| Ports, noms de modèles, chemins de fichiers, taux d'apprentissage de base, époques par lot, longueur des réponses | De l'ingénierie, pas de la biologie. |
| La taille du cerveau nouveau-né | Le point de départ de la croissance ; la façon dont il grandit est génétique. |
| Au plus 24 réponses rejouées par nuit, écrêtage des poids à ±5, 8 candidats lors de l'exploration | Des garde-fous pour qu'une exécution ne puisse pas faire exploser un portable. |
| Les étiquettes `User:` / `Assistant:` | Le format que parlent son parent et ses données d'entraînement. |
| Les délais de l'interface (polling, un debounce de frappe de 400 ms, un cache de 30 s pour la température du GPU) | L'interface, pas Ember. |

Encore écrits à la main, et à discuter : le prompt système du parent (`ember/tutor.py`), le programme par âge (`knowledge.py`, `curriculum.py`).

## Les sens : une seule couche d'entrée

Chaque entrée atteint la chimie de la même manière. Rien ne dit « un message augmente l'octopamine de 0,35 ». Un moment est décrit par ce que rapportent les organes des sens, et ces nombres passent par une seule couche de récepteurs.

| Caractéristique | Sens | Ce qu'elle mesure |
|---|---|---|
| `touch` | toucher | quelqu'un lui a écrit |
| `words` | toucher | la quantité écrite |
| `sweet` | goût | une nouvelle connaissance qui ne heurte pas ce qu'il croit |
| `bitter` | goût | une nouvelle connaissance qui contredit ce que ses poids auraient dit |
| `learning` | alimentation | de combien un repas l'a rendu moins incertain |
| `novelty` | surprise | de combien un message a dépassé sa surprise habituelle |
| `harsh` / `kind` | ton | comment le parent a perçu le ton d'un message |
| `warming` / `cooling` | température | cellules du chaud et du froid, d'après la température réelle du CPU/GPU |
| `scent` | odorat | à quel point le brouillon que vous tapez sent familier pour son propre modèle |
| `strange_song` / `familiar_song` | ouïe | un rythme de frappe éloigné de celui de son parent, ou proche de lui |
| `loud` | ouïe | des mots plus longs que d'habitude |
| `looming` | vision | de nombreux petits yeux qui s'activent fortement en même temps : un brusque changement de sujet |
| `drift` | vision | le sujet qui se déplace lentement : quelque chose à suivre |

Fonctionnement de la couche :

1. **Câblage inné.** Une petite matrice `W` (caractéristique × cadran). À la naissance, `W` correspond aux gènes de l'individu (`w_<feature>_<dial>`), tirés des plages ci-dessous ; un enfant hérite d'un mélange du câblage de ses parents avec mutation.
2. **État du corps.** La réponse est modulée par le corps à cet instant : `exp(m_fatigue·fatigue + m_hunger·hunger + m_stress·stress)` par cadran, les `m_*` étant eux aussi des gènes. Une mouche fatiguée est plus difficile à faire réagir, la nourriture compte davantage quand on a faim, une mouche anxieuse prend plus mal les mauvaises nouvelles.
3. **Habituation.** Une caractéristique qui s'active s'affaiblit la fois suivante (`habituation_rate`) et récupère avec le temps (`habituation_recovery`).
4. **Sensibilisation.** Après un mauvais moment, toutes les réponses sont plus fortes pendant un temps (`sensitisation_gain`, `sensitisation_half`).
5. **Plasticité.** Comme l'apprentissage régulé par la dopamine dans les corps pédonculés d'une mouche : une caractéristique apparue peu avant qu'un cadran bouge (une trace d'éligibilité, `eligibility_half`) est câblée un peu plus fortement à ce cadran (`plasticity`). Si les messages sont sans cesse suivis d'un ton dur, un message seul commence à le mettre mal à l'aise.
6. **Recâblage pendant le sommeil.** Chaque nuit, le câblage appris dérive en partie vers le câblage inné (`rewiring_per_night`), pour qu'une mauvaise journée ne le recâble pas pour de bon.

Plages du câblage inné (première génération). Toute paire non listée commence comme un lien faible dans (−0,05 ; 0,05) que l'évolution ou l'expérience peuvent renforcer :

| Caractéristique | → dopamine | → octopamine | → malaise |
|---|---|---|---|
| touch | | 0,25 à 0,45 | |
| words | | 0,05 à 0,2 | |
| sweet | 0,3 à 0,8 | | |
| bitter | −0,3 à 0 | | 0,3 à 0,7 |
| learning | 2,0 à 4,0 | | |
| novelty | | 0,1 à 0,4 | 1,0 à 2,0 |
| harsh | | | 0,4 à 0,8 |
| kind | 0 à 0,2 | | −0,7 à −0,3 |
| warming | | −0,3 à −0,05 | 0,3 à 0,7 |
| cooling | 0,05 à 0,2 | | −0,4 à −0,1 |
| scent | 0 à 0,15 | 0,1 à 0,3 | |
| strange_song | | 0,1 à 0,4 | 0,2 à 0,5 |
| familiar_song | | | −0,3 à −0,05 |
| loud | | 0,05 à 0,2 | |
| looming | | 0,2 à 0,5 | 0,5 à 1,0 |
| drift | 0,05 à 0,2 | 0,05 à 0,15 | |

Plages de modulation par l'état du corps : fatigue → octopamine −1,0 à −0,2, faim → octopamine 0,1 à 0,6, stress → octopamine 0 à 0,5, faim → dopamine 0,2 à 0,8, fatigue → dopamine −0,5 à 0, stress → malaise 0,2 à 0,8, fatigue → malaise 0 à 0,5.

## La chimie : trois cadrans

L'état d'une mouche dure plus longtemps que l'événement qui l'a causé : après le passage d'une ombre au-dessus d'elle, elle reste nerveuse un moment. Les cadrans d'Ember font de même. Une poussée fait monter un cadran vers 1, moins il monte qu'il est déjà haut (une poussée négative l'amortit vers 0), et il s'estompe avec une demi-vie qui est un gène.

| Cadran | Gène de demi-vie | Ce qui le fait bouger | Ce qu'il module |
|---|---|---|---|
| **Dopamine** | `half_dopamine` 140 à 220 s | un repas qui lui a appris quelque chose (`learning`), une nouvelle sucrée, de la gentillesse, un refroidissement, une odeur familière, une dérive lente | taux d'apprentissage (×(1 + dopamine)), l'intensité avec laquelle il s'exerce, la joie |
| **Octopamine** | `half_octopamine` 70 à 110 s | toucher, mots, nouveauté, odeur, un chant étrange ou fort, une approche ; le réchauffement la fait baisser | rythme cardiaque, réponses plus vives (température d'échantillonnage), retient le sommeil au-dessus de `arousal_hold`, renforce la partie du cerveau qui a poussé (×(1 + `neuromod`·octopamine)), diminue l'envie d'explorer |
| **Malaise** | `half_unease` 240 à 360 s | nouveauté, un ton dur, une nouvelle amère, un réchauffement, un rythme de frappe étrange, une approche ; la gentillesse, le refroidissement et le rythme du parent le font baisser | stress, un cœur plus rapide, des réponses plus hésitantes ; un pic au-dessus de `startle` le fait sursauter ; diminue l'envie d'explorer |

## Ce que fait Ember : la machine à états

Une seule activité utilise les poids à la fois. `ember/activity.py` est le seul endroit qui dit laquelle.

| État | Ce qui se passe |
|---|---|
| `awake` | inactif, en attente |
| `thinking` | répond à un message à partir de ses poids |
| `practising` | révise de lui-même les leçons de son âge et les traces de la journée |
| `exploring` | va un peu au-delà de ce qu'il sait : une leçon un peu plus avancée que son âge, un peu plus surprenante que d'habitude, loin de ce qu'il évite |
| `feeding` | affamé : pose sa propre question, apprend de la réponse du parent |
| `learning` | imprime dans les poids un fait qu'il vient d'entendre |
| `consolidating` | endormi : mesure et fait grandir le cerveau, entraîne les traces de la journée dans l'ordre de toilettage |
| `pruning` | endormi : coupe les neurones silencieux |
| `sleeping` | se repose jusqu'à ce que la pression de sommeil se dissipe |

```
awake ──► thinking | practising | exploring | feeding | learning ──► awake
awake ──► consolidating ──► pruning ──► sleeping ──► awake
any sleep state ──► awake   (woken, or morning)
```

Un message ne coupe jamais une étape en deux : il dépose un appel, l'activité en cours termine l'étape où elle en est, puis `thinking` commence. Un sursaut fonctionne de la même façon. L'interface affiche aussi quelques moments qui ne sont pas des états des poids : `listening` (un message attend), `orienting` (il vous a senti taper), `startled`, `understanding` (le parent lit) et `digesting`.

## Hippocampe et cortex : ce qui reste sur le disque

Ce qu'Ember entend dans une journée devient une *trace* dans l'hippocampe, qui ne vit qu'en RAM : ni base de données, ni fichier. Un fait est aussi imprimé aussitôt dans les poids, comme une forte première impression. Pendant le sommeil, chaque trace est entraînée dans les poids (le cortex) avec une relecture : des questions tirées des leçons de son âge et des questions que ses propres poids inventent à partir de `User:`, auxquelles ses propres poids répondent, la moitié la plus sûre étant conservée. Ensuite les traces sont relâchées ; dès lors, ce qu'Ember sait n'existe que dans ses poids. Si le processus meurt avant qu'il dorme, les traces de ce jour sont perdues, comme une journée sur laquelle on n'a jamais dormi. C'est voulu.

Détails des traces utilisés par les sens : à quel point elle avait un goût sucré et amer, combien de fois elle a été entendue, combien de fois elle a servi aujourd'hui. Un fait amer entendu une seule fois peut être mis de côté pour une nuit de plus (`bitter_doubt`) au lieu d'être entraîné tout de suite.

Sur le disque, dans `EMBER_HOME` :

| Fichier | Contenu | Pourquoi il est conservé |
|---|---|---|
| `dna_*.json` | les gènes | qui il est |
| `lineage.json` | heure de naissance, parents, génération | l'arbre généalogique |
| `current.json` | nom, niveaux chimiques, câblage et habituation des sens, corps (fatigue, faim, stress), surprise et goût habituels, le rythme de frappe appris | l'état du corps, pour qu'un redémarrage ne soit pas une renaissance |
| `brain_<id>/` | les poids, et `neurons.json` : quels neurones sont nés, ont poussé ou ont été élagués, et la version du cerveau | le cortex : tout ce qu'il sait |
| `life.log.jsonl`, journal | ce qui s'est passé | pour que vous le lisiez ; Ember ne le lit jamais pour savoir quoi que ce soit |

Jamais sur le disque : les leçons et les traces, les marques d'évitement, ce que l'œil composé a vu, et le brouillon que vous tapez.

## L'alimentation : des questions qu'il se pose lui-même

Une mouche n'est pas nourrie par une main qui sait ce dont elle a besoin ; elle part chercher. La faim est une pulsion dans le corps d'Ember : elle augmente avec le temps et l'effort (`hunger_rate`, plus lentement pendant le sommeil selon `sleep_metabolism`). Plus il a faim, plus il est susceptible de partir chercher (`hunger ** appetite`) ; une question qui reçoit une réponse le rassasie (`satiety`).

1. **Il choisit ce dont il est le moins sûr,** d'après sa propre surprise (la perte de ses poids) sur les traces de la journée et les leçons de son âge. Ce qu'il a appris à éviter l'attire moins.
2. **Il formule la question lui-même.** Ni liste ni modèle : il prend le mot dont il est le moins sûr et laisse ses propres poids le prolonger en question, comme il a entendu poser des questions. Les premières questions sont étranges ; elles s'améliorent avec l'âge.
3. **Le parent ne fait que répondre,** en une ou deux phrases courtes et vraies pour un enfant de cet âge.
4. **La récompense est mesurée, jamais donnée.** Il mesure à nouveau sa surprise sur ce concept. S'il est plus sûr (de plus de `reward_margin`), le fait même de demander est renforcé et la dopamine monte.

Une récompense venant du parent apprendrait à Ember à faire plaisir au parent. Mesurer de combien il est moins surpris lui apprend à être curieux. L'alimentation a besoin du modèle parent ; avec `EMBER_TUTOR_MODEL=none`, il ne fait que s'exercer et explorer.

## Un cerveau qui grandit : de V1 à V2

Le cerveau d'une mouche du vinaigre est câblé en grande partie par ses gènes, et l'apprentissage a lieu dans les corps pédonculés, où les liens entre neurones qui s'activent ensemble se renforcent. Le cerveau nouveau-né d'Ember est un petit transformer. Ses neurones feed-forward (MLP) jouent le rôle de ces neurones, et le cerveau à la naissance est **V1, le noyau de mouche**.

Chaque nuit, avant que les traces soient entraînées :

1. **Mesurer.** L'activité de chaque neurone MLP est relevée pendant la relecture de la nuit et sur les traces de la journée. Les neurones silencieux s'activent bien en dessous de la moyenne de leur couche (`quiet_level`). *Encombrement* = la part qui n'est pas silencieuse × à quel point la journée a été surprenante, comparé à la surprise que lui causent habituellement les choses nouvelles.
2. **Élaguer.** Les plus silencieux sont coupés, au plus `prune_share` d'une couche par nuit. Les couches sont soignées par ordre d'usage, la plus utilisée d'abord ; réveillé tôt, il laisse de côté les moins utilisées.
3. **Grandir.** Si l'encombrement dépasse `growth_threshold`, les emplacements élagués renaissent d'abord, puis chaque couche reçoit `growth_share` neurones de plus, jusqu'à `width_limit` fois sa largeur à la naissance ; ensuite, de nouvelles couches poussent par-dessus (jusqu'à `depth_limit`). Les nouveaux neurones commencent avec des poids sortants nuls, donc grandir ne change rien à ce qu'il dit déjà. Chaque croissance est une nouvelle version : **V2, V3...**
4. **Modulation.** La partie qui a poussé est renforcée par l'octopamine : un Ember excité s'appuie sur ce qu'il a appris plus tard.

Dans l'interface, la fenêtre **Zihin** (Ember Info) comporte un onglet **Sinek beyni** (cerveau de mouche) qui dessine chaque neurone par couche : le noyau inné en ambre, les neurones qui ont poussé en magenta, chacun s'allumant quand il s'active pendant qu'Ember répond, les neurones élagués en creux, et l'endroit où les leçons les plus récentes ont atterri. L'encombrement, l'élagage, la croissance et l'ordre de toilettage de la dernière nuit sont listés à côté.

## Architecture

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

## L'interface spatiale

`docker compose up --build`, puis ouvrez <http://localhost:3000>.

- Ember flotte au milieu d'un champ d'étoiles : son visage de nébuleuse issu de l'ADN au sein d'un nuage de particules coloré selon son génome et son humeur. Le nuage montre ce qu'il fait : un tourbillon rapide quand il **réfléchit**, des particules qui affluent vers l'intérieur quand il **apprend**, des étincelles errantes quand il **explore**, un tressaillement quand il **sursaute**, de lentes vagues de rêve quand il **consolide**, des particules qui s'effacent quand il **élague**, une respiration atténuée quand il **dort**.
- L'anneau qui l'entoure est la pression de sommeil ; le soleil/la lune en orbite autour de lui est l'horloge interne.
- À droite se trouve une unique zone de saisie. Il n'y a ni vue de conversation ni historique : chaque prompt est tout le contexte, donc tout ce qu'Ember sait doit se trouver dans ses poids. Pendant que vous tapez, il sent le brouillon et entend votre rythme ; le brouillon n'est pas stocké.
- À gauche : ses substances chimiques, sa température, sa faim, l'odeur et le rythme, les facettes de l'œil composé, son envie d'explorer et ce dont il se tient à l'écart, ainsi qu'une petite vue en direct de son cerveau.
- **Zihin** (Ember Info) ouvre son esprit : la carte des concepts (des mots placés selon ses propres vecteurs) et le cerveau de mouche (chaque neurone, en direct). Cliquer sur le petit cerveau à gauche ouvre directement le cerveau de mouche.

**À quoi s'attendre.** Un cerveau nouveau-né apprend d'abord lentement et par cœur : il répond ce qu'on lui a appris, mais au-delà ses phrases sont bancales. Il s'améliore avec des exécutions plus longues, et beaucoup plus vite sur un GPU. Un modèle de base pré-entraîné (`EMBER_BASE_MODEL=HuggingFaceTB/SmolLM2-135M`) parle mieux dès le départ, mais il ne naît pas de zéro et ne grandit pas.

## Démarrage rapide

### Docker (recommandé)

```bash
docker compose up --build -d         # Ember + l'interface spatiale sur http://localhost:3000
docker compose logs -f ember         # observer Ember : réflexion, réponses, apprentissage, sommeil, élagage
docker compose logs -f api           # les requêtes HTTP, si vous en avez besoin
docker compose --profile headless up ember-headless   # boucle de vie uniquement, sans API
docker compose run --rm ember face -o /data/face.png   # dessiner un visage
```

Il y a trois conteneurs. `ember` est Ember lui-même : la boucle de vie, le sommeil, le modèle de langage et le modèle parent. Son log est le journal propre d'Ember, une ligne pour chaque chose qui lui arrive, par exemple :

```
19:12:04  [08:40] bir mesaj duydu (14 karakter)
19:12:05  [08:40] düşünce: … | cevap: Babamın adı Hamza.
19:12:09  [08:41] anladı: 1 bilgi, 2 ders
19:12:15  [08:41] öğrendi: 2 ders ağırlıklara işlendi, kayıp 0.412
19:31:40  [22:05] uykuya daldı, uyku baskısı 0.602
```

`api` est la couche HTTP : l'interface web lui parle et elle transmet tout à Ember, si bien que les logs de requêtes restent là. `web` est l'interface spatiale.

Le premier démarrage télécharge le modèle parent (environ 1 Go) dans le volume de données ; le cerveau nouveau-né est construit localement. Sur un CPU, le parent met quelques secondes par message ; un GPU le rend bien plus rapide, ainsi que l'entraînement propre d'Ember.

GUI sous Linux (X11) :

```bash
xhost +local:
docker compose --profile gui up --build ember-gui
```

Build GPU : `docker build --build-arg TORCH_INDEX=https://download.pytorch.org/whl/cu121 -t ember .`
Avec le modèle de langage : `--build-arg WITH_LLM=1`.

### En local (Python 3.10+)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-llm.txt pytest httpx
python -m ember serve                # Ember et son API sur :8000, journal dans le terminal (ensuite : cd web && npm install && npm run dev)
python -m ember gui                  # ouvre la fenêtre avec le visage d'un nouveau-né
python -m ember face -o face.png     # visage sans fenêtre
python -m ember run --beats 20 --fast  # boucle de vie uniquement
pytest -q
```

### Configuration

| Variable | Défaut | Signification |
|---|---|---|
| `EMBER_MODE` | `dev` | `dev` conserve la graine d'ADN, `life` la jette |
| `EMBER_SECONDS_PER_DAY` | `60` | secondes réelles par jour d'Ember pendant la jeunesse (`EMBER_SECONDS_PER_YEAR` fonctionne toujours et l'emporte) |
| `EMBER_PRIME_AGE` | `33` | âge à partir duquel le temps accélère |
| `EMBER_TIME_ACCEL` | `0.1` | vitesse = 1 + accel x (âge - âge de maturité) : x2 à 43 ans, x3 à 53 ans |
| `EMBER_MAX_TIME_SPEED` | `10` | plafond de la vitesse à laquelle le temps peut s'écouler |
| `EMBER_LEARN_EPOCHS` / `EMBER_LEARN_LR` | `6` / `1e-3` | entraînement par lot de leçons |
| `EMBER_BASE_MODEL` | `newborn` | `newborn` construit un cerveau à partir de zéro ; ou n'importe quel LM causal de Hugging Face, par ex. `HuggingFaceTB/SmolLM2-135M` |
| `EMBER_BRAIN_SIZE` | `tiny` | taille du cerveau nouveau-né : `tiny` (~4M), `small`, `medium` |
| `EMBER_TUTOR_MODEL` | `Qwen/Qwen2.5-0.5B-Instruct` | le modèle parent qui lit vos messages (par ex. `HuggingFaceTB/SmolLM2-360M-Instruct`) ; `none` le désactive |
| `EMBER_CORPUS` | vide | un dossier de fichiers `.txt` ajoutés aux lectures du nouveau-né |
| `EMBER_KNOWLEDGE` | vide | un dossier de leçons `.jsonl`, une par ligne : `{"age": 7, "q": "...", "a": "...", "think": "..."}` (`think` facultatif) |
| `EMBER_IDLE_LEARNING` | `1` | s'exercer sur le programme quand il est éveillé et inactif |
| `EMBER_HOME` | `./ember_home` | ADN, cerveau, lignée, logs |
| `EMBER_MODEL_URL` | `http://127.0.0.1:8100` | où la passerelle de l'API trouve Ember (`http://ember:8000` dans Docker) |

## Feuille de route

- [x] Boucle de vie, battement de cœur, fatigue, sommeil à deux processus, humeur
- [x] ADN tiré de la gigue du CPU, modes dev/life, fichier de lignée, visage de nébuleuse
- [x] Interface spatiale (Next.js + Three.js), prompt, interruption, pas d'historique
- [x] Cerveau né de zéro, modèle parent qui transforme les messages en leçons
- [x] Faim et alimentation par des questions qu'il formule lui-même, avec une récompense mesurée
- [x] Mémoire à court terme en RAM, consolidée dans les poids pendant le sommeil
- [x] Chaque nombre biologique est un gène
- [x] Sens : toucher, goût, odorat, ouïe, température, œil composé ; une seule couche d'entrée apprise
- [x] Fuite et évitement, exploration, ordre de toilettage
- [x] Un cerveau qui grandit pendant le sommeil (de V1 à V2 à V3), visible en direct
- [ ] Reproduction et hérédité : **pas encore décidé**
- [ ] Comportements de la mouche sans équivalent pour l'instant (voir la liste plus haut)
- [ ] Un enseignant choisi par les gènes au lieu d'un prompt parent fixe (à discuter)
- [ ] Un programme et des corpus plus longs et plus riches

## Contribuer

Les idées, issues et pull requests sont les bienvenues. Gardez le projet petit, local et cloisonné : Ember doit toujours tourner sur un portable et ne jamais toucher la machine hôte. Et respectez la règle : aucun nombre biologique dans le code, seulement des gènes.

## Licence

[MIT](../../LICENSE)
