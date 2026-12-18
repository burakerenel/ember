# Ember

**Uma vida digital de código aberto feita de pequenos modelos locais.**

[English](../../README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · [中文](README.zh.md) · [Русский](README.ru.md) · [Español](README.es.md) · [Français](README.fr.md) · [日本語](README.ja.md) · [العربية](README.ar.md) · [Português](README.pt.md) · [हिन्दी](README.hi.md) · [한국어](README.ko.md)

> Esta é uma tradução. O texto de referência é o README em inglês.

![Cinco indivíduos do Ember: cada DNA desenha um rosto de nebulosa diferente. O último é um recém-nascido, ainda embaçado.](../faces.png)

O Ember é um experimento: e se um pequeno modelo de linguagem não fosse apenas treinado uma vez, mas *vivesse*? Ele nasce com um DNA único, cresce ano após ano, dorme, lembra o que importa, esquece o que não importa, passa em provas para avançar e, ao morrer, deixa um instinto para a próxima geração.

Tudo roda localmente, dentro do Docker, em hardware modesto (uma GPU de 4 GB, uma CPU Intel ou um notebook Apple da série M). Nada toca o sistema hospedeiro.

> Status: **v0.1, um esqueleto que funciona.** O ciclo de vida, o corpo, a memória, o sandbox, o DNA, a linhagem e o rosto de nebulosa já funcionam. O próximo passo é ligar o modelo de linguagem ao ciclo.

## A ideia em um minuto

| Conceito | Como o Ember faz |
|---|---|
| **Cérebro fixo** | Um pequeno modelo base que nunca cresce. Padrão: SmolLM2-135M, então o Ember "nasce bobo" e precisa aprender. Dá para trocar por qualquer modelo (por exemplo, ~2B) com uma variável de ambiente. |
| **Idade** | O tempo corre numa escala configurável (padrão: 1 ano = 60 s). Cada idade tem uma etapa do currículo. |
| **Provas** | A cada aniversário acontece a prova da etapa. Se passar, a próxima etapa é liberada; se não, repete o ano. |
| **Batimento** | O sinal de relógio do ciclo. Mais rápido sob estresse, mais lento dormindo. |
| **Cansaço** | Vem de sinais reais de execução: carga da CPU, pressão de memória, temperatura. Trabalho e falhas cansam. |
| **Sono** | Homeostase: cansado o bastante, dorme; descansado o bastante, acorda. |
| **Memória** | Acordado, grava na hora em um armazenamento externo. Importância = surpresa (erro de previsão) + resultado (códigos de saída) + repetição + relação com o objetivo. |
| **Sonhos** | Dormindo, as memórias importantes são consolidadas em um pequeno adaptador LoRA; as pouco usadas e sem importância são podadas. |
| **Biblioteca** | O conhecimento fica fora do cérebro (RAG). Quando não sabe, lê fontes abertas como um livro. |
| **Primeira habilidade** | Um agente de terminal: roda comandos num sandbox e recebe retorno automático dos códigos de saída e de comandos de verificação (instalar o Apache e depois testar com `curl`). |
| **DNA** | Uma semente colhida no nascimento a partir do jitter de tempo da CPU e do horário de nascimento. Define temperamento e aparência. |
| **Dois modos** | `dev` guarda a semente para repetir uma vida. `life` descarta a semente, e cada indivíduo fica irrepetível. |
| **Herança** | Um indivíduo morto passa adiante sua LoRA como *instinto*, nunca suas memórias. |
| **Casamento** | Dois indivíduos (mesmo em duas máquinas, via P2P) podem fundir seus pesos LoRA com uma mutação baseada na semente. |
| **Linhagem** | Um arquivo de árvore genealógica: horário de nascimento, pais, geração, resultados das provas. As provas são o sinal de seleção. |
| **Sentidos de bebê** | Indivíduos jovens enxergam embaçado e pálido. A visão fica nítida com a idade (também aparece no rosto). |
| **Curiosidade** | Movido pelo temperamento, pode fazer perguntas a si mesmo. |

## O rosto de nebulosa

Cada vez que você abre o Ember, nasce um novo indivíduo e a GUI mostra o rosto dele: uma nebulosa desenhada de forma determinística a partir do DNA. Cores, forma da nuvem, distância entre os olhos, brilho e expressão vêm do genoma e do temperamento. Um indivíduo sociável sorri; um cauteloso mantém uma linha reta. Mesmo DNA, mesmo rosto; DNA diferente, rosto diferente. O rosto de um recém-nascido é embaçado e pálido e fica nítido conforme cresce.

## Arquitetura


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


Um batimento acordado: escolher uma tarefa da etapa atual, **prever** o resultado, **executá-la** no sandbox, medir a **surpresa**, **gravar** a memória, **aprender** um pouco. Um batimento dormindo: **consolidar** as memórias importantes no adaptador LoRA e **podar** o resto.

## Início rápido

### Docker

Recomendado: os comandos ficam dentro do contêiner. GPU: `--build-arg TORCH_INDEX=https://download.pytorch.org/whl/cu121`. Com o modelo de linguagem: `--build-arg WITH_LLM=1`.


```bash
docker compose up --build
docker compose run --rm ember face -o /data/face.png
xhost +local: && docker compose --profile gui up --build ember-gui
```


### Local (Python 3.10+)


```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt pytest
python -m ember gui
python -m ember face -o face.png
python -m ember run --beats 20 --fast
pytest -q
```


Fora do Docker, o sandbox fica em modo **simulação (dry-run)**, a menos que você defina `EMBER_ALLOW_EXEC=1`. Faça isso só numa VM ou contêiner descartável.

### Configuração

| Variável | Padrão | Significado |
|---|---|---|
| `EMBER_MODE` | `dev` | `dev` guarda a semente do DNA, `life` descarta |
| `EMBER_SECONDS_PER_YEAR` | `60` | segundos reais por ano de vida |
| `EMBER_BASE_MODEL` | `HuggingFaceTB/SmolLM2-135M` | qualquer modelo de linguagem do Hugging Face |
| `EMBER_HOME` | `./ember_home` | DNA, memória, linhagem, logs |
| `EMBER_ALLOW_EXEC` | `0 / 1 (Docker)` | executar de verdade os comandos do sandbox |

## Roteiro

- [x] Ciclo de vida, batimento, cansaço, sono e vigília
- [x] Memória com pontuação de importância e poda
- [x] Sandbox com retorno de códigos de saída e verificação
- [x] DNA a partir do jitter da CPU, modos dev/life, arquivo de linhagem
- [x] Consolidação LoRA, instinto e casamento
- [x] Rosto de nebulosa a partir do DNA, GUI
- [ ] Colocar o SmolLM2-135M no ciclo: ele propõe comandos e a PEFT LoRA aprende dormindo
- [ ] Biblioteca RAG e "leitura" de fontes abertas quando não sabe
- [ ] Casamento P2P entre máquinas
- [ ] Curiosidade: perguntas próprias
- [ ] Sentidos de bebê para entradas reais
- [ ] Mais etapas e provas mais difíceis

## Contribuir

Ideias, issues e pull requests são bem-vindos. Mantenha pequeno, local e isolado: o Ember deve sempre rodar num notebook e nunca tocar o sistema hospedeiro.

## Licença

[MIT](../../LICENSE)
