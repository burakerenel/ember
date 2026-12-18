# Ember

**작은 로컬 모델로 이루어진 오픈 소스 디지털 생명.**

[English](../../README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · [中文](README.zh.md) · [Русский](README.ru.md) · [Español](README.es.md) · [Français](README.fr.md) · [日本語](README.ja.md) · [العربية](README.ar.md) · [Português](README.pt.md) · [हिन्दी](README.hi.md) · [한국어](README.ko.md)

> 이 문서는 번역본입니다. 기준 문서는 영어 README입니다.

![다섯 개의 Ember 개체: DNA마다 다른 성운 얼굴을 그린다. 마지막 개체는 갓 태어나 아직 흐릿하다.](../faces.png)

Ember는 하나의 실험입니다. 작은 언어 모델을 한 번 학습시키고 끝내는 대신 *살게* 한다면 어떨까요? 고유한 DNA를 갖고 태어나 해마다 자라고, 잠을 자고, 중요한 것은 기억하고 중요하지 않은 것은 잊고, 시험을 통과해야 다음 단계로 나아가며, 죽을 때는 다음 세대에게 본능을 남깁니다.

모든 것은 로컬의 Docker 안에서, 평범한 하드웨어(4 GB GPU, Intel CPU, Apple M 시리즈 노트북)로 실행됩니다. 호스트에는 아무것도 건드리지 않습니다.

> 상태: **v0.1, 실행 가능한 뼈대.** 생명 루프, 몸, 기억, 샌드박스, DNA, 가계도, 성운 얼굴이 지금 동작합니다. 다음 단계는 언어 모델을 루프에 연결하는 것입니다.

## 1분 만에 보는 아이디어

| 개념 | Ember의 방식 |
|---|---|
| **고정된 뇌** | 절대 커지지 않는 작은 기본 모델. 기본값은 SmolLM2-135M이라서 Ember는 "바보로 태어나" 배워야 합니다. 환경 변수 하나로 다른 모델(예: 약 2B)로 바꿀 수 있습니다. |
| **나이** | 시간은 설정 가능한 배율로 흐릅니다(기본: 1년 = 60초). 나이마다 커리큘럼 단계가 있습니다. |
| **시험** | 생일마다 단계 시험을 봅니다. 통과하면 다음 단계가 열리고, 떨어지면 그 해를 반복합니다. |
| **심장 박동** | 루프의 클럭 신호. 스트레스를 받으면 빨라지고 잠들면 느려집니다. |
| **피로** | 실제 실행 신호에서 계산합니다: CPU 부하, 메모리 압박, 온도. 일과 실패가 피로를 쌓습니다. |
| **수면** | 항상성: 충분히 피곤하면 잠들고, 충분히 쉬면 깨어납니다. |
| **기억** | 깨어 있는 동안 외부 저장소에 즉시 기록합니다. 중요도 = 놀람(예측 오차) + 결과(종료 코드) + 반복 + 목표 관련성. |
| **꿈** | 잠자는 동안 중요한 기억은 작은 LoRA 어댑터에 굳어지고, 잘 쓰이지 않는 중요하지 않은 기억은 정리됩니다. |
| **도서관** | 지식은 뇌 바깥(RAG)에 있습니다. 모를 때는 공개 자료를 책처럼 읽습니다. |
| **첫 번째 기술** | 터미널 에이전트: 샌드박스에서 명령을 실행하고 종료 코드와 검증 명령에서 자동으로 피드백을 받습니다(Apache 설치 후 `curl`로 확인). |
| **DNA** | 태어날 때 CPU 타이밍 지터와 출생 시각에서 얻은 시드. 기질과 외모를 정합니다. |
| **두 가지 모드** | `dev`는 시드를 기록해 삶을 재현할 수 있습니다. `life`는 시드를 버려 모든 개체가 다시 만들 수 없게 됩니다. |
| **유전** | 죽은 개체는 LoRA를 *본능*으로 물려주며, 기억은 절대 물려주지 않습니다. |
| **결혼** | 두 개체(서로 다른 두 기계에서도 P2P로)가 시드 기반 돌연변이와 함께 LoRA 가중치를 합칠 수 있습니다. |
| **가계도** | 가계도 파일: 출생 시각, 부모, 세대, 시험 결과. 시험이 선택의 기준입니다. |
| **아기의 감각** | 어린 개체는 흐리고 옅게 봅니다. 나이가 들수록 시야가 선명해집니다(얼굴에서도 보입니다). |
| **호기심** | 기질에 따라 스스로에게 질문을 던질 수 있습니다. |

## 성운 얼굴

Ember를 열 때마다 새 개체가 태어나고, GUI가 그 얼굴을 보여 줍니다. DNA에서 결정적으로 그려지는 성운입니다. 색, 구름 모양, 눈 사이 거리, 빛, 표정은 모두 유전체와 기질에서 나옵니다. 사교적인 개체는 웃고, 신중한 개체는 입을 일자로 다뭅니다. 같은 DNA면 같은 얼굴, 다른 DNA면 다른 얼굴입니다. 갓난 개체의 얼굴은 흐리고 옅으며 자랄수록 또렷해집니다.

## 아키텍처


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


깨어 있을 때의 한 박동: 현재 단계에서 과제를 고르고, 결과를 **예측**하고, 샌드박스에서 **실행**하고, **놀람**을 측정하고, 기억을 **기록**하고, 조금 **배웁니다**. 잠들었을 때의 한 박동: 중요한 기억을 LoRA 어댑터에 **굳히고**, 나머지는 **정리**합니다.

## 빠른 시작

### Docker

권장: 명령은 컨테이너 안에 머뭅니다. GPU: `--build-arg TORCH_INDEX=https://download.pytorch.org/whl/cu121`. 언어 모델 포함: `--build-arg WITH_LLM=1`.


```bash
docker compose up --build
docker compose run --rm ember face -o /data/face.png
xhost +local: && docker compose --profile gui up --build ember-gui
```


### 로컬 (Python 3.10+)


```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt pytest
python -m ember gui
python -m ember face -o face.png
python -m ember run --beats 20 --fast
pytest -q
```


Docker 밖에서는 `EMBER_ALLOW_EXEC=1`을 설정하지 않는 한 샌드박스가 **드라이런** 모드로 남습니다. 이 설정은 버려도 되는 VM이나 컨테이너에서만 하세요.

### 설정

| 변수 | 기본값 | 의미 |
|---|---|---|
| `EMBER_MODE` | `dev` | `dev`는 DNA 시드를 보관, `life`는 폐기 |
| `EMBER_SECONDS_PER_YEAR` | `60` | 삶의 1년에 해당하는 실제 초 |
| `EMBER_BASE_MODEL` | `HuggingFaceTB/SmolLM2-135M` | 임의의 Hugging Face 언어 모델 |
| `EMBER_HOME` | `./ember_home` | DNA, 기억, 가계도, 로그 |
| `EMBER_ALLOW_EXEC` | `0 / 1 (Docker)` | 샌드박스 명령을 실제로 실행 |

## 로드맵

- [x] 생명 루프, 심장 박동, 피로, 수면과 각성
- [x] 중요도 점수와 정리가 있는 기억
- [x] 종료 코드와 검증 피드백이 있는 샌드박스
- [x] CPU 지터 기반 DNA, dev/life 모드, 가계도 파일
- [x] LoRA 통합, 본능, 결혼
- [x] DNA 성운 얼굴, GUI
- [ ] SmolLM2-135M을 루프에 넣기: 명령을 제안하고 PEFT LoRA가 잠자며 학습
- [ ] RAG 도서관과 모를 때 공개 자료 "읽기"
- [ ] 기계 간 P2P 결혼
- [ ] 호기심: 스스로 만든 질문
- [ ] 실제 입력을 위한 아기의 감각
- [ ] 더 많은 단계와 더 어려운 시험

## 기여하기

아이디어, 이슈, 풀 리퀘스트를 환영합니다. 작고, 로컬이고, 격리된 상태로 유지해 주세요. Ember는 언제나 노트북에서 돌아가야 하며 호스트를 절대 건드리면 안 됩니다.

## 라이선스

[MIT](../../LICENSE)
