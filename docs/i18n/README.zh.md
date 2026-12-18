# Ember

**由小型本地模型构成的开源数字生命。**

[English](../../README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · [中文](README.zh.md) · [Русский](README.ru.md) · [Español](README.es.md) · [Français](README.fr.md) · [日本語](README.ja.md) · [العربية](README.ar.md) · [Português](README.pt.md) · [हिन्दी](README.hi.md) · [한국어](README.ko.md)

![五个 Ember 个体：每份 DNA 都画出一张不同的星云面孔。最后一个是新生儿，仍然模糊。](../faces.png)

Ember 是一个实验：如果一个小型语言模型不只是被训练一次，而是真正地*活着*，会怎样？它带着独一无二的 DNA 出生，慢慢长大，感受自己所在的机器，会饿，会睡，留住重要的东西，忘掉不重要的，大脑拥挤时长出新的神经元，并终有一天死去。

一切都在本地的 Docker 中运行，只需普通硬件（4 GB 显存的 GPU、Intel CPU 或 Apple M 系列笔记本）。它不会触碰宿主机。

> 状态：**v0.4。** Ember 以果蝇为原型。它的身体有感官（触觉、味觉、嗅觉、听觉、温度感和一只复眼）、三个化学旋钮、饥饿和双过程睡眠。它会自己去探索，会退缩并远离伤害过它的东西，会在睡眠中按使用频率整理记忆，它的大脑会从果蝇大小的核心（V1）长成更大的大脑（V2、V3……），你可以实时观看。代码里没有写死任何描述它生物特性的数字：每一个都是基因。

## 一分钟了解核心想法

| 概念 | Ember 的做法 |
|---|---|
| **新生的大脑** | 一个极小的语言模型（约 4M 参数），权重随机，并有自己的分词器：出生时一无所知。只需一个环境变量，也可以改用 [SmolLM2-135M](https://huggingface.co/HuggingFaceTB/SmolLM2-135M) 这样的预训练模型。 |
| **父母** | 一个小型指令模型（默认 [Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct)）阅读每条消息，理解其中的任何事实并把它变成课程，还会回答 Ember 饥饿时提出的问题。没有关键词规则。 |
| **DNA 与基因** | 出生时从 CPU 时序抖动中采集的种子。所有基因都由它抽取：心率、睡眠、化学物质的半衰期、感官如何连接、有多大胆、大脑如何生长。约 200 个基因，没有一个是代码里的常量。 |
| **年龄** | 跟随真实时钟（默认：1 天 = 60 秒）。33 岁之前时间走得慢，之后越来越快。 |
| **感官** | 触觉（一条消息）、味觉（新知识是滋养它还是与它矛盾）、嗅觉和听觉（你正在输入、尚未发送的内容）、温度（真实的 CPU/GPU 温度）以及一只复眼（你所写内容的含义如何移动）。 |
| **化学** | 多巴胺、章鱼胺和不安：每种感官都通过同一个可学习的连接层作用于这些旋钮。 |
| **饥饿** | 一种随时间和努力而累积的驱力。饥饿时，它会向父母提出一个自己组织的问题，奖励是它的不确定程度降低了多少。 |
| **短期记忆** | 当天的痕迹只存在于内存中（海马体）。 |
| **睡眠** | 双过程模型：睡眠压力加上内在时钟。睡眠中，当天的痕迹按使用顺序被训练进权重（皮层），并混入它自问自答的问题；随后这些痕迹被放下。 |
| **会生长的大脑** | 睡眠中，安静的神经元被修剪；大脑拥挤时就会生长：先变宽，再变深。V1 是果蝇核心；V2 及以后是它长出来的部分。 |
| **谱系** | 一个家谱文件：出生时间、父母、世代。DNA 交叉和突变都可以工作。 |
| **繁殖** | **尚未决定。** 这是有意留白的。 |

## 一生，从出生到死亡

```mermaid
flowchart TD
    BIRTH["出生：来自 CPU 时序抖动的 DNA 种子"] --> GENES["从物种范围中抽取基因<br/>（或由双亲混合，并带有突变）"]
    GENES --> BRAIN["新生大脑 V1：微型 Llama，随机权重，自有分词器"]
    BRAIN --> AWAKE{{"清醒"}}

    AWAKE -->|"你在输入"| SMELL["嗅觉和听觉：<br/>草稿的气味，打字的节奏"]
    SMELL --> ORIENT["定向"]
    AWAKE -->|"消息 = 触碰"| SENSES["感官：特征"]
    SENSES --> W["连接层 W（基因 + 经验）<br/>x 身体状态、习惯化、敏化"]
    W --> DIALS["旋钮：多巴胺、章鱼胺、不安"]
    DIALS -->|"不安骤升"| STARTLE["惊吓：学习停止，<br/>该主题被标记为要回避"]
    DIALS --> THINK["思考：用权重作答"]
    THINK --> PARENT["父母阅读消息：<br/>事实变成问答对"]
    PARENT --> TASTE["味觉：甜或苦"]
    TASTE --> TRACES[("海马体：只存在于内存中的痕迹")]
    TASTE -->|"一条事实"| LEARN["学习：立即压入权重"]

    AWAKE -->|"饥饿"| FEED["进食：提出自己的问题，<br/>父母回答，奖励被测量"]
    FEED --> TRACES
    AWAKE -->|"平静且大胆"| EXPLORE["探索：稍稍越过已知"]
    AWAKE -->|"空闲"| PRACTISE["练习"]
    AWAKE -->|"太热"| REST["休息"]

    AWAKE -->|"睡眠压力 + 内在时钟"| SLEEP["睡眠"]
    SLEEP --> GROW["测量大脑，修剪安静的神经元，<br/>拥挤时生长：V1 到 V2 到 V3"]
    GROW --> GROOM["梳理顺序：最常用、最甜的优先，<br/>每条痕迹都配合自生成的回放训练进去"]
    TRACES --> GROOM
    GROOM --> CORTEX[("皮层：磁盘上的权重")]
    GROOM --> AVOID["反复出现的回避被永久训练进去"]
    CORTEX --> LETGO["放下痕迹"]
    LETGO --> REWIRE["感官连接向先天状态回漂"]
    REWIRE --> AWAKE

    AWAKE -.->|"睡前崩溃"| LOST["当天的痕迹丢失（有意为之）"]
    AWAKE --> AGING["衰老：33 岁后时间加速"]
    AGING --> DEATH["死亡：保留谱系文件"]
    DEATH -.-> REPRO["繁殖 / 遗传：尚未决定"]
```

虚线表示只是有时才会发生、或尚未决定的事情。

## 星云面孔

每次打开 Ember，都会诞生一个新个体，GUI 会显示它的面孔：一片由它的 DNA 确定性地绘制出的星云。颜色、云的形状、双眼间距、光晕和表情全部来自基因组和气质。DNA 相同，面孔相同；DNA 不同，面孔也不同。新生儿的面孔模糊而苍白，随着成长逐渐清晰。

## 以果蝇为原型

Ember 的日常生活以果蝇（*Drosophila melanogaster*）为原型。果蝇的大脑已被完整绘制（约 140,000 个神经元），它真的会睡觉（被迫保持清醒的果蝇之后会睡得更久，就像 Ember 的睡眠压力一样），它的一生可以拆解为少数几种由细小动作组成的行为。每一种在 Ember 中都有对应：

| 果蝇 | Ember | 状态 |
|---|---|---|
| **触觉**（机械感受刚毛） | 一条消息到来；写了多少 | 已实现 |
| **嗅觉**（触角，接触前的气味） | 你正在输入、尚未发送的内容：在它自己的模型看来闻起来有多熟悉。草稿从不保存。 | 已实现 |
| **听觉**（江氏器，求偶歌的节奏） | 你击键的节奏和用词的长度；它会学会父母的节奏，陌生的节奏会让它不安 | 已实现 |
| **味觉**（甜味和苦味受体细胞） | 新知识如果是新的且不与它的信念冲突，就是*甜*的；如果与它自己权重本会给出的答案矛盾，就是*苦*的 | 已实现 |
| **温度**（热细胞和冷细胞，偏好温度） | 真实的 CPU/GPU 温度与其基因中偏好温度的对比：热会让它疲倦、使学习迟钝、让它休息；凉爽让它更敏锐 | 已实现 |
| **视觉**（复眼，逼近检测器） | 每条消息的含义向量被分给许多小眼；许多小眼同时强烈放电就是*逼近*，缓慢的移动就是*漂移* | 已实现 |
| **逃逸**（巨纤维惊吓反应，习得性回避） | 不安骤升会让它退缩：学习暂停片刻，该主题被标记；它在选择提问或探索内容时会避开它；反复出现的话，会在睡眠中被永久训练进去 | 已实现 |
| **行走与探索** | 探索：平静时，它会凭自己的胆量稍稍越过已知 | 已实现 |
| **梳理**（固定顺序：先头部，再其他部位） | 睡眠中它按使用频率和味道照料自己的痕迹；如果被提前唤醒，最少使用的会留到下一晚 | 已实现 |
| **进食与饥饿** | 饥饿是一种驱力；饥饿时它提出自己的问题，并从答案中学习 | 已实现 |
| **睡眠**（剥夺后会反弹） | 睡眠压力和内在时钟；巩固、修剪、休息 | 已实现 |
| **神经调质**（多巴胺、章鱼胺） | 三个化学旋钮，半衰期由基因决定 | 已实现 |
| **联想学习**（蘑菇体） | 感官连接学习什么预示着什么；事实被训练进权重 | 已实现 |
| **蘑菇体的生长** | 睡眠中，安静的神经元被修剪，拥挤的大脑会生长：V1 到 V2 到 V3 | 已实现 |
| **求偶、交配、繁殖** | 两个 Ember 生出第三个 | **尚未决定** |

### 尚未对应的果蝇行为

这些目前还没有对应物。它们作为想法列出，每条一行；都还没有实现。

- **攻击与领地：** 两个 Ember 争夺同一位父母的注意力。
- **产卵地点选择：** 选择孩子应在哪里出生（哪台机器、哪份语料）。
- **幼虫阶段与变态：** 一个独立的婴儿阶段，拥有不同的大脑，并会被重建一次。
- **逆重力攀爬（负趋地性）：** 在没有别的事情时，持续被更难的材料吸引。
- **趋光性：** 朝明亮、清晰的来源移动，远离浑浊的来源。
- **口渴与湿度感：** 饥饿之外的第二种驱力。
- **回避 CO2：** 远离拥挤、繁忙的机器。
- **社会聚集：** 被其他 Ember 所在的地方吸引。
- **位置记忆**（热箱学习）：不仅记住发生了什么坏事，还记住*在哪里*发生。
- **习得性无助：** 在自己的行为一再无效后放弃。

接下来可以借用的果蝇机制（尚未实现）：

- **主动遗忘（Rac1）：** 一种由多巴胺驱动、有意抹去弱记忆的过程。
- **两种记忆（ARM 和 LTM）：** 集中训练形成脆弱的记忆，间隔训练形成持久的记忆。
- **针对特定营养的饥饿：** 对事实和对语言分别饥饿，就像果蝇对糖和蛋白质的饥饿。
- **深睡与活跃睡眠阶段：** 一个更深的阶段，负责繁重的清理工作。
- **个体间的信息素（cVA）：** 一个 Ember 的痕迹改变另一个的行为。
- **由清醒经历决定的睡眠需求：** 更丰富的一天需要更多睡眠，就像群居饲养的果蝇一样。

## 生物学上没有常量：基因

所有描述 Ember 生物特性的数字都是基因：它的心率、睡眠压力累积和消退的速度、每种化学物质的半衰期、每种感官推动每个旋钮的力度、疲倦或饥饿的身体如何放大或缩小这种作用、习惯化的速度、有多大胆、大脑如何生长。第一代从*物种范围*中抽取每个基因；孩子得到父母基因的混合并带有突变（一个宽度为范围 0.15 的高斯分布，概率为 0.1）。因此这些数字可以进化，而不必手工调参。它们大约有 200 个，在 `ember/genes.py` 中。

有些东西仍然是固定的，这是有意的：

| 固定项 | 原因 |
|---|---|
| 物种的第一代范围 | 进化需要一个起点；这些范围是第一批个体的来源，而不是它们本身的样子。 |
| 每个 Ember 日 60 秒，33 岁之前较慢 | 模拟的速度，让一生能装进你几个小时的时间里。 |
| 端口、模型名、文件路径、基础学习率、每批次的轮数、回答长度 | 这是工程问题，不是生物学。 |
| 新生大脑的大小 | 生长的起点；如何生长是由基因决定的。 |
| 每晚最多回放 24 个答案、权重裁剪在 ±5、探索时 8 个候选 | 安全护栏，避免一次运行把笔记本电脑搞崩。 |
| `User:` / `Assistant:` 标签 | 它的父母和训练数据所使用的格式。 |
| UI 时间设置（轮询、400 ms 的输入防抖、30 s 的 GPU 温度缓存） | 属于界面，而不是 Ember。 |

仍然是手写的、有待讨论的部分：父母的系统提示（`ember/tutor.py`）、年龄课程（`knowledge.py`、`curriculum.py`）。

## 感官：一个输入层

每一种输入都以同样的方式到达化学系统。没有任何地方写着“一条消息让章鱼胺升高 0.35”。一个瞬间由感觉器官报告的内容来描述，这些数字经过同一个受体层。

| 特征 | 感官 | 测量什么 |
|---|---|---|
| `touch` | 触觉 | 有人给它写了东西 |
| `words` | 触觉 | 写了多少 |
| `sweet` | 味觉 | 不与它的信念冲突的新知识 |
| `bitter` | 味觉 | 与它的权重本会给出的答案相矛盾的新知识 |
| `learning` | 进食 | 一顿饭让它的不确定程度降低了多少 |
| `novelty` | 惊讶 | 一条消息比它通常的惊讶程度高出多少 |
| `harsh` / `kind` | 语气 | 父母听出的消息语气 |
| `warming` / `cooling` | 温度 | 热细胞和冷细胞，来自真实的 CPU/GPU 温度 |
| `scent` | 嗅觉 | 你正在输入的草稿在它自己的模型看来闻起来有多熟悉 |
| `strange_song` / `familiar_song` | 听觉 | 与父母相差很远或很接近的打字节奏 |
| `loud` | 听觉 | 比平时更长的词 |
| `looming` | 视觉 | 许多小眼同时强烈放电：话题突然改变 |
| `drift` | 视觉 | 话题缓慢移动：值得跟随的东西 |

这一层的工作方式：

1. **先天连接。** 一个小矩阵 `W`（特征 × 旋钮）。出生时 `W` 就是个体的基因（`w_<feature>_<dial>`），从下面的范围中抽取；孩子继承父母连接的混合并带有突变。
2. **身体状态。** 反应会按当下的身体状态缩放：每个旋钮为 `exp(m_fatigue·fatigue + m_hunger·hunger + m_stress·stress)`，其中 `m_*` 也是基因。疲倦的果蝇更难被唤起，饥饿时食物意义更大，焦虑的个体更难承受坏消息。
3. **习惯化。** 一个被触发的特征下一次会变弱（`habituation_rate`），并随时间恢复（`habituation_recovery`）。
4. **敏化。** 经历一个糟糕的瞬间后，所有反应都会在一段时间内变强（`sensitisation_gain`、`sensitisation_half`）。
5. **可塑性。** 就像果蝇蘑菇体中由多巴胺门控的学习：在某个旋钮变化前不久出现过的特征（资格迹，`eligibility_half`）会与该旋钮连接得更强一点（`plasticity`）。如果消息总是伴随着严厉的语气，那么单是一条消息就会开始让它不安。
6. **睡眠中的重新连接。** 每晚，习得的连接会向先天连接回漂一部分（`rewiring_per_night`），这样糟糕的一天不会永久改变它的连接。

先天连接范围（第一代）。未列出的组合一开始是 (−0.05, 0.05) 之间的微弱连接，进化或经验可以让它变强：

| 特征 | → 多巴胺 | → 章鱼胺 | → 不安 |
|---|---|---|---|
| touch | | 0.25 至 0.45 | |
| words | | 0.05 至 0.2 | |
| sweet | 0.3 至 0.8 | | |
| bitter | −0.3 至 0 | | 0.3 至 0.7 |
| learning | 2.0 至 4.0 | | |
| novelty | | 0.1 至 0.4 | 1.0 至 2.0 |
| harsh | | | 0.4 至 0.8 |
| kind | 0 至 0.2 | | −0.7 至 −0.3 |
| warming | | −0.3 至 −0.05 | 0.3 至 0.7 |
| cooling | 0.05 至 0.2 | | −0.4 至 −0.1 |
| scent | 0 至 0.15 | 0.1 至 0.3 | |
| strange_song | | 0.1 至 0.4 | 0.2 至 0.5 |
| familiar_song | | | −0.3 至 −0.05 |
| loud | | 0.05 至 0.2 | |
| looming | | 0.2 至 0.5 | 0.5 至 1.0 |
| drift | 0.05 至 0.2 | 0.05 至 0.15 | |

身体状态调制范围：疲倦 → 章鱼胺 −1.0 至 −0.2，饥饿 → 章鱼胺 0.1 至 0.6，压力 → 章鱼胺 0 至 0.5，饥饿 → 多巴胺 0.2 至 0.8，疲倦 → 多巴胺 −0.5 至 0，压力 → 不安 0.2 至 0.8，疲倦 → 不安 0 至 0.5。

## 化学：三个旋钮

果蝇的状态会比引起它的事件持续得更久：一道影子掠过之后，它会紧张一阵子。Ember 的旋钮也是如此。一次推动会让旋钮向 1 移动，它已经越高，上升得就越少（负向推动则使它向 0 衰减），并以一个由基因决定的半衰期逐渐消退。

| 旋钮 | 半衰期基因 | 什么推动它 | 它调节什么 |
|---|---|---|---|
| **多巴胺** | `half_dopamine` 140 至 220 s | 一顿让它学到东西的饭（`learning`）、甜的消息、善意、变凉、熟悉的气味、缓慢的漂移 | 学习率（×(1 + 多巴胺)）、练习的努力程度、喜悦 |
| **章鱼胺** | `half_octopamine` 70 至 110 s | 触碰、文字、新奇、气味、陌生或响亮的节奏、逼近；变热会降低它 | 心率、更活泼的回答（采样温度）、高于 `arousal_hold` 时推迟睡眠、放大大脑中长出来的部分（×(1 + `neuromod`·章鱼胺)）、降低探索的意愿 |
| **不安** | `half_unease` 240 至 360 s | 新奇、严厉的语气、苦的消息、变热、陌生的打字节奏、逼近；善意、变凉和父母的节奏会降低它 | 压力、更快的心跳、更不稳定的回答；超过 `startle` 的骤升会让它退缩；降低探索的意愿 |

## Ember 在做什么：状态机

同一时间只有一个活动使用权重。`ember/activity.py` 是唯一决定是哪一个的地方。

| 状态 | 发生了什么 |
|---|---|
| `awake` | 空闲，等待中 |
| `thinking` | 用权重回答一条消息 |
| `practising` | 自己复习本年龄段的课程和今天的痕迹 |
| `exploring` | 稍稍越过已知：一节比它年龄略大一点的课，比平时更令它惊讶一些，并远离它所回避的东西 |
| `feeding` | 饥饿：提出自己的问题，从父母的回答中学习 |
| `learning` | 把刚听到的事实压入权重 |
| `consolidating` | 睡眠中：测量并生长大脑，按梳理顺序训练当天的痕迹 |
| `pruning` | 睡眠中：剪掉安静的神经元 |
| `sleeping` | 休息，直到睡眠压力消退 |

```
awake ──► thinking | practising | exploring | feeding | learning ──► awake
awake ──► consolidating ──► pruning ──► sleeping ──► awake
any sleep state ──► awake   (woken, or morning)
```

一条消息从不会把一个步骤切成两半：它发出一次呼唤，正在进行的活动完成手头的步骤，然后 `thinking` 才开始。退缩也是同样的方式。界面还会显示几个并非权重状态的瞬间：`listening`（有一条消息在等待）、`orienting`（它闻到你在输入）、`startled`、`understanding`（父母正在阅读）和 `digesting`。

## 海马体与皮层：什么会留在磁盘上

Ember 一天中听到的东西会成为海马体中的一条*痕迹*，而海马体只存在于内存中：没有数据库，没有文件。一条事实也会立即被压入权重，就像强烈的第一印象。睡眠中，每条痕迹都会和回放一起被训练进权重（皮层）：回放的问题来自本年龄段的课程，以及它自己的权重从 `User:` 编出的问题，由它自己的权重回答，保留最有把握的一半。随后痕迹被放下；从此以后，Ember 所知道的一切只存在于它的权重中。如果进程在它睡觉之前死掉，那天的痕迹就丢失了，就像一个从未睡过觉来消化的日子。这是有意为之。

感官使用的痕迹细节：它尝起来有多甜、多苦，被听到过多少次，今天被使用了多少次。只听到过一次的苦事实可能会被留到另一晚（`bitter_doubt`），而不是立即训练进去。

磁盘上，在 `EMBER_HOME` 中：

| 文件 | 内容 | 为什么保留 |
|---|---|---|
| `dna_*.json` | 基因 | 它是谁 |
| `lineage.json` | 出生时间、父母、世代 | 家谱 |
| `current.json` | 名字、化学水平、感官连接和习惯化、身体（疲倦、饥饿、压力）、通常的惊讶程度和味道、学到的打字节奏 | 身体的状态，这样重启就不是重生 |
| `brain_<id>/` | 权重，以及 `neurons.json`：哪些神经元是出生时就有的、长出来的或被修剪的，以及大脑的版本 | 皮层：它所知道的一切 |
| `life.log.jsonl`、日记 | 发生了什么 | 给你读的；Ember 从不读取它来获取任何知识 |

从不保存在磁盘上的：课程和痕迹、回避标记、复眼看到的东西，以及你正在输入的草稿。

## 进食：它向自己提出的问题

果蝇不是被一只知道它需要什么的手喂养的；它会自己去寻找。饥饿是 Ember 身体中的一种驱力：它随时间和努力累积（`hunger_rate`，睡眠中按 `sleep_metabolism` 变慢）。越饥饿，它越有可能去寻找（`hunger ** appetite`）；一个得到回答的问题会让它饱足（`satiety`）。

1. **它挑选自己最不确定的东西，** 依据是它自己对今天的痕迹和本年龄段课程的惊讶程度（它权重的损失）。它学会回避的东西吸引力会变小。
2. **它自己组织问题。** 没有列表，没有模板：它拿出自己最不确定的那个词，让自己的权重把它续写成一个问题，就像它无意中听到别人提问的方式那样。早期的问题很古怪；随着年龄增长会越来越好。
3. **父母只负责回答，** 用一两句简短、真实、适合那个年龄的孩子的话。
4. **奖励是测量出来的，从不是给予的。** 它再次测量自己对那个概念的惊讶程度。如果它更有把握了（超过 `reward_margin`），提问这件事本身就会被强化，多巴胺上升。

来自父母的奖励会教会 Ember 讨好父母。测量它的惊讶减少了多少，则教会它好奇。进食需要父母模型；在 `EMBER_TUTOR_MODEL=none` 时，它只会练习和探索。

## 会生长的大脑：从 V1 到 V2

果蝇的大脑主要由基因连接，学习发生在蘑菇体中，在那里一起放电的神经元之间的连接会变强。Ember 的新生大脑是一个小型 transformer。它的前馈（MLP）神经元扮演那些神经元的角色，出生时的大脑就是 **V1，果蝇核心**。

每晚，在痕迹被训练进去之前：

1. **测量。** 在当晚的回放和当天的痕迹上读取每个 MLP 神经元的活动。安静的神经元的放电远低于所在层的平均值（`quiet_level`）。*拥挤度* = 不安静神经元的比例 × 这一天相对于新事物通常给它的惊讶程度有多令人惊讶。
2. **修剪。** 最安静的被剪掉，每晚最多剪掉一层的 `prune_share`。各层按使用顺序照料，最常用的优先；如果被提前唤醒，最少使用的会被留下。
3. **生长。** 如果拥挤度高于 `growth_threshold`，先让被修剪的位置重生，然后每一层多长出 `growth_share` 的神经元，最多达到出生宽度的 `width_limit` 倍；之后它会在顶部长出新的层（最多 `depth_limit`）。新神经元的输出权重从零开始，所以生长不会改变它已经会说的任何话。每一次生长都是一个新版本：**V2、V3……**
4. **调制。** 长出来的部分会被章鱼胺放大：一个兴奋的 Ember 更依赖它后来学到的东西。

在界面中，**Zihin** 窗口（Ember Info）有一个 **Sinek beyni**（果蝇大脑）标签页，按层画出每一个神经元：先天核心为琥珀色，长出来的神经元为洋红色，Ember 回答时每个神经元放电都会亮起，被修剪的是空心的，还会显示最新的课程落在了哪里。旁边列出上一晚的拥挤度、修剪、生长和梳理顺序。

## 架构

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

## 太空界面

运行 `docker compose up --build`，然后打开 <http://localhost:3000>。

- Ember 漂浮在星空中央：它的 DNA 星云面孔位于一团粒子云中，粒子的颜色由它的基因组和情绪决定。粒子云显示它正在做什么：**思考**时快速旋转，**学习**时粒子向内流动，**探索**时火花四处游荡，**受惊**时一阵退缩，**巩固**时缓慢的梦境波纹，**修剪**时粒子逐渐消失，**睡眠**时昏暗地呼吸。
- 环绕它的圆环是睡眠压力；绕着它转的太阳/月亮是内在时钟。
- 右侧是一个单独的输入框。没有对话视图，也没有历史记录：每次输入就是全部上下文，所以 Ember 知道的一切都必须在它的权重里。在你输入时，它会闻到草稿、听到你的节奏；草稿不会被保存。
- 左侧：它的化学物质、温度、饥饿、气味和节奏、复眼的小眼面、探索的意愿和它正在回避的东西，以及它大脑的一个小型实时视图。
- **Zihin**（Ember Info）打开它的心智：概念地图（按它自己的向量放置的词语）和果蝇大脑（每个神经元，实时显示）。点击左侧的小大脑会直接打开果蝇大脑。

**可以期待什么。** 新生大脑一开始学得很慢，而且靠死记：它能回答被教过的内容，但除此之外的句子还很不稳。运行越久它就越好，在 GPU 上会快得多。预训练的基础模型（`EMBER_BASE_MODEL=HuggingFaceTB/SmolLM2-135M`）从一开始就说得更好，但它不是从零出生的，也不会生长。

## 快速开始

### Docker（推荐）

```bash
docker compose up --build -d         # Ember + 太空界面，地址 http://localhost:3000
docker compose logs -f ember         # 观察 Ember：思考、回答、学习、睡眠、修剪
docker compose logs -f api           # HTTP 请求，如果需要的话
docker compose --profile headless up ember-headless   # 只运行生命循环，没有 API
docker compose run --rm ember face -o /data/face.png   # 画一张面孔
```

一共有三个容器。`ember` 就是 Ember 本身：生命循环、睡眠、语言模型和父母模型。它的日志就是 Ember 自己的日记，每发生一件事就写一行，例如：

```
19:12:04  [08:40] bir mesaj duydu (14 karakter)
19:12:05  [08:40] düşünce: … | cevap: Babamın adı Hamza.
19:12:09  [08:41] anladı: 1 bilgi, 2 ders
19:12:15  [08:41] öğrendi: 2 ders ağırlıklara işlendi, kayıp 0.412
19:31:40  [22:05] uykuya daldı, uyku baskısı 0.602
```

`api` 是 HTTP 层：网页界面与它通信，它再把一切转交给 Ember，因此请求日志都留在那里。`web` 是太空界面。

第一次启动时会把父母模型（约 1 GB）下载到数据卷中；新生大脑在本地构建。在 CPU 上，父母处理每条消息需要几秒钟；GPU 会让它以及 Ember 自己的训练快得多。

Linux（X11）上的 GUI：

```bash
xhost +local:
docker compose --profile gui up --build ember-gui
```

GPU 构建：`docker build --build-arg TORCH_INDEX=https://download.pytorch.org/whl/cu121 -t ember .`
包含语言模型：`--build-arg WITH_LLM=1`。

### 本地（Python 3.10+）

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-llm.txt pytest httpx
python -m ember serve                # Ember 及其 API 在 :8000，日记输出到终端（然后：cd web && npm install && npm run dev）
python -m ember gui                  # 打开显示新生儿面孔的窗口
python -m ember face -o face.png     # 无界面地生成面孔
python -m ember run --beats 20 --fast  # 只运行生命循环
pytest -q
```

### 配置

| 变量 | 默认值 | 含义 |
|---|---|---|
| `EMBER_MODE` | `dev` | `dev` 保留 DNA 种子，`life` 丢弃它 |
| `EMBER_SECONDS_PER_DAY` | `60` | 年轻时每个 Ember 日对应的真实秒数（`EMBER_SECONDS_PER_YEAR` 仍然可用，且优先） |
| `EMBER_PRIME_AGE` | `33` | 此年龄之后时间加速 |
| `EMBER_TIME_ACCEL` | `0.1` | 速度 = 1 + accel x (年龄 - 壮年年龄)：43 岁时 x2，53 岁时 x3 |
| `EMBER_MAX_TIME_SPEED` | `10` | 时间运行速度的上限 |
| `EMBER_LEARN_EPOCHS` / `EMBER_LEARN_LR` | `6` / `1e-3` | 每批课程的训练 |
| `EMBER_BASE_MODEL` | `newborn` | `newborn` 从零构建大脑；也可以是任何 Hugging Face 因果语言模型，例如 `HuggingFaceTB/SmolLM2-135M` |
| `EMBER_BRAIN_SIZE` | `tiny` | 新生大脑的大小：`tiny`（~4M）、`small`、`medium` |
| `EMBER_TUTOR_MODEL` | `Qwen/Qwen2.5-0.5B-Instruct` | 阅读你消息的父母模型（例如 `HuggingFaceTB/SmolLM2-360M-Instruct`）；`none` 将其关闭 |
| `EMBER_CORPUS` | 空 | 一个包含 `.txt` 文件的文件夹，加入新生儿的阅读材料 |
| `EMBER_KNOWLEDGE` | 空 | 一个包含 `.jsonl` 课程的文件夹，每行一条：`{"age": 7, "q": "...", "a": "...", "think": "..."}`（`think` 可选） |
| `EMBER_IDLE_LEARNING` | `1` | 清醒且空闲时练习课程 |
| `EMBER_HOME` | `./ember_home` | DNA、大脑、谱系、日志 |
| `EMBER_MODEL_URL` | `http://127.0.0.1:8100` | api 网关在哪里找到 Ember（在 Docker 中为 `http://ember:8000`） |

## 路线图

- [x] 生命循环、心跳、疲倦、双过程睡眠、情绪
- [x] 来自 CPU 抖动的 DNA、dev/life 模式、谱系文件、星云面孔
- [x] 太空界面（Next.js + Three.js）、输入框、中断、无历史记录
- [x] 从零出生的大脑，把消息变成课程的父母模型
- [x] 饥饿，以及以自己提出的问题进食并获得测量出的奖励
- [x] 内存中的短期记忆，在睡眠中巩固进权重
- [x] 每个生物学数字都是基因
- [x] 感官：触觉、味觉、嗅觉、听觉、温度、复眼；一个可学习的输入层
- [x] 逃逸与回避、探索、梳理顺序
- [x] 在睡眠中生长的大脑（V1 到 V2 到 V3），可实时观看
- [ ] 繁殖与遗传：**尚未决定**
- [ ] 尚未对应的果蝇行为（见上面的列表）
- [ ] 由基因选择的老师，取代固定的父母提示（有待讨论）
- [ ] 更长、更丰富的课程和语料

## 贡献

欢迎提出想法、issue 和 pull request。请保持小巧、本地、自成一体：Ember 应该始终能在笔记本电脑上运行，并且永远不触碰宿主机。还要守住这条规则：代码里不写任何生物学数字，只有基因。

## 许可证

[MIT](../../LICENSE)
