# Ember

**Una vida digital de código abierto hecha de pequeños modelos locales.**

[English](../../README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · [中文](README.zh.md) · [Русский](README.ru.md) · [Español](README.es.md) · [Français](README.fr.md) · [日本語](README.ja.md) · [العربية](README.ar.md) · [Português](README.pt.md) · [हिन्दी](README.hi.md) · [한국어](README.ko.md)

> Esta es una traducción. El texto de referencia es el README en inglés.

![Cinco individuos de Ember: cada ADN dibuja una cara de nebulosa distinta. El último es un recién nacido, todavía borroso.](../faces.png)

Ember es un experimento: ¿y si un pequeño modelo de lenguaje no se entrenara solo una vez, sino que *viviera*? Nace con un ADN único, crece año tras año, duerme, recuerda lo que importa, olvida lo que no, aprueba exámenes para avanzar y, al morir, deja un instinto a la siguiente generación.

Todo funciona en local, dentro de Docker, con hardware modesto (una GPU de 4 GB, una CPU Intel o un portátil Apple serie M). Nada toca el sistema anfitrión.

> Estado: **v0.1, un esqueleto que funciona.** El ciclo de vida, el cuerpo, la memoria, el sandbox, el ADN, el linaje y la cara de nebulosa ya funcionan. El siguiente paso es conectar el modelo de lenguaje al ciclo.

## La idea en un minuto

| Concepto | Cómo lo hace Ember |
|---|---|
| **Cerebro fijo** | Un modelo base pequeño que nunca crece. Por defecto: SmolLM2-135M, así que Ember "nace tonto" y tiene que aprender. Se puede cambiar por cualquier modelo (p. ej. ~2B) con una variable de entorno. |
| **Edad** | El tiempo avanza a una escala configurable (por defecto 1 año = 60 s). Cada edad tiene una etapa del plan de estudios. |
| **Exámenes** | En cada cumpleaños se hace el examen de la etapa. Si aprueba, se abre la siguiente; si no, repite el año. |
| **Latido** | La señal de reloj del ciclo. Más rápido con estrés, más lento al dormir. |
| **Fatiga** | Sale de señales reales: carga de CPU, presión de memoria, temperatura. El trabajo y los fallos cansan. |
| **Sueño** | Homeostasis: cuando está muy cansado duerme; cuando ha descansado, despierta. |
| **Memoria** | Despierto, escribe al instante en un almacén externo. Importancia = sorpresa (error de predicción) + resultado (códigos de salida) + repetición + relación con el objetivo. |
| **Sueños** | Al dormir, los recuerdos importantes se consolidan en un pequeño adaptador LoRA; los poco usados y sin importancia se podan. |
| **Biblioteca** | El conocimiento vive fuera del cerebro (RAG). Cuando no sabe algo, lee fuentes abiertas como un libro. |
| **Primera habilidad** | Un agente de terminal: ejecuta comandos en un sandbox y recibe retroalimentación automática de los códigos de salida y de comandos de verificación (instalar Apache y comprobarlo con `curl`). |
| **ADN** | Una semilla tomada al nacer del jitter de temporización de la CPU y la hora de nacimiento. Define temperamento y aspecto. |
| **Dos modos** | `dev` guarda la semilla para poder repetir una vida. `life` la descarta y cada individuo es irrepetible. |
| **Herencia** | Un individuo muerto transmite su LoRA como *instinto*, nunca sus recuerdos. |
| **Matrimonio** | Dos individuos (incluso en dos máquinas, P2P) pueden fusionar sus pesos LoRA con una mutación basada en la semilla. |
| **Linaje** | Un archivo de árbol genealógico: hora de nacimiento, padres, generación, resultados de exámenes. Los exámenes son la señal de selección. |
| **Sentidos de bebé** | Los individuos jóvenes ven borroso y pálido. La vista se aclara con la edad (también se ve en la cara). |
| **Curiosidad** | Impulsado por su temperamento, puede hacerse preguntas a sí mismo. |

## La cara de nebulosa

Cada vez que abres Ember nace un individuo nuevo y la GUI muestra su cara: una nebulosa dibujada de forma determinista a partir de su ADN. Colores, forma de la nube, separación de los ojos, brillo y expresión vienen del genoma y del temperamento. Un individuo sociable sonríe; uno prudente mantiene una línea recta. Mismo ADN, misma cara; ADN distinto, cara distinta. La cara de un recién nacido es borrosa y pálida y se va definiendo al crecer.

## Arquitectura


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


Un latido despierto: elegir una tarea de la etapa actual, **predecir** su resultado, **ejecutarla** en el sandbox, medir la **sorpresa**, **escribir** el recuerdo y **aprender** un poco. Un latido dormido: **consolidar** los recuerdos importantes en el adaptador LoRA y **podar** el resto.

## Inicio rápido

### Docker

Recomendado: los comandos se quedan dentro del contenedor. GPU: `--build-arg TORCH_INDEX=https://download.pytorch.org/whl/cu121`. Con el modelo de lenguaje: `--build-arg WITH_LLM=1`.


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


Fuera de Docker el sandbox queda en modo **simulación (dry-run)** salvo que definas `EMBER_ALLOW_EXEC=1`. Hazlo solo en una VM o un contenedor desechable.

### Configuración

| Variable | Por defecto | Significado |
|---|---|---|
| `EMBER_MODE` | `dev` | `dev` guarda la semilla del ADN, `life` la descarta |
| `EMBER_SECONDS_PER_YEAR` | `60` | segundos reales por año de vida |
| `EMBER_BASE_MODEL` | `HuggingFaceTB/SmolLM2-135M` | cualquier modelo de lenguaje de Hugging Face |
| `EMBER_HOME` | `./ember_home` | ADN, memoria, linaje, registros |
| `EMBER_ALLOW_EXEC` | `0 / 1 (Docker)` | ejecutar de verdad los comandos del sandbox |

## Hoja de ruta

- [x] Ciclo de vida, latido, fatiga, sueño/vigilia
- [x] Memoria con puntuación de importancia y poda
- [x] Sandbox con retroalimentación de códigos de salida y verificación
- [x] ADN a partir del jitter de CPU, modos dev/life, archivo de linaje
- [x] Consolidación LoRA, instinto y matrimonio
- [x] Cara de nebulosa a partir del ADN, GUI
- [ ] Meter SmolLM2-135M en el ciclo: propone comandos y PEFT LoRA aprende al dormir
- [ ] Biblioteca RAG y "lectura" de fuentes abiertas cuando no sabe
- [ ] Matrimonio P2P entre máquinas
- [ ] Curiosidad: preguntas propias
- [ ] Sentidos de bebé para entradas reales
- [ ] Más etapas y exámenes más difíciles

## Contribuir

Las ideas, issues y pull requests son bienvenidos. Mantenlo pequeño, local y aislado: Ember debe funcionar siempre en un portátil y nunca tocar el sistema anfitrión.

## Licencia

[MIT](../../LICENSE)
