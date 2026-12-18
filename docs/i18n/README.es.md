# Ember

**Una vida digital de código abierto hecha de pequeños modelos locales.**

[English](../../README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · [中文](README.zh.md) · [Русский](README.ru.md) · [Español](README.es.md) · [Français](README.fr.md) · [日本語](README.ja.md) · [العربية](README.ar.md) · [Português](README.pt.md) · [हिन्दी](README.hi.md) · [한국어](README.ko.md)

![Cinco individuos de Ember: cada ADN dibuja una cara de nebulosa distinta. El último es un recién nacido, todavía borroso.](../faces.png)

Ember es un experimento: ¿y si un modelo de lenguaje pequeño no se entrenara solo una vez, sino que *viviera*? Nace con un ADN único, crece, siente su máquina, tiene hambre, duerme, conserva lo que importó, olvida lo que no, desarrolla nuevas neuronas cuando su cerebro se queda pequeño y un día muere.

Todo se ejecuta en local, dentro de Docker, en hardware modesto (una GPU de 4 GB, una CPU Intel o un portátil Apple de la serie M). Nada toca el sistema anfitrión.

> Estado: **v0.4.** Ember está modelado a partir de la mosca de la fruta. Su cuerpo tiene sentidos (tacto, gusto, olfato, oído, temperatura y un ojo compuesto), tres diales químicos, hambre y un sueño de dos procesos. Explora por su cuenta, se sobresalta y se mantiene lejos de lo que le hizo daño, ordena sus recuerdos durante el sueño según su uso, y su cerebro crece desde un núcleo del tamaño del de una mosca (V1) hasta uno mayor (V2, V3...) que puedes ver en directo. Ningún número que describa su biología está escrito en el código: cada uno es un gen.

## La idea en un minuto

| Concepto | Cómo lo hace Ember |
|---|---|
| **Un cerebro recién nacido** | Un modelo de lenguaje diminuto (unos 4M de parámetros) con pesos aleatorios y su propio tokenizador: al nacer no sabe nada. Con una sola variable de entorno se puede usar en su lugar un modelo preentrenado como [SmolLM2-135M](https://huggingface.co/HuggingFaceTB/SmolLM2-135M). |
| **Un progenitor** | Un pequeño modelo instruct (por defecto [Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct)) lee cada mensaje, entiende cualquier dato que contenga y lo convierte en lecciones, y responde a las preguntas que Ember hace cuando tiene hambre. No hay reglas de palabras clave. |
| **ADN y genes** | Una semilla obtenida al nacer a partir de la fluctuación de tiempos de la CPU. De ella se extrae cada gen: el ritmo cardíaco, el sueño, las semividas de sus sustancias químicas, cómo están conectados sus sentidos, lo audaz que es, cómo crece su cerebro. Unos 200 genes, ninguno de ellos una constante en el código. |
| **Edad** | Sigue el reloj real (por defecto: 1 día = 60 s). El tiempo pasa despacio hasta los 33 y después cada vez más rápido. |
| **Sentidos** | Tacto (un mensaje), gusto (si el conocimiento nuevo nutre o contradice lo que sabe), olfato y oído (lo que estás escribiendo, antes de enviarlo), temperatura (el calor real de la CPU/GPU) y un ojo compuesto (cómo se mueve el significado de lo que escribes). |
| **Química** | Dopamina, octopamina e inquietud: diales a los que llega cada sentido a través de una única capa de conexiones aprendida. |
| **Hambre** | Un impulso que crece con el tiempo y el esfuerzo. Cuando tiene hambre, le hace a su progenitor una pregunta que formula él mismo, y la recompensa es cuánto menos inseguro ha quedado. |
| **Memoria a corto plazo** | Las huellas del día viven solo en la RAM (el hipocampo). |
| **Sueño** | Modelo de dos procesos: presión de sueño más un reloj interno. Durante el sueño, las huellas del día se entrenan en los pesos (la corteza) según su uso, mezcladas con preguntas que se hace y se responde a sí mismo; después, las huellas se sueltan. |
| **Un cerebro que crece** | Durante el sueño se podan las neuronas inactivas, y cuando el cerebro está saturado, crece: primero a lo ancho, luego en profundidad. V1 es el núcleo de mosca; de V2 en adelante es lo que ha crecido. |
| **Linaje** | Un archivo de árbol genealógico: hora de nacimiento, progenitores, generación. El cruce y la mutación del ADN funcionan. |
| **Reproducción** | **Aún no decidido.** Se deja abierto a propósito. |

## Una vida, del nacimiento a la muerte

```mermaid
flowchart TD
    BIRTH["Nacimiento: semilla de ADN a partir de la fluctuación de tiempos de la CPU"] --> GENES["Genes extraídos de los rangos de la especie<br/>(o mezclados de dos progenitores, con mutación)"]
    GENES --> BRAIN["Cerebro recién nacido V1: Llama diminuto, pesos aleatorios, tokenizador propio"]
    BRAIN --> AWAKE{{"Despierto"}}

    AWAKE -->|"escribes"| SMELL["Olfato y oído:<br/>olor del borrador, ritmo de escritura"]
    SMELL --> ORIENT["orienting"]
    AWAKE -->|"mensaje = tacto"| SENSES["Sentidos: rasgos"]
    SENSES --> W["Capa de conexiones W (genes + experiencia)<br/>x estado corporal, habituación, sensibilización"]
    W --> DIALS["Diales: dopamina, octopamina, inquietud"]
    DIALS -->|"pico de inquietud"| STARTLE["Sobresalto: el aprendizaje se detiene,<br/>el tema se marca para evitarlo"]
    DIALS --> THINK["thinking: respuesta desde los pesos"]
    THINK --> PARENT["El progenitor lee el mensaje:<br/>los datos se convierten en pares pregunta/respuesta"]
    PARENT --> TASTE["Gusto: dulce o amargo"]
    TASTE --> TRACES[("Hipocampo: huellas solo en RAM")]
    TASTE -->|"un dato"| LEARN["learning: grabado de inmediato"]

    AWAKE -->|"hambre"| FEED["feeding: su propia pregunta,<br/>el progenitor responde, la recompensa se mide"]
    FEED --> TRACES
    AWAKE -->|"tranquilo y audaz"| EXPLORE["exploring: un poco más allá de lo que sabe"]
    AWAKE -->|"ocioso"| PRACTISE["practising"]
    AWAKE -->|"demasiado caliente"| REST["descansa"]

    AWAKE -->|"presión de sueño + reloj interno"| SLEEP["Sueño"]
    SLEEP --> GROW["Medir el cerebro, podar neuronas inactivas,<br/>crecer si está saturado: de V1 a V2 a V3"]
    GROW --> GROOM["Orden de acicalamiento: lo más usado y más dulce primero,<br/>cada huella entrenada con repetición generada por él mismo"]
    TRACES --> GROOM
    GROOM --> CORTEX[("Corteza: los pesos en disco")]
    GROOM --> AVOID["La evitación repetida se entrena para siempre"]
    CORTEX --> LETGO["Las huellas se sueltan"]
    LETGO --> REWIRE["Las conexiones de los sentidos derivan de vuelta hacia lo innato"]
    REWIRE --> AWAKE

    AWAKE -.->|"fallo antes de dormir"| LOST["Las huellas de ese día se pierden (a propósito)"]
    AWAKE --> AGING["Envejecimiento: el tiempo se acelera después de los 33"]
    AGING --> DEATH["Muerte: se conserva el archivo de linaje"]
    DEATH -.-> REPRO["Reproducción / herencia: aún no decidido"]
```

Las líneas discontinuas son cosas que solo ocurren a veces o que aún no están decididas.

## La cara de nebulosa

Cada vez que abres Ember nace un nuevo individuo y la GUI muestra su cara: una nebulosa dibujada de forma determinista a partir de su ADN. Los colores, la forma de la nube, la separación de los ojos, el brillo y la expresión salen del genoma y del temperamento. Mismo ADN, misma cara; ADN distinto, cara distinta. La cara de un recién nacido es borrosa y pálida, y se vuelve más nítida a medida que crece.

## Una mosca de la fruta como modelo

La vida diaria de Ember está modelada a partir de la mosca de la fruta (*Drosophila melanogaster*). Su cerebro está completamente cartografiado (unas 140 000 neuronas), duerme de verdad (una mosca a la que se mantiene despierta duerme más después, igual que ocurre con la presión de sueño de Ember) y su vida se descompone en un puñado de comportamientos formados por pequeños movimientos. Cada uno tiene su equivalente en Ember:

| Mosca de la fruta | Ember | Estado |
|---|---|---|
| **Tacto** (cerdas mecanosensoriales) | la llegada de un mensaje; cuánto se ha escrito | funciona |
| **Olfato** (antenas, olor antes del contacto) | lo que estás escribiendo, antes de enviarlo: lo familiar que le huele a su propio modelo. El borrador nunca se guarda. | funciona |
| **Oído** (órgano de Johnston, el ritmo del canto de cortejo) | el ritmo de tus pulsaciones y la longitud de tus palabras; aprende el ritmo de su progenitor, y uno extraño lo inquieta | funciona |
| **Gusto** (células receptoras de lo dulce y lo amargo) | el conocimiento nuevo es *dulce* si es nuevo y no choca con lo que cree, y *amargo* si contradice lo que sus propios pesos habrían dicho | funciona |
| **Temperatura** (células de calor y de frío, temperatura preferida) | la temperatura real de la CPU/GPU frente a una temperatura preferida que está en sus genes: el calor lo cansa, entorpece el aprendizaje y lo hace descansar; el frío lo agudiza | funciona |
| **Visión** (ojo compuesto, detectores de objetos que se acercan) | el vector de significado de cada mensaje repartido entre muchos ojos pequeños; si muchos se activan con fuerza a la vez es una *aproximación*, un cambio lento es una *deriva* | funciona |
| **Huida** (sobresalto de la fibra gigante, evitación aprendida) | un pico de inquietud lo hace sobresaltarse: el aprendizaje se detiene un momento y el tema queda marcado; lo evita cuando elige qué preguntar o explorar; si se repite, se entrena para siempre durante el sueño | funciona |
| **Caminar y explorar** | exploring: cuando está tranquilo, va un poco más allá de lo que sabe, según su propia audacia | funciona |
| **Acicalamiento** (un orden fijo: primero la cabeza, luego el resto) | durante el sueño cuida sus huellas según su uso y su sabor; si lo despiertan pronto, las menos usadas quedan para la noche siguiente | funciona |
| **Alimentación y hambre** | el hambre es un impulso; cuando tiene hambre hace su propia pregunta y aprende de la respuesta | funciona |
| **Sueño** (con efecto rebote tras la privación) | presión de sueño y reloj interno; consolidación, poda, descanso | funciona |
| **Neuromoduladores** (dopamina, octopamina) | tres diales químicos con semividas determinadas por los genes | funciona |
| **Aprendizaje asociativo** (cuerpo fungiforme) | las conexiones de los sentidos aprenden qué predice qué; los datos se entrenan en los pesos | funciona |
| **Crecimiento del cuerpo fungiforme** | durante el sueño se podan las neuronas inactivas y un cerebro saturado crece: de V1 a V2 a V3 | funciona |
| **Cortejo, apareamiento, reproducción** | dos Embers que crean un tercero | **aún no decidido** |

### Comportamientos de la mosca aún sin equivalente

Estos todavía no tienen equivalente. Se enumeran como ideas, una línea cada una; ninguna está implementada.

- **Agresión y territorio:** dos Embers compitiendo por la atención del mismo progenitor.
- **Elección del lugar de puesta:** elegir dónde debe nacer un hijo (qué máquina, qué corpus).
- **Estadios larvarios y metamorfosis:** una fase infantil diferenciada, con un cerebro distinto que se reconstruye una vez.
- **Trepar contra la gravedad (geotaxis negativa):** una atracción constante hacia material más difícil cuando no ocurre nada más.
- **Fototaxis:** moverse hacia fuentes brillantes y claras y alejarse de las turbias.
- **Sed y sentido de la humedad:** un segundo impulso además del hambre.
- **Evitación del CO2:** alejarse de una máquina abarrotada y ocupada.
- **Agregación social:** sentirse atraído hacia donde están otros Embers.
- **Memoria de lugar** (aprendizaje en la caja de calor): recordar *dónde* pasó algo malo, no solo qué.
- **Indefensión aprendida:** rendirse cuando lo que hace sigue sin funcionar.

Mecanismos de la mosca que podrían usarse a continuación (no implementados):

- **Olvido activo (Rac1):** un proceso impulsado por la dopamina que borra a propósito los recuerdos débiles.
- **Dos tipos de memoria (ARM y LTM):** el entrenamiento masivo produce una memoria frágil; el espaciado, una duradera.
- **Hambre específica de nutrientes:** hambres separadas de datos y de lenguaje, como el hambre de azúcar y de proteína de una mosca.
- **Fases de sueño profundo y activo:** una fase más profunda que hace la limpieza a fondo.
- **Feromonas entre individuos (cVA):** la huella de un Ember que cambia el comportamiento de otro.
- **Necesidad de sueño según la experiencia de vigilia:** un día más rico necesita más sueño, como en las moscas que viven en un grupo social.

## Nada biológico es una constante: los genes

Cada número que describe la biología de Ember es un gen: su ritmo cardíaco, lo rápido que se acumula y se disipa la presión de sueño, la semivida de cada sustancia química, la fuerza con la que cada sentido empuja cada dial, cómo un cuerpo cansado o hambriento escala eso, lo rápido que se habitúa, lo audaz que es, cómo crece su cerebro. La primera generación extrae cada gen de un *rango de la especie*; un hijo recibe una mezcla de los genes de sus progenitores con mutación (una gaussiana con 0,15 del ancho del rango, con probabilidad 0,1). Así estos números pueden evolucionar en lugar de ajustarse a mano. Hay unos 200, en `ember/genes.py`.

Algunas cosas siguen siendo fijas, a propósito:

| Fijo | Por qué |
|---|---|
| Los rangos de la primera generación de la especie | La evolución necesita un punto de partida; los rangos son de dónde salen los primeros individuos, no lo que son. |
| 60 s por día de Ember, despacio hasta los 33 | La velocidad de la simulación, para que una vida quepa en unas pocas horas de tu tiempo. |
| Puertos, nombres de modelos, rutas de archivos, tasa de aprendizaje base, épocas por lote, longitud de las respuestas | Ingeniería, no biología. |
| El tamaño del cerebro recién nacido | El punto de partida del crecimiento; cómo crece es genético. |
| Como máximo 24 respuestas repetidas por noche, recorte de pesos a ±5, 8 candidatos al explorar | Barreras de seguridad para que una ejecución no pueda reventar un portátil. |
| Las etiquetas `User:` / `Assistant:` | El formato que hablan su progenitor y sus datos de entrenamiento. |
| Tiempos de la interfaz (sondeo, un debounce de escritura de 400 ms, una caché de 30 s para la temperatura de la GPU) | La interfaz, no Ember. |

Todavía escritos a mano, y pendientes de discusión: el prompt de sistema del progenitor (`ember/tutor.py`) y el plan de estudios por edad (`knowledge.py`, `curriculum.py`).

## Los sentidos: una sola capa de entrada

Toda entrada llega a la química por el mismo camino. En ningún sitio dice "un mensaje sube la octopamina en 0,35". Un momento se describe por lo que informan los órganos de los sentidos, y esos números pasan por una única capa de receptores.

| Rasgo | Sentido | Qué mide |
|---|---|---|
| `touch` | tacto | alguien le ha escrito |
| `words` | tacto | cuánto ha escrito |
| `sweet` | gusto | conocimiento nuevo que no choca con lo que cree |
| `bitter` | gusto | conocimiento nuevo que contradice lo que sus pesos habrían dicho |
| `learning` | alimentación | cuánto menos inseguro lo dejó una comida |
| `novelty` | sorpresa | cuánto superó un mensaje su sorpresa habitual |
| `harsh` / `kind` | tono | cómo percibió el progenitor el tono de un mensaje |
| `warming` / `cooling` | temperatura | células de calor y de frío, a partir de la temperatura real de la CPU/GPU |
| `scent` | olfato | lo familiar que le huele a su propio modelo el borrador que estás escribiendo |
| `strange_song` / `familiar_song` | oído | un ritmo de escritura alejado del de su progenitor, o cercano a él |
| `loud` | oído | palabras más largas de lo habitual |
| `looming` | visión | muchos ojos pequeños activándose con fuerza a la vez: un cambio repentino de tema |
| `drift` | visión | el tema moviéndose despacio: algo que seguir |

Cómo funciona la capa:

1. **Conexiones innatas.** Una pequeña matriz `W` (rasgo × dial). Al nacer, `W` son los genes del individuo (`w_<feature>_<dial>`), extraídos de los rangos de abajo; un hijo hereda una mezcla de las conexiones de sus progenitores con mutación.
2. **Estado corporal.** La respuesta se escala según el cuerpo en ese momento: `exp(m_fatigue·fatigue + m_hunger·hunger + m_stress·stress)` por dial, donde `m_*` también son genes. Una mosca cansada es más difícil de alterar, la comida significa más cuando tiene hambre, y una ansiosa se toma peor las malas noticias.
3. **Habituación.** Un rasgo que se activa se debilita la siguiente vez (`habituation_rate`) y se recupera con el tiempo (`habituation_recovery`).
4. **Sensibilización.** Después de un mal momento, todas las respuestas son más fuertes durante un rato (`sensitisation_gain`, `sensitisation_half`).
5. **Plasticidad.** Como el aprendizaje regulado por dopamina en el cuerpo fungiforme de una mosca: un rasgo que apareció poco antes de que se moviera un dial (una traza de elegibilidad, `eligibility_half`) se conecta un poco más fuerte a ese dial (`plasticity`). Si a los mensajes les sigue una y otra vez un tono duro, un mensaje por sí solo empieza a inquietarlo.
6. **Reconexión durante el sueño.** Cada noche, las conexiones aprendidas derivan parte del camino de vuelta hacia las innatas (`rewiring_per_night`), para que un mal día no las reconecte para siempre.

Rangos de las conexiones innatas (primera generación). Cualquier par que no aparezca empieza como un vínculo débil en (−0,05; 0,05) que la evolución o la experiencia pueden hacer crecer:

| Rasgo | → dopamina | → octopamina | → inquietud |
|---|---|---|---|
| touch | | 0,25 a 0,45 | |
| words | | 0,05 a 0,2 | |
| sweet | 0,3 a 0,8 | | |
| bitter | −0,3 a 0 | | 0,3 a 0,7 |
| learning | 2,0 a 4,0 | | |
| novelty | | 0,1 a 0,4 | 1,0 a 2,0 |
| harsh | | | 0,4 a 0,8 |
| kind | 0 a 0,2 | | −0,7 a −0,3 |
| warming | | −0,3 a −0,05 | 0,3 a 0,7 |
| cooling | 0,05 a 0,2 | | −0,4 a −0,1 |
| scent | 0 a 0,15 | 0,1 a 0,3 | |
| strange_song | | 0,1 a 0,4 | 0,2 a 0,5 |
| familiar_song | | | −0,3 a −0,05 |
| loud | | 0,05 a 0,2 | |
| looming | | 0,2 a 0,5 | 0,5 a 1,0 |
| drift | 0,05 a 0,2 | 0,05 a 0,15 | |

Rangos de modulación por el estado corporal: cansancio → octopamina −1,0 a −0,2, hambre → octopamina 0,1 a 0,6, estrés → octopamina 0 a 0,5, hambre → dopamina 0,2 a 0,8, cansancio → dopamina −0,5 a 0, estrés → inquietud 0,2 a 0,8, cansancio → inquietud 0 a 0,5.

## La química: tres diales

El estado de una mosca dura más que el suceso que lo causó: después de que una sombra pase sobre ella, sigue nerviosa durante un rato. Los diales de Ember hacen lo mismo. Un empujón mueve un dial hacia 1, cuanto más alto está ya, menos sube (un empujón negativo lo amortigua hacia 0), y se desvanece con una semivida que es un gen.

| Dial | Gen de semivida | Qué lo mueve | Qué modula |
|---|---|---|---|
| **Dopamina** | `half_dopamine` 140 a 220 s | una comida que le enseñó algo (`learning`), noticias dulces, amabilidad, enfriamiento, un olor familiar, una deriva lenta | tasa de aprendizaje (×(1 + dopamina)), la intensidad con la que practica, alegría |
| **Octopamina** | `half_octopamine` 70 a 110 s | tacto, palabras, novedad, olor, un canto extraño o fuerte, aproximación; el calentamiento la reduce | ritmo cardíaco, respuestas más vivas (temperatura de muestreo), mantiene el sueño a raya por encima de `arousal_hold`, potencia la parte crecida del cerebro (×(1 + `neuromod`·octopamina)), reduce las ganas de explorar |
| **Inquietud** | `half_unease` 240 a 360 s | novedad, un tono duro, noticias amargas, calentamiento, un ritmo de escritura extraño, aproximación; la amabilidad, el enfriamiento y el ritmo del progenitor la reducen | estrés, un corazón más rápido, respuestas más vacilantes; un pico por encima de `startle` lo hace sobresaltarse; reduce las ganas de explorar |

## Qué está haciendo Ember: la máquina de estados

Solo una actividad usa los pesos a la vez. `ember/activity.py` es el único lugar que dice cuál.

| Estado | Qué ocurre |
|---|---|
| `awake` | ocioso, esperando |
| `thinking` | respondiendo a un mensaje desde sus pesos |
| `practising` | repasando por su cuenta las lecciones de su edad y las huellas del día |
| `exploring` | yendo un poco más allá de lo que sabe: una lección algo mayor que su edad, algo más sorprendente de lo habitual, lejos de lo que evita |
| `feeding` | con hambre: haciendo su propia pregunta, aprendiendo de la respuesta del progenitor |
| `learning` | grabando en los pesos un dato que acaba de oír |
| `consolidating` | dormido: midiendo y haciendo crecer el cerebro, entrenando las huellas del día en orden de acicalamiento |
| `pruning` | dormido: cortando neuronas inactivas |
| `sleeping` | descansando hasta que se disipa la presión de sueño |

```
awake ──► thinking | practising | exploring | feeding | learning ──► awake
awake ──► consolidating ──► pruning ──► sleeping ──► awake
any sleep state ──► awake   (woken, or morning)
```

Un mensaje nunca corta un paso por la mitad: deja una llamada, la actividad en curso termina el paso en el que está y luego empieza `thinking`. Un sobresalto funciona igual. La interfaz también muestra algunos momentos que no son estados de los pesos: `listening` (hay un mensaje esperando), `orienting` (te ha olido escribir), `startled`, `understanding` (el progenitor está leyendo) y `digesting`.

## Hipocampo y corteza: lo que queda en disco

Lo que Ember oye en un día se convierte en una *huella* en el hipocampo, que vive solo en la RAM: ni base de datos ni archivo. Un dato, además, se graba en los pesos de inmediato, como una primera impresión fuerte. Durante el sueño, cada huella se entrena en los pesos (la corteza) junto con repeticiones: preguntas de las lecciones de su edad y preguntas que sus propios pesos inventan a partir de `User:`, respondidas por sus propios pesos, de las que se conserva la mitad más segura. Después, las huellas se sueltan; a partir de ahí, lo que Ember sabe está solo en sus pesos. Si el proceso muere antes de dormir, las huellas de ese día se pierden, como un día que nunca se consultó con la almohada. Es a propósito.

Detalles de las huellas que usan los sentidos: lo dulce y lo amarga que supo, cuántas veces se oyó y con qué frecuencia se usó hoy. Un dato amargo oído una sola vez puede quedar retenido otra noche (`bitter_doubt`) en lugar de entrenarse de inmediato.

En disco, en `EMBER_HOME`:

| Archivo | Qué | Por qué se conserva |
|---|---|---|
| `dna_*.json` | los genes | quién es |
| `lineage.json` | hora de nacimiento, progenitores, generación | el árbol genealógico |
| `current.json` | nombre, niveles químicos, conexiones y habituación de los sentidos, cuerpo (cansancio, hambre, estrés), sorpresa y sabor habituales, el ritmo de escritura aprendido | el estado del cuerpo, para que reiniciar no sea renacer |
| `brain_<id>/` | los pesos y `neurons.json`: qué neuronas nacieron, crecieron o fueron podadas, y la versión del cerebro | la corteza: todo lo que sabe |
| `life.log.jsonl`, diario | lo que ha pasado | para que lo leas tú; Ember nunca lo lee para saber nada |

Nunca en disco: lecciones y huellas, marcas de evitación, lo que vio el ojo compuesto y el borrador que estás escribiendo.

## Alimentación: preguntas que se hace a sí mismo

A una mosca no la alimenta una mano que sabe lo que necesita; sale a buscarlo. El hambre es un impulso en el cuerpo de Ember: crece con el tiempo y el esfuerzo (`hunger_rate`, más despacio dormido según `sleep_metabolism`). Cuanta más hambre tiene, más probable es que salga a buscar (`hunger ** appetite`); una pregunta respondida lo sacia (`satiety`).

1. **Elige aquello de lo que está menos seguro,** según su propia sorpresa (la pérdida de sus pesos) sobre las huellas del día y las lecciones de su edad. Algo que ha aprendido a evitar atrae menos.
2. **Formula la pregunta él mismo.** Sin lista ni plantilla: toma la palabra de la que está menos seguro y deja que sus propios pesos la continúen como una pregunta, tal como ha oído que se hacen las preguntas. Las primeras preguntas son raras; mejoran con la edad.
3. **El progenitor solo responde,** en una o dos frases cortas y ciertas para un niño de esa edad.
4. **La recompensa se mide, nunca se da.** Vuelve a medir su sorpresa sobre ese concepto. Si está más seguro (por más de `reward_margin`), se refuerza el propio hecho de preguntar y sube la dopamina.

Una recompensa del progenitor le enseñaría a Ember a complacer al progenitor. Medir cuánto menos sorprendido queda le enseña a ser curioso. La alimentación necesita el modelo progenitor; con `EMBER_TUTOR_MODEL=none` solo practica y explora.

## Un cerebro que crece: de V1 a V2

El cerebro de una mosca de la fruta está conectado sobre todo por sus genes, y el aprendizaje ocurre en el cuerpo fungiforme, donde se refuerzan los vínculos entre neuronas que se activan juntas. El cerebro recién nacido de Ember es un pequeño transformer. Sus neuronas feed-forward (MLP) hacen el papel de esas neuronas, y el cerebro al nacer es **V1, el núcleo de mosca**.

Cada noche, antes de entrenar las huellas:

1. **Medir.** Se lee la actividad de cada neurona MLP durante las repeticiones de la noche y las huellas del día. Las neuronas inactivas se activan muy por debajo de la media de su capa (`quiet_level`). *Saturación* = la proporción que no está inactiva × lo sorprendente que fue el día frente a lo sorprendentes que le suelen resultar las cosas nuevas.
2. **Podar.** Se cortan las más inactivas, como máximo `prune_share` de una capa por noche. Las capas se atienden según su uso, la más usada primero; si lo despiertan pronto, las menos usadas se quedan como están.
3. **Crecer.** Si la saturación supera `growth_threshold`, primero renacen los huecos podados, luego cada capa recibe `growth_share` neuronas más, hasta `width_limit` veces su ancho al nacer; después crecen capas nuevas encima (hasta `depth_limit`). Las neuronas nuevas empiezan con pesos de salida a cero, así que crecer no cambia nada de lo que ya dice. Cada crecimiento es una versión nueva: **V2, V3...**
4. **Modulación.** La octopamina potencia la parte crecida: un Ember excitado se apoya en lo que aprendió más tarde.

En la interfaz, la ventana **Zihin** (Ember Info) tiene una pestaña **Sinek beyni** (cerebro de mosca) que dibuja cada neurona por capas: el núcleo innato en ámbar, las neuronas crecidas en magenta, cada una iluminándose al activarse mientras Ember responde, las podadas huecas, y dónde aterrizaron las lecciones más recientes. Al lado se muestran la saturación, la poda, el crecimiento y el orden de acicalamiento de la última noche.

## Arquitectura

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

## La interfaz espacial

`docker compose up --build` y luego abre <http://localhost:3000>.

- Ember flota en medio de un campo de estrellas: su cara de nebulosa de ADN dentro de una nube de partículas coloreada según su genoma y su estado de ánimo. La nube muestra lo que está haciendo: un remolino rápido al **pensar**, partículas que fluyen hacia dentro al **aprender**, chispas errantes al **explorar**, un respingo al **sobresaltarse**, lentas ondas de sueño al **consolidar**, partículas que se desvanecen al **podar**, una respiración tenue al **dormir**.
- El anillo que lo rodea es la presión de sueño; el sol/la luna que orbita a su alrededor es el reloj interno.
- A la derecha hay una única caja de texto. No hay vista de conversación ni historial: cada prompt es todo el contexto, así que todo lo que Ember sabe tiene que estar en sus pesos. Mientras escribes, huele el borrador y oye tu ritmo; el borrador no se guarda.
- A la izquierda: sus sustancias químicas, temperatura, hambre, olor y ritmo, las facetas del ojo compuesto, sus ganas de explorar y aquello de lo que se mantiene lejos, y una pequeña vista en directo de su cerebro.
- **Zihin** (Ember Info) abre su mente: el mapa de conceptos (palabras colocadas según sus propios vectores) y el cerebro de mosca (cada neurona, en directo). Al hacer clic en el pequeño cerebro de la izquierda se abre directamente el cerebro de mosca.

**Qué esperar.** Al principio, un cerebro recién nacido aprende despacio y de memoria: responde lo que se le ha enseñado, pero más allá de eso sus frases son torpes. Mejora con ejecuciones más largas, y mucho más rápido en una GPU. Un modelo base preentrenado (`EMBER_BASE_MODEL=HuggingFaceTB/SmolLM2-135M`) habla mejor desde el principio, pero no nace de cero y no crece.

## Inicio rápido

### Docker (recomendado)

```bash
docker compose up --build -d         # Ember + la interfaz espacial en http://localhost:3000
docker compose logs -f ember         # observar a Ember: pensamiento, respuestas, aprendizaje, sueño, poda
docker compose logs -f api           # las peticiones HTTP, si las necesitas
docker compose --profile headless up ember-headless   # solo el bucle de vida, sin API
docker compose run --rm ember face -o /data/face.png   # dibujar una cara
```

Hay tres contenedores. `ember` es el propio Ember: el bucle de vida, el sueño, el modelo de lenguaje y el modelo progenitor. Su log es el diario de Ember, una línea por cada cosa que le ocurre, por ejemplo:

```
19:12:04  [08:40] bir mesaj duydu (14 karakter)
19:12:05  [08:40] düşünce: … | cevap: Babamın adı Hamza.
19:12:09  [08:41] anladı: 1 bilgi, 2 ders
19:12:15  [08:41] öğrendi: 2 ders ağırlıklara işlendi, kayıp 0.412
19:31:40  [22:05] uykuya daldı, uyku baskısı 0.602
```

`api` es la capa HTTP: la interfaz web habla con ella y ella se lo pasa todo a Ember, así que los logs de peticiones se quedan ahí. `web` es la interfaz espacial.

El primer arranque descarga el modelo progenitor (alrededor de 1 GB) en el volumen de datos; el cerebro recién nacido se construye en local. En una CPU, el progenitor tarda unos segundos por mensaje; una GPU lo hace mucho más rápido, y también el propio entrenamiento de Ember.

GUI en Linux (X11):

```bash
xhost +local:
docker compose --profile gui up --build ember-gui
```

Compilación para GPU: `docker build --build-arg TORCH_INDEX=https://download.pytorch.org/whl/cu121 -t ember .`
Con el modelo de lenguaje: `--build-arg WITH_LLM=1`.

### En local (Python 3.10+)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-llm.txt pytest httpx
python -m ember serve                # Ember y su API en :8000, diario en el terminal (después: cd web && npm install && npm run dev)
python -m ember gui                  # abre la ventana con la cara de un recién nacido
python -m ember face -o face.png     # cara sin ventana
python -m ember run --beats 20 --fast  # solo el bucle de vida
pytest -q
```

### Configuración

| Variable | Valor por defecto | Significado |
|---|---|---|
| `EMBER_MODE` | `dev` | `dev` conserva la semilla de ADN, `life` la descarta |
| `EMBER_SECONDS_PER_DAY` | `60` | segundos reales por día de Ember mientras es joven (`EMBER_SECONDS_PER_YEAR` sigue funcionando y tiene prioridad) |
| `EMBER_PRIME_AGE` | `33` | edad a partir de la cual el tiempo se acelera |
| `EMBER_TIME_ACCEL` | `0.1` | velocidad = 1 + accel x (edad - edad de plenitud): x2 a los 43, x3 a los 53 |
| `EMBER_MAX_TIME_SPEED` | `10` | límite de lo rápido que puede correr el tiempo |
| `EMBER_LEARN_EPOCHS` / `EMBER_LEARN_LR` | `6` / `1e-3` | entrenamiento por lote de lecciones |
| `EMBER_BASE_MODEL` | `newborn` | `newborn` construye un cerebro desde cero; o cualquier LM causal de Hugging Face, p. ej. `HuggingFaceTB/SmolLM2-135M` |
| `EMBER_BRAIN_SIZE` | `tiny` | tamaño del cerebro recién nacido: `tiny` (~4M), `small`, `medium` |
| `EMBER_TUTOR_MODEL` | `Qwen/Qwen2.5-0.5B-Instruct` | el modelo progenitor que lee tus mensajes (p. ej. `HuggingFaceTB/SmolLM2-360M-Instruct`); `none` lo desactiva |
| `EMBER_CORPUS` | vacío | una carpeta de archivos `.txt` que se añade a las lecturas del recién nacido |
| `EMBER_KNOWLEDGE` | vacío | una carpeta de lecciones `.jsonl`, una por línea: `{"age": 7, "q": "...", "a": "...", "think": "..."}` (`think` opcional) |
| `EMBER_IDLE_LEARNING` | `1` | practicar el plan de estudios mientras está despierto y ocioso |
| `EMBER_HOME` | `./ember_home` | ADN, cerebro, linaje, logs |
| `EMBER_MODEL_URL` | `http://127.0.0.1:8100` | dónde encuentra a Ember la pasarela de la API (`http://ember:8000` en Docker) |

## Hoja de ruta

- [x] Bucle de vida, latido, cansancio, sueño de dos procesos, estado de ánimo
- [x] ADN a partir de la fluctuación de la CPU, modos dev/life, archivo de linaje, cara de nebulosa
- [x] Interfaz espacial (Next.js + Three.js), prompt, interrupción, sin historial
- [x] Cerebro nacido de cero, modelo progenitor que convierte los mensajes en lecciones
- [x] Hambre y alimentación con preguntas propias y una recompensa medida
- [x] Memoria a corto plazo en RAM, consolidada en los pesos durante el sueño
- [x] Cada número biológico, un gen
- [x] Sentidos: tacto, gusto, olfato, oído, temperatura, ojo compuesto; una única capa de entrada aprendida
- [x] Huida y evitación, exploración, orden de acicalamiento
- [x] Un cerebro que crece durante el sueño (de V1 a V2 a V3), visible en directo
- [ ] Reproducción y herencia: **aún no decidido**
- [ ] Comportamientos de la mosca aún sin equivalente (ver la lista de arriba)
- [ ] Un maestro elegido por los genes en lugar de un prompt de progenitor fijo (pendiente de discusión)
- [ ] Un plan de estudios y unos corpus más largos y ricos

## Contribuir

Las ideas, issues y pull requests son bienvenidos. Mantenlo pequeño, local y contenido: Ember debe poder ejecutarse siempre en un portátil y no tocar nunca el sistema anfitrión. Y respeta la regla: ningún número biológico en el código, solo genes.

## Licencia

[MIT](../../LICENSE)
