# Ember

**由小型本地模型构成的开源数字生命。**

[English](../../README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · [中文](README.zh.md) · [Русский](README.ru.md) · [Español](README.es.md) · [Français](README.fr.md) · [日本語](README.ja.md) · [العربية](README.ar.md) · [Português](README.pt.md) · [हिन्दी](README.hi.md) · [한국어](README.ko.md)

> 本文为译文，以英文 README 为准。

![五个 Ember 个体：每份 DNA 都画出不同的星云面孔。最后一个是新生儿，仍然模糊。](../faces.png)

Ember 是一个实验：如果一个小型语言模型不只是被训练一次，而是真正地*生活*，会怎样？它带着独一无二的 DNA 出生，一年年长大，睡觉，记住重要的事，忘掉不重要的事，通过考试才能进入下一阶段，死去时把一种本能留给下一代。

一切都在本地的 Docker 中运行，只需普通硬件（4 GB 显卡、Intel CPU 或 Apple M 系列笔记本），绝不触碰宿主机。

> 状态：**v0.1，可运行的骨架。** 生命循环、身体、记忆、沙箱、DNA、族谱和星云面孔现在都能工作。下一步是把语言模型接入循环。

## 一分钟了解理念

| 概念 | Ember 的实现方式 |
|---|---|
| **固定的大脑** | 一个永不增长的小型基础模型。默认：SmolLM2-135M，所以 Ember "生来笨拙"，必须学习。可用一个环境变量换成任何模型（例如约 2B）。 |
| **年龄** | 时间按可调比例流逝（默认 1 年 = 60 秒）。每个年龄对应一个课程阶段。 |
| **考试** | 每个生日都会进行阶段考试。通过则解锁下一阶段，未通过则重读一年。 |
| **心跳** | 循环的时钟信号。紧张时加快，睡眠时减慢。 |
| **疲劳** | 来自真实运行信号：CPU 负载、内存压力、温度。工作和失败都会使它疲劳。 |
| **睡眠** | 体内平衡：足够累就入睡，休息够了就醒来。 |
| **记忆** | 清醒时立即写入外部存储。重要性 = 惊讶（预测误差）+ 结果（退出码）+ 重复 + 与目标的相关性。 |
| **梦** | 睡眠中，重要记忆被巩固进一个小型 LoRA 适配器；很少使用、不重要的记忆被修剪。 |
| **图书馆** | 知识存放在大脑之外（RAG）。不知道时，它会像读书一样阅读开放资源。 |
| **第一项技能** | 终端代理：在沙箱中运行命令，并从退出码和验证命令获得自动反馈（安装 Apache，再用 `curl` 验证）。 |
| **DNA** | 出生时从 CPU 计时抖动和出生时间采集的种子，决定性情与外貌。 |
| **两种模式** | `dev` 保存种子，生命可以重放；`life` 丢弃种子，每个个体都不可复制。 |
| **遗传** | 死去的个体把它的 LoRA 作为*本能*传下去，记忆则从不传递。 |
| **婚姻** | 两个个体（甚至在两台机器上，P2P）可以合并 LoRA 权重，并加入基于种子的变异。 |
| **族谱** | 一个家谱文件：出生时间、父母、世代、考试成绩。考试就是选择信号。 |
| **婴儿感官** | 年幼的个体看到的是模糊、苍白的图像，视力随年龄变清晰（面孔上也能看到）。 |
| **好奇心** | 在性情驱动下，它可以向自己提问。 |

## 星云面孔

每次打开 Ember，都会诞生一个新个体，GUI 会显示它的面孔：一团由 DNA 确定性生成的星云。颜色、云的形状、眼距、光晕和表情都来自基因组和性情。外向的个体会微笑，谨慎的个体则保持一条直线。相同 DNA 得到相同面孔，不同 DNA 得到不同面孔。新生儿的面孔模糊苍白，随成长变得清晰。

## 架构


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


清醒时的一次心跳：从当前阶段选一个任务，**预测**结果，在沙箱中**运行**，测量**惊讶**，**写入**记忆，**学习**一点。睡眠时的一次心跳：把重要记忆**巩固**进 LoRA 适配器，**修剪**其余部分。

## 快速开始

### Docker

推荐方式：命令留在容器内。GPU：`--build-arg TORCH_INDEX=https://download.pytorch.org/whl/cu121`。包含语言模型：`--build-arg WITH_LLM=1`。


```bash
docker compose up --build
docker compose run --rm ember face -o /data/face.png
xhost +local: && docker compose --profile gui up --build ember-gui
```


### 本地（Python 3.10+）


```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt pytest
python -m ember gui
python -m ember face -o face.png
python -m ember run --beats 20 --fast
pytest -q
```


在 Docker 之外，除非设置 `EMBER_ALLOW_EXEC=1`，沙箱保持**演练（dry-run）**模式。只在可丢弃的虚拟机或容器中这样做。

### 配置

| 变量 | 默认值 | 含义 |
|---|---|---|
| `EMBER_MODE` | `dev` | `dev` 保留 DNA 种子，`life` 丢弃 |
| `EMBER_SECONDS_PER_YEAR` | `60` | 每一岁对应的真实秒数 |
| `EMBER_BASE_MODEL` | `HuggingFaceTB/SmolLM2-135M` | 任意 Hugging Face 语言模型 |
| `EMBER_HOME` | `./ember_home` | DNA、记忆、族谱、日志 |
| `EMBER_ALLOW_EXEC` | `0 / 1 (Docker)` | 真正执行沙箱命令 |

## 路线图

- [x] 生命循环、心跳、疲劳、睡眠/清醒
- [x] 带重要性评分与修剪的记忆
- [x] 带退出码与验证反馈的沙箱
- [x] 来自 CPU 抖动的 DNA、dev/life 模式、族谱文件
- [x] LoRA 巩固、本能与婚姻
- [x] DNA 星云面孔、GUI
- [ ] 把 SmolLM2-135M 接入循环：由它提出命令，PEFT LoRA 在睡眠中学习
- [ ] RAG 图书馆，不知道时"阅读"开放资源
- [ ] 机器之间的 P2P 婚姻
- [ ] 好奇心：自己生成的问题
- [ ] 面向真实输入的婴儿感官
- [ ] 更多课程阶段和更难的考试

## 参与贡献

欢迎提出想法、issue 和 pull request。请保持小巧、本地、隔离：Ember 应始终能在笔记本上运行，且绝不触碰宿主机。

## 许可证

[MIT](../../LICENSE)
