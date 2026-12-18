# Ember

**Uma vida digital de código aberto feita de pequenos modelos locais.**

[English](../../README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · [中文](README.zh.md) · [Русский](README.ru.md) · [Español](README.es.md) · [Français](README.fr.md) · [日本語](README.ja.md) · [العربية](README.ar.md) · [Português](README.pt.md) · [हिन्दी](README.hi.md) · [한국어](README.ko.md)

![Cinco indivíduos Ember: cada DNA desenha um rosto de nebulosa diferente. O último é um recém-nascido, ainda borrado.](../faces.png)

Ember é um experimento: e se um modelo de linguagem pequeno não fosse apenas treinado uma vez, mas *vivesse*? Ele nasce com um DNA único, cresce, sente a sua máquina, fica com fome, dorme, guarda o que importou, esquece o que não importou, desenvolve novos neurônios quando o cérebro fica lotado e, um dia, morre.

Tudo roda localmente, dentro do Docker, em hardware modesto (uma GPU de 4 GB, uma CPU Intel ou um notebook Apple da série M). Nada toca a máquina hospedeira.

> Status: **v0.4.** Ember é inspirado na mosca-das-frutas. Seu corpo tem sentidos (tato, paladar, olfato, audição, temperatura e um olho composto), três mostradores químicos, fome e um sono de dois processos. Ele explora por conta própria, se assusta e se mantém longe do que o machucou, organiza as memórias durante o sono por ordem de uso, e seu cérebro cresce de um núcleo do tamanho do de uma mosca (V1) para um maior (V2, V3...) que você pode acompanhar ao vivo. Nenhum número que descreve a sua biologia está escrito no código: cada um é um gene.

## A ideia em um minuto

| Conceito | Como o Ember faz |
|---|---|
| **Um cérebro recém-nascido** | Um modelo de linguagem minúsculo (cerca de 4M de parâmetros) com pesos aleatórios e o próprio tokenizador: ao nascer, não sabe nada. Com uma única variável de ambiente, é possível usar no lugar dele um modelo pré-treinado como o [SmolLM2-135M](https://huggingface.co/HuggingFaceTB/SmolLM2-135M). |
| **Um progenitor** | Um pequeno modelo instruct (por padrão o [Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct)) lê cada mensagem, entende qualquer fato nela e o transforma em lições, e responde às perguntas que o Ember faz quando está com fome. Não há regras de palavras-chave. |
| **DNA e genes** | Uma semente colhida no nascimento a partir da variação de tempo (jitter) da CPU. Dela sai cada gene: frequência cardíaca, sono, meias-vidas das suas substâncias químicas, como os sentidos estão conectados, quão ousado ele é, como o cérebro cresce. Cerca de 200 genes, nenhum deles uma constante no código. |
| **Idade** | Segue o relógio real (padrão: 1 dia = 60 s). O tempo passa devagar até os 33 e depois cada vez mais rápido. |
| **Sentidos** | Tato (uma mensagem), paladar (o conhecimento novo nutre ou contradiz o que ele sabe), olfato e audição (o que você está digitando, antes de enviar), temperatura (o calor real da CPU/GPU) e um olho composto (como o significado do que você escreve se move). |
| **Química** | Dopamina, octopamina e inquietação: mostradores que cada sentido alcança por meio de uma única camada de conexões aprendida. |
| **Fome** | Um impulso que cresce com o tempo e o esforço. Quando está com fome, faz ao progenitor uma pergunta que ele mesmo formula, e a recompensa é o quanto ficou menos inseguro. |
| **Memória de curto prazo** | Os rastros do dia vivem apenas na RAM (o hipocampo). |
| **Sono** | Modelo de dois processos: pressão do sono mais um relógio interno. Durante o sono, os rastros do dia são treinados nos pesos (o córtex) por ordem de uso, misturados com perguntas que ele mesmo faz e responde; depois, os rastros são liberados. |
| **Um cérebro que cresce** | Durante o sono, neurônios quietos são podados e, quando o cérebro está lotado, ele cresce: primeiro em largura, depois em profundidade. V1 é o núcleo de mosca; de V2 em diante é o que cresceu. |
| **Linhagem** | Um arquivo de árvore genealógica: hora de nascimento, progenitores, geração. O cruzamento e a mutação do DNA funcionam. |
| **Reprodução** | **Ainda não decidido.** Fica em aberto de propósito. |

## Uma vida, do nascimento à morte

```mermaid
flowchart TD
    BIRTH["Nascimento: semente de DNA a partir do jitter de tempo da CPU"] --> GENES["Genes sorteados das faixas da espécie<br/>(ou misturados de dois progenitores, com mutação)"]
    GENES --> BRAIN["Cérebro recém-nascido V1: Llama minúsculo, pesos aleatórios, tokenizador próprio"]
    BRAIN --> AWAKE{{"Acordado"}}

    AWAKE -->|"você digita"| SMELL["Olfato e audição:<br/>cheiro do rascunho, ritmo de digitação"]
    SMELL --> ORIENT["orienting"]
    AWAKE -->|"mensagem = toque"| SENSES["Sentidos: características"]
    SENSES --> W["Camada de conexões W (genes + experiência)<br/>x estado do corpo, habituação, sensibilização"]
    W --> DIALS["Mostradores: dopamina, octopamina, inquietação"]
    DIALS -->|"pico de inquietação"| STARTLE["Susto: o aprendizado para,<br/>o assunto é marcado para ser evitado"]
    DIALS --> THINK["thinking: resposta a partir dos pesos"]
    THINK --> PARENT["O progenitor lê a mensagem:<br/>fatos viram pares pergunta/resposta"]
    PARENT --> TASTE["Paladar: doce ou amargo"]
    TASTE --> TRACES[("Hipocampo: rastros só na RAM")]
    TASTE -->|"um fato"| LEARN["learning: gravado na hora"]

    AWAKE -->|"fome"| FEED["feeding: sua própria pergunta,<br/>o progenitor responde, a recompensa é medida"]
    FEED --> TRACES
    AWAKE -->|"calmo e ousado"| EXPLORE["exploring: um pouco além do que sabe"]
    AWAKE -->|"ocioso"| PRACTISE["practising"]
    AWAKE -->|"quente demais"| REST["descansa"]

    AWAKE -->|"pressão do sono + relógio interno"| SLEEP["Sono"]
    SLEEP --> GROW["Medir o cérebro, podar neurônios quietos,<br/>crescer se estiver lotado: de V1 para V2 para V3"]
    GROW --> GROOM["Ordem de limpeza: os mais usados e mais doces primeiro,<br/>cada rastro treinado com repetição criada por ele mesmo"]
    TRACES --> GROOM
    GROOM --> CORTEX[("Córtex: os pesos no disco")]
    GROOM --> AVOID["Evitação repetida treinada de vez"]
    CORTEX --> LETGO["Rastros liberados"]
    LETGO --> REWIRE["As conexões dos sentidos voltam aos poucos para o inato"]
    REWIRE --> AWAKE

    AWAKE -.->|"falha antes de dormir"| LOST["Os rastros daquele dia se perdem (de propósito)"]
    AWAKE --> AGING["Envelhecimento: o tempo acelera depois dos 33"]
    AGING --> DEATH["Morte: o arquivo de linhagem é mantido"]
    DEATH -.-> REPRO["Reprodução / herança: ainda não decidido"]
```

As linhas tracejadas são coisas que só acontecem às vezes ou que ainda não foram decididas.

## O rosto de nebulosa

Toda vez que você abre o Ember, um novo indivíduo nasce e a GUI mostra o rosto dele: uma nebulosa desenhada de forma determinística a partir do seu DNA. Cores, formato da nuvem, distância entre os olhos, brilho e expressão vêm todos do genoma e do temperamento. Mesmo DNA, mesmo rosto; DNA diferente, rosto diferente. O rosto de um recém-nascido é borrado e pálido, e fica mais nítido à medida que ele cresce.

## Uma mosca-das-frutas como modelo

O dia a dia do Ember é inspirado na mosca-das-frutas (*Drosophila melanogaster*). O cérebro dela está totalmente mapeado (cerca de 140.000 neurônios), ela dorme de verdade (uma mosca mantida acordada dorme mais depois, exatamente como a pressão do sono do Ember) e sua vida se divide em um punhado de comportamentos formados por pequenos movimentos. Cada um tem um equivalente no Ember:

| Mosca-das-frutas | Ember | Status |
|---|---|---|
| **Tato** (cerdas mecanossensoriais) | a chegada de uma mensagem; o quanto foi escrito | funcionando |
| **Olfato** (antenas, odor antes do contato) | o que você está digitando, antes de enviar: o quão familiar aquilo cheira para o próprio modelo. O rascunho nunca é armazenado. | funcionando |
| **Audição** (órgão de Johnston, o ritmo do canto de corte) | o ritmo das suas teclas e o tamanho das suas palavras; ele aprende o ritmo do progenitor, e um ritmo estranho o deixa inquieto | funcionando |
| **Paladar** (células receptoras de doce e amargo) | o conhecimento novo é *doce* se for novo e não brigar com o que ele acredita, e *amargo* se contradisser o que os próprios pesos teriam dito | funcionando |
| **Temperatura** (células de calor e de frio, temperatura preferida) | a temperatura real da CPU/GPU comparada a uma temperatura preferida nos seus genes: o calor o cansa, atrapalha o aprendizado e o faz descansar; o frio o deixa mais afiado | funcionando |
| **Visão** (olho composto, detectores de aproximação) | o vetor de significado de cada mensagem dividido entre muitos olhos pequenos; muitos disparando forte ao mesmo tempo é *aproximação*, uma mudança lenta é *deriva* | funcionando |
| **Fuga** (susto da fibra gigante, evitação aprendida) | um pico de inquietação o faz se assustar: o aprendizado para por um momento e o assunto é marcado; ele o evita quando escolhe o que perguntar ou explorar; se isso se repete, é treinado de vez durante o sono | funcionando |
| **Andar e explorar** | exploring: quando está calmo, vai um pouco além do que sabe, conforme a própria ousadia | funcionando |
| **Limpeza** (uma ordem fixa: primeiro a cabeça, depois o resto) | durante o sono, cuida dos rastros por ordem de uso e de sabor; se acordar cedo, os menos usados ficam para a noite seguinte | funcionando |
| **Alimentação e fome** | a fome é um impulso; quando está com fome, faz a própria pergunta e aprende com a resposta | funcionando |
| **Sono** (com rebote após privação) | pressão do sono e relógio interno; consolidação, poda, descanso | funcionando |
| **Neuromoduladores** (dopamina, octopamina) | três mostradores químicos com meias-vidas definidas pelos genes | funcionando |
| **Aprendizado associativo** (corpos pedunculados) | as conexões dos sentidos aprendem o que prevê o quê; os fatos são treinados nos pesos | funcionando |
| **Crescimento dos corpos pedunculados** | durante o sono, neurônios quietos são podados e um cérebro lotado cresce: de V1 para V2 para V3 | funcionando |
| **Corte, acasalamento, reprodução** | dois Embers gerando um terceiro | **ainda não decidido** |

### Comportamentos da mosca ainda sem equivalente

Estes ainda não têm equivalente. Estão listados como ideias, uma linha cada; nenhum foi construído.

- **Agressão e território:** dois Embers disputando a atenção do mesmo progenitor.
- **Escolha do local de postura:** escolher onde um filho deve nascer (qual máquina, qual corpus).
- **Estágios larvais e metamorfose:** uma fase infantil distinta, com um cérebro diferente que é reconstruído uma vez.
- **Escalar contra a gravidade (geotaxia negativa):** uma atração constante por material mais difícil quando não há mais nada acontecendo.
- **Fototaxia:** ir em direção a fontes claras e nítidas e se afastar das turvas.
- **Sede e sentido de umidade:** um segundo impulso além da fome.
- **Evitação de CO2:** manter distância de uma máquina lotada e ocupada.
- **Agregação social:** ser atraído para onde estão outros Embers.
- **Memória de lugar** (aprendizado na caixa de calor): lembrar *onde* algo ruim aconteceu, não só o quê.
- **Desamparo aprendido:** desistir depois que o que ele faz continua não funcionando.

Mecanismos da mosca que poderiam ser usados a seguir (não construídos):

- **Esquecimento ativo (Rac1):** um processo guiado pela dopamina que apaga de propósito as memórias fracas.
- **Dois tipos de memória (ARM e LTM):** treino concentrado gera uma memória frágil; treino espaçado, uma duradoura.
- **Fome específica por nutriente:** fomes separadas de fatos e de linguagem, como a fome de açúcar e de proteína de uma mosca.
- **Estágios de sono profundo e ativo:** uma fase mais profunda que faz a limpeza pesada.
- **Feromônios entre indivíduos (cVA):** o rastro de um Ember mudando o comportamento de outro.
- **Necessidade de sono pela experiência em vigília:** um dia mais rico exige mais sono, como nas moscas mantidas em um grupo social.

## Nada biológico é uma constante: os genes

Cada número que descreve a biologia do Ember é um gene: sua frequência cardíaca, a rapidez com que a pressão do sono sobe e baixa, a meia-vida de cada substância química, a força com que cada sentido empurra cada mostrador, como um corpo cansado ou com fome ajusta isso, a rapidez com que ele se habitua, quão ousado ele é, como o cérebro cresce. A primeira geração sorteia cada gene de uma *faixa da espécie*; um filho recebe uma mistura dos genes dos progenitores com mutação (uma gaussiana com 0,15 da largura da faixa, com probabilidade 0,1). Assim esses números podem evoluir em vez de serem ajustados à mão. São cerca de 200, em `ember/genes.py`.

Algumas coisas ainda são fixas, de propósito:

| Fixo | Por quê |
|---|---|
| As faixas da primeira geração da espécie | A evolução precisa de um ponto de partida; as faixas são de onde vêm os primeiros indivíduos, não o que eles são. |
| 60 s por dia do Ember, devagar até os 33 | A velocidade da simulação, para que uma vida caiba em algumas horas do seu tempo. |
| Portas, nomes de modelos, caminhos de arquivos, taxa de aprendizado base, épocas por lote, tamanho das respostas | Engenharia, não biologia. |
| O tamanho do cérebro recém-nascido | O ponto de partida do crescimento; como ele cresce é genético. |
| No máximo 24 respostas repetidas por noite, corte dos pesos em ±5, 8 candidatos ao explorar | Proteções para que uma execução não consiga derrubar um notebook. |
| Os rótulos `User:` / `Assistant:` | O formato que o progenitor e os dados de treino falam. |
| Tempos da interface (polling, um debounce de digitação de 400 ms, um cache de 30 s para a temperatura da GPU) | A interface, não o Ember. |

Ainda escritos à mão, e a discutir: o prompt de sistema do progenitor (`ember/tutor.py`) e o currículo por idade (`knowledge.py`, `curriculum.py`).

## Os sentidos: uma única camada de entrada

Toda entrada chega à química do mesmo jeito. Nada diz "uma mensagem aumenta a octopamina em 0,35". Um momento é descrito pelo que os órgãos dos sentidos relatam, e esses números passam por uma única camada de receptores.

| Característica | Sentido | O que mede |
|---|---|---|
| `touch` | tato | alguém escreveu para ele |
| `words` | tato | o quanto escreveram |
| `sweet` | paladar | conhecimento novo que não briga com o que ele acredita |
| `bitter` | paladar | conhecimento novo que contradiz o que os pesos teriam dito |
| `learning` | alimentação | o quanto uma refeição o deixou menos inseguro |
| `novelty` | surpresa | o quanto uma mensagem superou a surpresa habitual dele |
| `harsh` / `kind` | tom | como o progenitor percebeu o tom de uma mensagem |
| `warming` / `cooling` | temperatura | células de calor e de frio, a partir da temperatura real da CPU/GPU |
| `scent` | olfato | o quão familiar o rascunho que você está digitando cheira para o próprio modelo |
| `strange_song` / `familiar_song` | audição | um ritmo de digitação distante do ritmo do progenitor, ou próximo dele |
| `loud` | audição | palavras mais longas que o normal |
| `looming` | visão | muitos olhos pequenos disparando forte ao mesmo tempo: uma mudança brusca de assunto |
| `drift` | visão | o assunto se movendo devagar: algo para acompanhar |

Como a camada funciona:

1. **Conexões inatas.** Uma pequena matriz `W` (característica × mostrador). No nascimento, `W` são os genes do indivíduo (`w_<feature>_<dial>`), sorteados das faixas abaixo; um filho herda uma mistura das conexões dos progenitores com mutação.
2. **Estado do corpo.** A resposta é ajustada pelo corpo naquele momento: `exp(m_fatigue·fatigue + m_hunger·hunger + m_stress·stress)` por mostrador, sendo `m_*` também genes. Uma mosca cansada é mais difícil de despertar, a comida significa mais quando há fome, e uma mosca ansiosa recebe pior as más notícias.
3. **Habituação.** Uma característica que dispara fica mais fraca na vez seguinte (`habituation_rate`) e se recupera com o tempo (`habituation_recovery`).
4. **Sensibilização.** Depois de um momento ruim, todas as respostas ficam mais fortes por um tempo (`sensitisation_gain`, `sensitisation_half`).
5. **Plasticidade.** Como o aprendizado controlado pela dopamina nos corpos pedunculados de uma mosca: uma característica que apareceu pouco antes de um mostrador se mexer (um rastro de elegibilidade, `eligibility_half`) é conectada um pouco mais forte a esse mostrador (`plasticity`). Se as mensagens continuam sendo seguidas de um tom áspero, uma mensagem sozinha começa a deixá-lo inquieto.
6. **Reconexão durante o sono.** A cada noite, as conexões aprendidas voltam parte do caminho em direção às inatas (`rewiring_per_night`), para que um dia ruim não as reconecte para sempre.

Faixas das conexões inatas (primeira geração). Qualquer par não listado começa como uma ligação fraca em (−0,05; 0,05) que a evolução ou a experiência podem fortalecer:

| Característica | → dopamina | → octopamina | → inquietação |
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

Faixas de modulação pelo estado do corpo: cansaço → octopamina −1,0 a −0,2, fome → octopamina 0,1 a 0,6, estresse → octopamina 0 a 0,5, fome → dopamina 0,2 a 0,8, cansaço → dopamina −0,5 a 0, estresse → inquietação 0,2 a 0,8, cansaço → inquietação 0 a 0,5.

## A química: três mostradores

O estado de uma mosca dura mais que o evento que o causou: depois que uma sombra passa sobre ela, ela fica arisca por um tempo. Os mostradores do Ember fazem o mesmo. Um empurrão move um mostrador em direção a 1, e quanto mais alto ele já está, menos sobe (um empurrão negativo o amortece em direção a 0), e ele se dissipa com uma meia-vida que é um gene.

| Mostrador | Gene de meia-vida | O que o move | O que ele modula |
|---|---|---|---|
| **Dopamina** | `half_dopamine` 140 a 220 s | uma refeição que lhe ensinou algo (`learning`), notícias doces, gentileza, resfriamento, um cheiro familiar, uma deriva lenta | taxa de aprendizado (×(1 + dopamina)), o empenho com que pratica, alegria |
| **Octopamina** | `half_octopamine` 70 a 110 s | toque, palavras, novidade, cheiro, um canto estranho ou alto, aproximação; o aquecimento a reduz | frequência cardíaca, respostas mais vivas (temperatura de amostragem), segura o sono acima de `arousal_hold`, intensifica a parte do cérebro que cresceu (×(1 + `neuromod`·octopamina)), diminui a vontade de explorar |
| **Inquietação** | `half_unease` 240 a 360 s | novidade, um tom áspero, notícias amargas, aquecimento, um ritmo de digitação estranho, aproximação; gentileza, resfriamento e o ritmo do progenitor a reduzem | estresse, um coração mais acelerado, respostas mais vacilantes; um pico acima de `startle` o faz se assustar; diminui a vontade de explorar |

## O que o Ember está fazendo: a máquina de estados

Só uma atividade usa os pesos por vez. `ember/activity.py` é o único lugar que diz qual.

| Estado | O que acontece |
|---|---|
| `awake` | ocioso, esperando |
| `thinking` | respondendo a uma mensagem a partir dos pesos |
| `practising` | revisando por conta própria as lições da sua idade e os rastros do dia |
| `exploring` | indo um pouco além do que sabe: uma lição um pouco acima da sua idade, um pouco mais surpreendente que o normal, longe do que ele evita |
| `feeding` | com fome: fazendo a própria pergunta, aprendendo com a resposta do progenitor |
| `learning` | gravando nos pesos um fato que acabou de ouvir |
| `consolidating` | dormindo: medindo e fazendo o cérebro crescer, treinando os rastros do dia na ordem de limpeza |
| `pruning` | dormindo: cortando neurônios quietos |
| `sleeping` | descansando até a pressão do sono baixar |

```
awake ──► thinking | practising | exploring | feeding | learning ──► awake
awake ──► consolidating ──► pruning ──► sleeping ──► awake
any sleep state ──► awake   (woken, or morning)
```

Uma mensagem nunca corta um passo ao meio: ela deixa um chamado, a atividade em curso termina o passo em que está e então começa `thinking`. Um susto funciona do mesmo jeito. A interface também mostra alguns momentos que não são estados dos pesos: `listening` (há uma mensagem esperando), `orienting` (ele sentiu o cheiro de você digitando), `startled`, `understanding` (o progenitor está lendo) e `digesting`.

## Hipocampo e córtex: o que fica no disco

O que o Ember ouve em um dia vira um *rastro* no hipocampo, que vive apenas na RAM: nada de banco de dados, nada de arquivo. Um fato também é gravado nos pesos na hora, como uma primeira impressão forte. Durante o sono, cada rastro é treinado nos pesos (o córtex) junto com repetições: perguntas das lições da sua idade e perguntas que os próprios pesos inventam a partir de `User:`, respondidas pelos próprios pesos, mantendo-se a metade mais confiante. Depois, os rastros são liberados; a partir daí, o que o Ember sabe está apenas nos seus pesos. Se o processo morrer antes de ele dormir, os rastros daquele dia se perdem, como um dia sobre o qual nunca se dormiu. Isso é de propósito.

Detalhes dos rastros usados pelos sentidos: o quão doce e o quão amargo foi o sabor, quantas vezes foi ouvido, com que frequência foi usado hoje. Um fato amargo ouvido uma única vez pode ficar retido por mais uma noite (`bitter_doubt`) em vez de ser treinado na hora.

No disco, em `EMBER_HOME`:

| Arquivo | O quê | Por que é mantido |
|---|---|---|
| `dna_*.json` | os genes | quem ele é |
| `lineage.json` | hora de nascimento, progenitores, geração | a árvore genealógica |
| `current.json` | nome, níveis químicos, conexões e habituação dos sentidos, corpo (cansaço, fome, estresse), surpresa e sabor habituais, o ritmo de digitação aprendido | o estado do corpo, para que reiniciar não seja renascer |
| `brain_<id>/` | os pesos e o `neurons.json`: quais neurônios nasceram, cresceram ou foram podados, e a versão do cérebro | o córtex: tudo o que ele sabe |
| `life.log.jsonl`, diário | o que aconteceu | para você ler; o Ember nunca o lê para saber nada |

Nunca no disco: lições e rastros, marcas de evitação, o que o olho composto viu e o rascunho que você está digitando.

## Alimentação: perguntas que ele faz a si mesmo

Uma mosca não é alimentada por uma mão que sabe do que ela precisa; ela sai à procura. A fome é um impulso no corpo do Ember: cresce com o tempo e o esforço (`hunger_rate`, mais devagar durante o sono, conforme `sleep_metabolism`). Quanto mais fome tem, maior a chance de ele sair à procura (`hunger ** appetite`); uma pergunta respondida o sacia (`satiety`).

1. **Ele escolhe aquilo de que está menos seguro,** pela própria surpresa (a perda dos seus pesos) sobre os rastros do dia e as lições da sua idade. Algo que ele aprendeu a evitar atrai menos.
2. **Ele mesmo formula a pergunta.** Sem lista, sem modelo pronto: pega a palavra de que está menos seguro e deixa os próprios pesos continuarem a frase como uma pergunta, do jeito que ouviu perguntas serem feitas. As primeiras perguntas são estranhas; melhoram com a idade.
3. **O progenitor só responde,** em uma ou duas frases curtas e verdadeiras para uma criança daquela idade.
4. **A recompensa é medida, nunca dada.** Ele mede de novo a surpresa sobre aquele conceito. Se estiver mais seguro (por mais de `reward_margin`), o próprio ato de perguntar é reforçado e a dopamina sobe.

Uma recompensa vinda do progenitor ensinaria o Ember a agradar o progenitor. Medir o quanto ele ficou menos surpreso o ensina a ser curioso. A alimentação precisa do modelo progenitor; com `EMBER_TUTOR_MODEL=none`, ele só pratica e explora.

## Um cérebro que cresce: de V1 para V2

O cérebro de uma mosca-das-frutas é conectado principalmente pelos genes, e o aprendizado acontece nos corpos pedunculados, onde as ligações entre neurônios que disparam juntos ficam mais fortes. O cérebro recém-nascido do Ember é um pequeno transformer. Seus neurônios feed-forward (MLP) fazem o papel desses neurônios, e o cérebro ao nascer é o **V1, o núcleo de mosca**.

Toda noite, antes de os rastros serem treinados:

1. **Medir.** A atividade de cada neurônio MLP é lida durante as repetições da noite e nos rastros do dia. Neurônios quietos disparam bem abaixo da média da sua camada (`quiet_level`). *Lotação* = a fração que não está quieta × quão surpreendente foi o dia em comparação com quão surpreendentes as coisas novas costumam ser para ele.
2. **Podar.** Os mais quietos são cortados, no máximo `prune_share` de uma camada por noite. As camadas são cuidadas por ordem de uso, a mais usada primeiro; se acordar cedo, as menos usadas ficam como estão.
3. **Crescer.** Se a lotação estiver acima de `growth_threshold`, primeiro renascem as vagas podadas, depois cada camada ganha `growth_share` neurônios a mais, até `width_limit` vezes a largura que tinha ao nascer; depois disso, crescem novas camadas por cima (até `depth_limit`). Neurônios novos começam com pesos de saída zerados, então crescer não muda nada do que ele já diz. Cada crescimento é uma nova versão: **V2, V3...**
4. **Modulação.** A parte que cresceu é intensificada pela octopamina: um Ember agitado se apoia no que aprendeu mais tarde.

Na interface, a janela **Zihin** (Ember Info) tem uma aba **Sinek beyni** (cérebro de mosca) que desenha cada neurônio por camada: o núcleo inato em âmbar, os neurônios que cresceram em magenta, cada um acendendo ao disparar enquanto o Ember responde, os podados vazados, e onde as lições mais recentes foram parar. A lotação, a poda, o crescimento e a ordem de limpeza da última noite aparecem listados ao lado.

## Arquitetura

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

## A interface espacial

`docker compose up --build` e depois abra <http://localhost:3000>.

- O Ember flutua no meio de um campo de estrelas: seu rosto de nebulosa de DNA dentro de uma nuvem de partículas colorida pelo genoma e pelo humor. A nuvem mostra o que ele está fazendo: um redemoinho rápido ao **pensar**, partículas fluindo para dentro ao **aprender**, faíscas errantes ao **explorar**, um tremor ao **se assustar**, ondas lentas de sonho ao **consolidar**, partículas sumindo ao **podar**, uma respiração fraca ao **dormir**.
- O anel ao redor dele é a pressão do sono; o sol/a lua que orbita em volta é o relógio interno.
- À direita há uma única caixa de prompt. Não há visualização de conversa nem histórico: cada prompt é todo o contexto, então tudo o que o Ember sabe tem de estar nos seus pesos. Enquanto você digita, ele sente o cheiro do rascunho e ouve o seu ritmo; o rascunho não é armazenado.
- À esquerda: suas substâncias químicas, temperatura, fome, cheiro e ritmo, as facetas do olho composto, a vontade de explorar e aquilo de que ele se mantém longe, além de uma pequena visualização ao vivo do cérebro.
- **Zihin** (Ember Info) abre a mente dele: o mapa de conceitos (palavras posicionadas pelos próprios vetores) e o cérebro de mosca (cada neurônio, ao vivo). Clicar no pequeno cérebro à esquerda abre diretamente o cérebro de mosca.

**O que esperar.** No começo, um cérebro recém-nascido aprende devagar e de cor: responde o que lhe foi ensinado, mas, além disso, suas frases são vacilantes. Ele melhora com execuções mais longas, e muito mais rápido em uma GPU. Um modelo base pré-treinado (`EMBER_BASE_MODEL=HuggingFaceTB/SmolLM2-135M`) fala melhor desde o início, mas não nasce do zero e não cresce.

## Início rápido

### Docker (recomendado)

```bash
docker compose up --build -d         # Ember + a interface espacial em http://localhost:3000
docker compose logs -f ember         # acompanhar o Ember: pensamento, respostas, aprendizado, sono, poda
docker compose logs -f api           # as requisições HTTP, se você precisar delas
docker compose --profile headless up ember-headless   # só o ciclo de vida, sem API
docker compose run --rm ember face -o /data/face.png   # desenhar um rosto
```

São três contêineres. `ember` é o próprio Ember: o ciclo de vida, o sono, o modelo de linguagem e o modelo progenitor. O log dele é o diário do próprio Ember, uma linha para cada coisa que acontece com ele, por exemplo:

```
19:12:04  [08:40] bir mesaj duydu (14 karakter)
19:12:05  [08:40] düşünce: … | cevap: Babamın adı Hamza.
19:12:09  [08:41] anladı: 1 bilgi, 2 ders
19:12:15  [08:41] öğrendi: 2 ders ağırlıklara işlendi, kayıp 0.412
19:31:40  [22:05] uykuya daldı, uyku baskısı 0.602
```

`api` é a camada HTTP: a interface web conversa com ela e ela repassa tudo ao Ember, então os logs de requisições ficam ali. `web` é a interface espacial.

A primeira inicialização baixa o modelo progenitor (cerca de 1 GB) para o volume de dados; o cérebro recém-nascido é construído localmente. Em uma CPU, o progenitor leva alguns segundos por mensagem; uma GPU o deixa muito mais rápido, assim como o próprio treinamento do Ember.

GUI no Linux (X11):

```bash
xhost +local:
docker compose --profile gui up --build ember-gui
```

Build para GPU: `docker build --build-arg TORCH_INDEX=https://download.pytorch.org/whl/cu121 -t ember .`
Com o modelo de linguagem: `--build-arg WITH_LLM=1`.

### Local (Python 3.10+)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-llm.txt pytest httpx
python -m ember serve                # Ember e sua API em :8000, diário no terminal (depois: cd web && npm install && npm run dev)
python -m ember gui                  # abre a janela com o rosto de um recém-nascido
python -m ember face -o face.png     # rosto sem janela
python -m ember run --beats 20 --fast  # só o ciclo de vida
pytest -q
```

### Configuração

| Variável | Padrão | Significado |
|---|---|---|
| `EMBER_MODE` | `dev` | `dev` mantém a semente de DNA, `life` a descarta |
| `EMBER_SECONDS_PER_DAY` | `60` | segundos reais por dia do Ember enquanto é jovem (`EMBER_SECONDS_PER_YEAR` ainda funciona e tem prioridade) |
| `EMBER_PRIME_AGE` | `33` | idade a partir da qual o tempo acelera |
| `EMBER_TIME_ACCEL` | `0.1` | velocidade = 1 + accel x (idade - idade de auge): x2 aos 43, x3 aos 53 |
| `EMBER_MAX_TIME_SPEED` | `10` | limite de quão rápido o tempo pode correr |
| `EMBER_LEARN_EPOCHS` / `EMBER_LEARN_LR` | `6` / `1e-3` | treinamento por lote de lições |
| `EMBER_BASE_MODEL` | `newborn` | `newborn` constrói um cérebro do zero; ou qualquer LM causal do Hugging Face, por exemplo `HuggingFaceTB/SmolLM2-135M` |
| `EMBER_BRAIN_SIZE` | `tiny` | tamanho do cérebro recém-nascido: `tiny` (~4M), `small`, `medium` |
| `EMBER_TUTOR_MODEL` | `Qwen/Qwen2.5-0.5B-Instruct` | o modelo progenitor que lê as suas mensagens (por exemplo `HuggingFaceTB/SmolLM2-360M-Instruct`); `none` o desativa |
| `EMBER_CORPUS` | vazio | uma pasta de arquivos `.txt` acrescentada às leituras do recém-nascido |
| `EMBER_KNOWLEDGE` | vazio | uma pasta de lições `.jsonl`, uma por linha: `{"age": 7, "q": "...", "a": "...", "think": "..."}` (`think` opcional) |
| `EMBER_IDLE_LEARNING` | `1` | praticar o currículo enquanto está acordado e ocioso |
| `EMBER_HOME` | `./ember_home` | DNA, cérebro, linhagem, logs |
| `EMBER_MODEL_URL` | `http://127.0.0.1:8100` | onde o gateway da API encontra o Ember (`http://ember:8000` no Docker) |

## Roteiro

- [x] Ciclo de vida, batimento cardíaco, cansaço, sono de dois processos, humor
- [x] DNA a partir do jitter da CPU, modos dev/life, arquivo de linhagem, rosto de nebulosa
- [x] Interface espacial (Next.js + Three.js), prompt, interrupção, sem histórico
- [x] Cérebro nascido do zero, modelo progenitor que transforma mensagens em lições
- [x] Fome e alimentação com perguntas criadas por ele mesmo e uma recompensa medida
- [x] Memória de curto prazo na RAM, consolidada nos pesos durante o sono
- [x] Cada número biológico é um gene
- [x] Sentidos: tato, paladar, olfato, audição, temperatura, olho composto; uma única camada de entrada aprendida
- [x] Fuga e evitação, exploração, ordem de limpeza
- [x] Um cérebro que cresce durante o sono (de V1 para V2 para V3), visível ao vivo
- [ ] Reprodução e herança: **ainda não decidido**
- [ ] Comportamentos da mosca ainda sem equivalente (veja a lista acima)
- [ ] Um professor escolhido pelos genes em vez de um prompt fixo de progenitor (a discutir)
- [ ] Currículo e corpora mais longos e mais ricos

## Contribuindo

Ideias, issues e pull requests são bem-vindos. Mantenha tudo pequeno, local e isolado: o Ember deve sempre rodar em um notebook e nunca tocar a máquina hospedeira. E mantenha a regra: nenhum número biológico no código, só genes.

## Licença

[MIT](../../LICENSE)
