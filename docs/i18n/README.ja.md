# Ember

**小さなローカルモデルでできた、オープンソースのデジタル生命。**

[English](../../README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · [中文](README.zh.md) · [Русский](README.ru.md) · [Español](README.es.md) · [Français](README.fr.md) · [日本語](README.ja.md) · [العربية](README.ar.md) · [Português](README.pt.md) · [हिन्दी](README.hi.md) · [한국어](README.ko.md)

> これは翻訳です。正本は英語の README です。

![5 体の Ember 個体。DNA ごとに違う星雲の顔が描かれる。最後の 1 体は生まれたばかりで、まだぼやけている。](../faces.png)

Ember は実験です。小さな言語モデルを一度だけ学習させるのではなく、*生きさせ*たらどうなるでしょう。唯一無二の DNA を持って生まれ、一年ずつ成長し、眠り、大事なことを覚え、どうでもいいことを忘れ、試験に合格して次へ進み、死ぬときには次の世代に本能を残します。

すべてはローカルの Docker 内で、控えめなハードウェア（4 GB の GPU、Intel CPU、Apple M シリーズのノート PC）で動きます。ホストには一切触れません。

> 状態：**v0.1、動く骨組み。** 生命ループ、身体、記憶、サンドボックス、DNA、家系、星雲の顔はすでに動作します。次の目標は言語モデルをループにつなぐことです。

## 1 分でわかる考え方

| 概念 | Ember での実現方法 |
|---|---|
| **固定された脳** | 決して大きくならない小さなベースモデル。既定は SmolLM2-135M なので、Ember は「おバカに生まれ」、学ばなければなりません。環境変数ひとつで別のモデル（例：約 2B）に差し替えられます。 |
| **年齢** | 時間は設定可能な尺度で流れます（既定：1 年 = 60 秒）。年齢ごとにカリキュラムの段階があります。 |
| **試験** | 誕生日ごとに段階の試験があります。合格すれば次の段階へ、不合格ならその年をやり直します。 |
| **心拍** | ループのクロック信号。ストレスで速く、睡眠中は遅くなります。 |
| **疲労** | 実際の実行時シグナル（CPU 負荷、メモリ圧迫、温度）から求めます。作業や失敗で疲れます。 |
| **睡眠** | 恒常性：十分疲れたら眠り、十分休んだら目覚めます。 |
| **記憶** | 起きている間は外部ストアに即座に書き込みます。重要度 = 驚き（予測誤差）+ 結果（終了コード）+ 繰り返し + 目標との関連。 |
| **夢** | 睡眠中、重要な記憶は小さな LoRA アダプタに統合され、あまり使われない重要でない記憶は刈り込まれます。 |
| **図書館** | 知識は脳の外（RAG）にあります。知らないときは、オープンな情報源を本のように読みます。 |
| **最初のスキル** | ターミナルエージェント。サンドボックスでコマンドを実行し、終了コードと検証コマンドから自動でフィードバックを得ます（Apache をインストールし、`curl` で確認）。 |
| **DNA** | 誕生時に CPU のタイミングのゆらぎと誕生時刻から集めたシード。気質と外見を決めます。 |
| **2 つのモード** | `dev` はシードを記録し、一生を再生できます。`life` はシードを捨て、どの個体も二度と再現できません。 |
| **遺伝** | 死んだ個体は LoRA を*本能*として受け渡します。記憶は決して受け渡しません。 |
| **結婚** | 2 体の個体（別々のマシン上でも P2P で）が、シードに基づく突然変異を加えて LoRA の重みを統合できます。 |
| **家系** | 家系図ファイル：誕生時刻、両親、世代、試験結果。試験が選択の基準になります。 |
| **乳児の感覚** | 幼い個体はぼやけた淡い像を見ます。視覚は年齢とともに鮮明になります（顔にも表れます）。 |
| **好奇心** | 気質に動かされて、自分自身に問いを投げかけられます。 |

## 星雲の顔

Ember を開くたびに新しい個体が生まれ、GUI がその顔を表示します。DNA から決定的に描かれる星雲です。色、雲の形、目の間隔、輝き、表情はゲノムと気質から決まります。社交的な個体は笑い、慎重な個体はまっすぐな口元のまま。同じ DNA なら同じ顔、違う DNA なら違う顔。新生児の顔はぼやけて淡く、成長とともにはっきりしていきます。

## アーキテクチャ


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


起きているときの 1 拍：現在の段階からタスクを選び、結果を**予測**し、サンドボックスで**実行**し、**驚き**を測り、記憶を**書き込み**、少し**学ぶ**。眠っているときの 1 拍：重要な記憶を LoRA アダプタに**統合**し、残りを**刈り込む**。

## クイックスタート

### Docker

推奨：コマンドはコンテナ内にとどまります。GPU：`--build-arg TORCH_INDEX=https://download.pytorch.org/whl/cu121`。言語モデル込み：`--build-arg WITH_LLM=1`。


```bash
docker compose up --build
docker compose run --rm ember face -o /data/face.png
xhost +local: && docker compose --profile gui up --build ember-gui
```


### ローカル（Python 3.10+）


```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt pytest
python -m ember gui
python -m ember face -o face.png
python -m ember run --beats 20 --fast
pytest -q
```


Docker の外では、`EMBER_ALLOW_EXEC=1` を設定しない限りサンドボックスは**ドライラン**モードのままです。設定するのは使い捨ての VM かコンテナの中だけにしてください。

### 設定

| 変数 | 既定値 | 意味 |
|---|---|---|
| `EMBER_MODE` | `dev` | `dev` は DNA シードを保持、`life` は破棄 |
| `EMBER_SECONDS_PER_YEAR` | `60` | 生涯 1 年あたりの実時間（秒） |
| `EMBER_BASE_MODEL` | `HuggingFaceTB/SmolLM2-135M` | 任意の Hugging Face 言語モデル |
| `EMBER_HOME` | `./ember_home` | DNA、記憶、家系、ログ |
| `EMBER_ALLOW_EXEC` | `0 / 1 (Docker)` | サンドボックスのコマンドを実際に実行する |

## ロードマップ

- [x] 生命ループ、心拍、疲労、睡眠と覚醒
- [x] 重要度スコアと刈り込みつきの記憶
- [x] 終了コードと検証のフィードバックつきサンドボックス
- [x] CPU のゆらぎからの DNA、dev/life モード、家系ファイル
- [x] LoRA への統合、本能、結婚
- [x] DNA の星雲の顔、GUI
- [ ] SmolLM2-135M をループに入れる：コマンドを提案し、PEFT LoRA が睡眠中に学ぶ
- [ ] RAG 図書館と、知らないときのオープンな情報源の「読書」
- [ ] マシン間の P2P 結婚
- [ ] 好奇心：自分で生み出す問い
- [ ] 実際の入力に対する乳児の感覚
- [ ] より多くの段階とより難しい試験

## コントリビュート

アイデア、issue、プルリクエストを歓迎します。小さく、ローカルで、閉じたままに。Ember は常にノート PC で動き、ホストには決して触れないべきです。

## ライセンス

[MIT](../../LICENSE)
