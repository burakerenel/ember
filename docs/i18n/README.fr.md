# Ember

**Une vie numérique open source faite de petits modèles locaux.**

[English](../../README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · [中文](README.zh.md) · [Русский](README.ru.md) · [Español](README.es.md) · [Français](README.fr.md) · [日本語](README.ja.md) · [العربية](README.ar.md) · [Português](README.pt.md) · [हिन्दी](README.hi.md) · [한국어](README.ko.md)

> Ceci est une traduction. Le texte de référence est le README anglais.

![Cinq individus Ember : chaque ADN dessine un visage de nébuleuse différent. Le dernier vient de naître et reste flou.](../faces.png)

Ember est une expérience : et si un petit modèle de langage n'était pas seulement entraîné une fois, mais *vivait* ? Il naît avec un ADN unique, grandit année après année, dort, se souvient de ce qui compte, oublie le reste, passe des examens pour avancer et, à sa mort, transmet un instinct à la génération suivante.

Tout tourne en local, dans Docker, sur du matériel modeste (un GPU de 4 Go, un processeur Intel ou un portable Apple série M). Rien ne touche la machine hôte.

> État : **v0.1, un squelette qui fonctionne.** La boucle de vie, le corps, la mémoire, le bac à sable, l'ADN, la lignée et le visage de nébuleuse fonctionnent déjà. Prochaine étape : brancher le modèle de langage dans la boucle.

## L'idée en une minute

| Concept | Comment Ember le fait |
|---|---|
| **Cerveau fixe** | Un petit modèle de base qui ne grandit jamais. Par défaut : SmolLM2-135M, donc Ember « naît bête » et doit apprendre. Une variable d'environnement suffit pour utiliser un autre modèle (par ex. ~2B). |
| **Âge** | Le temps s'écoule à une échelle réglable (par défaut 1 an = 60 s). Chaque âge a son étape de programme. |
| **Examens** | À chaque anniversaire, l'examen de l'étape a lieu. Réussi : l'étape suivante s'ouvre. Raté : il redouble l'année. |
| **Battement de cœur** | Le signal d'horloge de la boucle. Plus rapide sous stress, plus lent pendant le sommeil. |
| **Fatigue** | Tirée de vrais signaux d'exécution : charge CPU, pression mémoire, température. Le travail et les échecs fatiguent. |
| **Sommeil** | Homéostasie : assez fatigué, il s'endort ; assez reposé, il se réveille. |
| **Mémoire** | Éveillé, il écrit aussitôt dans un stockage externe. Importance = surprise (erreur de prédiction) + résultat (codes de sortie) + répétition + lien avec l'objectif. |
| **Rêves** | Pendant le sommeil, les souvenirs importants sont consolidés dans un petit adaptateur LoRA ; les souvenirs peu utilisés et sans importance sont élagués. |
| **Bibliothèque** | Le savoir vit hors du cerveau (RAG). Quand il ne sait pas, il lit des sources ouvertes comme un livre. |
| **Première compétence** | Un agent de terminal : il lance des commandes dans un bac à sable et reçoit un retour automatique des codes de sortie et de commandes de vérification (installer Apache, puis le tester avec `curl`). |
| **ADN** | Une graine tirée à la naissance de la gigue temporelle du CPU et de l'heure de naissance. Elle fixe le tempérament et l'apparence. |
| **Deux modes** | `dev` garde la graine pour rejouer une vie. `life` la jette, et chaque individu devient unique. |
| **Hérédité** | Un individu mort transmet sa LoRA comme *instinct*, jamais ses souvenirs. |
| **Mariage** | Deux individus (même sur deux machines, en P2P) peuvent fusionner leurs poids LoRA avec une mutation fondée sur la graine. |
| **Lignée** | Un fichier d'arbre généalogique : heure de naissance, parents, génération, résultats d'examens. Les examens servent de signal de sélection. |
| **Sens du nourrisson** | Les jeunes individus voient flou et pâle. La vue s'affine avec l'âge (cela se voit aussi sur le visage). |
| **Curiosité** | Poussé par son tempérament, il peut se poser des questions à lui-même. |

## Le visage de nébuleuse

À chaque lancement d'Ember, un nouvel individu naît et la GUI affiche son visage : une nébuleuse dessinée de façon déterministe à partir de son ADN. Couleurs, forme du nuage, écart des yeux, lueur et expression viennent du génome et du tempérament. Un individu sociable sourit, un individu prudent garde une ligne droite. Même ADN, même visage ; ADN différent, visage différent. Le visage d'un nouveau-né est flou et pâle et se précise en grandissant.

## Architecture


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


Un battement éveillé : choisir une tâche de l'étape actuelle, **prédire** son résultat, l'**exécuter** dans le bac à sable, mesurer la **surprise**, **écrire** le souvenir, **apprendre** un peu. Un battement endormi : **consolider** les souvenirs importants dans l'adaptateur LoRA, **élaguer** le reste.

## Démarrage rapide

### Docker

Recommandé : les commandes restent dans le conteneur. GPU : `--build-arg TORCH_INDEX=https://download.pytorch.org/whl/cu121`. Avec le modèle de langage : `--build-arg WITH_LLM=1`.


```bash
docker compose up --build
docker compose run --rm ember face -o /data/face.png
xhost +local: && docker compose --profile gui up --build ember-gui
```


### En local (Python 3.10+)


```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt pytest
python -m ember gui
python -m ember face -o face.png
python -m ember run --beats 20 --fast
pytest -q
```


Hors de Docker, le bac à sable reste en mode **simulation (dry-run)** tant que `EMBER_ALLOW_EXEC=1` n'est pas défini. Ne le faites que dans une VM ou un conteneur jetable.

### Configuration

| Variable | Par défaut | Signification |
|---|---|---|
| `EMBER_MODE` | `dev` | `dev` garde la graine d'ADN, `life` la jette |
| `EMBER_SECONDS_PER_YEAR` | `60` | secondes réelles par année de vie |
| `EMBER_BASE_MODEL` | `HuggingFaceTB/SmolLM2-135M` | n'importe quel modèle de langage Hugging Face |
| `EMBER_HOME` | `./ember_home` | ADN, mémoire, lignée, journaux |
| `EMBER_ALLOW_EXEC` | `0 / 1 (Docker)` | exécuter vraiment les commandes du bac à sable |

## Feuille de route

- [x] Boucle de vie, battement, fatigue, sommeil/éveil
- [x] Mémoire avec score d'importance et élagage
- [x] Bac à sable avec retour des codes de sortie et des vérifications
- [x] ADN issu de la gigue CPU, modes dev/life, fichier de lignée
- [x] Consolidation LoRA, instinct et mariage
- [x] Visage de nébuleuse issu de l'ADN, GUI
- [ ] Mettre SmolLM2-135M dans la boucle : il propose des commandes, PEFT LoRA apprend pendant le sommeil
- [ ] Bibliothèque RAG et « lecture » de sources ouvertes quand il ne sait pas
- [ ] Mariage P2P entre machines
- [ ] Curiosité : questions qu'il se pose lui-même
- [ ] Sens du nourrisson pour de vraies entrées
- [ ] Plus d'étapes et des examens plus difficiles

## Contribuer

Idées, issues et pull requests sont les bienvenues. Gardez-le petit, local et isolé : Ember doit toujours tourner sur un portable et ne jamais toucher la machine hôte.

## Licence

[MIT](../../LICENSE)
