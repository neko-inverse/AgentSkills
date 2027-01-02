# 技术爬爬虾视频精选：Matt 与土豆姐的 14 个工程技能

[视频原页](https://www.bilibili.com/video/BV1vfyczoE7U/) · [代码工程类](代码工程类.md) · 作者全集：[Matt Pocock](collections/mattpocock-skills.md) / [Lauren Tan（Poteto）](collections/pstack.md)

《盘点外网AI高手的Skills，解读Matt跟土豆姐AI核心思想》｜BV1vfyczoE7U｜20:42。按[11:06 的三阶段表](https://www.bilibili.com/video/BV1vfyczoE7U/?t=666)和[20:18 的作者分组](https://www.bilibili.com/video/BV1vfyczoE7U/?t=1218)核对，**6 + 4 + 4 个主题，两位作者各 7 项**。回看时间定位到相应话题附近，表内是讲解摘要和固定版本核对，不是逐字稿。

**片中两套技能的原仓库**

- Matt Pocock 的 [mattpocock/skills](https://github.com/mattpocock/skills) 收录了 `grilling`、`to-spec`、`tdd` 等技能。
- Lauren Tan（土豆姐）的 [pstack](https://github.com/cursor/plugins/tree/main/pstack) 位于 [cursor/plugins](https://github.com/cursor/plugins) 仓库。直接打开 pstack 就能找到 `bro`、`correct`、`create-verification-skill` 等技能。

**只看三项时**，片尾[20:30](https://www.bilibili.com/video/BV1vfyczoE7U/?t=1230)给出的组合是：开工前用 `grilling` 把问题问透，实施中用 `bro` 把话讲明白，纠错后用 `correct` 改进工作环境。无需整套安装。

技能名链接到上游固定版本。原件和 MIT 许可只在[作者全集](collections/README.md)保存一份；单项 ZIP 链接指向本库已发布的固定历史版本，方便按需下载。**下列 14 项加文末 2 项都已包含在全集中，不额外累加。**

## 需求设计 · 6 项

| 回看 | 技能原文与单项下载 | 什么时候用 | 演示与适用边界 |
| --- | --- | --- | --- |
| [01:41](https://www.bilibili.com/video/BV1vfyczoE7U/?t=101) | [in-your-own-words](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/in-your-own-words/SKILL.md) · pstack · [单项 ZIP](https://raw.githubusercontent.com/neko-inverse/AgentSkills/41a4d036a40185ab3a0427d9015d7960e1d64f5b/SKILLS/community-skills/snapshots/in-your-own-words.zip) | 口述需求后确认 AI 有没有听偏 | 朗读器要先翻译英文再朗读。复述让演示者发现方案动用了过宽的无障碍权限，转而讨论 WebView。复述准确不代表实现合适。 |
| [04:20](https://www.bilibili.com/video/BV1vfyczoE7U/?t=260) | [grilling](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/productivity/grilling/SKILL.md) · Matt · [单项 ZIP](https://raw.githubusercontent.com/neko-inverse/AgentSkills/41a4d036a40185ab3a0427d9015d7960e1d64f5b/SKILLS/community-skills/snapshots/grilling.zip) | 想法模糊、分轮澄清关键决定 | 离家提醒要先定平台、触发线索、时间段和后台运行条件。片中问了 25 个问题，这是该案例的结果，不是固定问卷。 |
| [06:17](https://www.bilibili.com/video/BV1vfyczoE7U/?t=377) | [reframe](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/reframe/SKILL.md) · pstack · [单项 ZIP](https://raw.githubusercontent.com/neko-inverse/AgentSkills/41a4d036a40185ab3a0427d9015d7960e1d64f5b/SKILLS/community-skills/snapshots/reframe.zip) | 说不出术语、用项目材料重述需求 | 先用跳跃宽限和打击停顿说明术语如何打开思路。[07:19 起](https://www.bilibili.com/video/BV1vfyczoE7U/?t=439)介绍如何选 8–12 个术语，再从朗读器提炼 DOM 变更监听、缓冲、去重、音频焦点等概念。 |
| [08:06](https://www.bilibili.com/video/BV1vfyczoE7U/?t=486) | [sharpen](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/sharpen/SKILL.md) · pstack · [单项 ZIP](https://raw.githubusercontent.com/neko-inverse/AgentSkills/41a4d036a40185ab3a0427d9015d7960e1d64f5b/SKILLS/community-skills/snapshots/sharpen.zip) | 把笼统要求变成有证据的任务 | 把“接口更快”改成从原始数据定位瓶颈、选验证工具、用同条件结果证明收益。片中的“快 100 倍”是探索思路，不是效果保证。 |
| [09:31](https://www.bilibili.com/video/BV1vfyczoE7U/?t=571) | [to-spec](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/to-spec/SKILL.md) · Matt · [单项 ZIP](https://raw.githubusercontent.com/neko-inverse/AgentSkills/41a4d036a40185ab3a0427d9015d7960e1d64f5b/SKILLS/community-skills/snapshots/to-spec.zip) | 把讨论共识整理成规格 | 朗读器的决策已经谈妥，才从长对话提炼背景、用户故事、边界与测试。视频演示发布到 GitHub；上游也支持其他配置。 |
| [10:18](https://www.bilibili.com/video/BV1vfyczoE7U/?t=618) | [to-tickets](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/to-tickets/SKILL.md) · Matt · [单项 ZIP](https://raw.githubusercontent.com/neko-inverse/AgentSkills/41a4d036a40185ab3a0427d9015d7960e1d64f5b/SKILLS/community-skills/snapshots/to-tickets.zip) | 按可验收结果拆工单、标明依赖 | 每张票都应能走通一小段完整流程，标清被谁阻塞。演示拆出 11 张票，重点是新会话能独立接手，不是票数。 |

## 计划实施 · 4 项

| 回看 | 技能原文与单项下载 | 什么时候用 | 演示与适用边界 |
| --- | --- | --- | --- |
| [11:13](https://www.bilibili.com/video/BV1vfyczoE7U/?t=673) | [create-verification-skill](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/create-verification-skill/SKILL.md) · pstack · [单项 ZIP](https://raw.githubusercontent.com/neko-inverse/AgentSkills/41a4d036a40185ab3a0427d9015d7960e1d64f5b/SKILLS/community-skills/snapshots/create-verification-skill.zip) | 为项目建立可复用的真实操作验证 | 提醒应用示范了启动、诊断、操作、留证和清理。首次产物落到 Cursor 目录，演示者要求改成 Codex 适用的中文版本，说明要核对实际加载路径。 |
| [13:46](https://www.bilibili.com/video/BV1vfyczoE7U/?t=826) | [tdd](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/tdd/SKILL.md) · Matt · [单项 ZIP](https://raw.githubusercontent.com/neko-inverse/AgentSkills/41a4d036a40185ab3a0427d9015d7960e1d64f5b/SKILLS/community-skills/snapshots/matt-tdd.zip) | 测试先行、从公开接口验证行为 | 先让行为测试正确失败，再做最小改动。片中用离家延时的临界值演示；当前正文将重构放到评审阶段，而不是每轮红绿循环里。 |
| [15:09](https://www.bilibili.com/video/BV1vfyczoE7U/?t=909) | [handoff](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/productivity/handoff/SKILL.md) · Matt · [单项 ZIP](https://raw.githubusercontent.com/neko-inverse/AgentSkills/41a4d036a40185ab3a0427d9015d7960e1d64f5b/SKILLS/community-skills/snapshots/handoff.zip) | 换模型、换会话、交接未完成的工作 | 已有规格、工单只给定位方式；留下下一步、未决问题和状态时点。接手者仍需重新核对分支和工单。 |
| [15:43](https://www.bilibili.com/video/BV1vfyczoE7U/?t=943) | [bro](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/bro/SKILL.md) · pstack · [单项 ZIP](https://raw.githubusercontent.com/neko-inverse/AgentSkills/41a4d036a40185ab3a0427d9015d7960e1d64f5b/SKILLS/community-skills/snapshots/bro.zip) | 把上一条充满术语的回答讲明白 | 交接给另一个 AI 看 handoff；人听不懂上一条回复才用 bro。片中用朗读器的播放、翻译顺序演示如何讲人话。 |

## 复盘审核 · 4 项

| 回看 | 技能原文与单项下载 | 什么时候用 | 演示与适用边界 |
| --- | --- | --- | --- |
| [16:13](https://www.bilibili.com/video/BV1vfyczoE7U/?t=973) | [correct](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/correct/SKILL.md) · pstack · [单项 ZIP](https://raw.githubusercontent.com/neko-inverse/AgentSkills/41a4d036a40185ab3a0427d9015d7960e1d64f5b/SKILLS/community-skills/snapshots/correct.zip) | 同一种错误反复出现、从结构上防再犯 | 从一次具体纠正出发，依次考虑架构、类型、自动检查、测试，最后再补文字。重点是下一次错误能否被阻止或发现。 |
| [17:39](https://www.bilibili.com/video/BV1vfyczoE7U/?t=1059) | [retro](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/retro/SKILL.md) · Matt · [单项 ZIP](https://raw.githubusercontent.com/neko-inverse/AgentSkills/41a4d036a40185ab3a0427d9015d7960e1d64f5b/SKILLS/community-skills/snapshots/retro.zip) | 复盘一次会话的重复工作与返工 | 检查是不是反复找同一文件、缺一条信息就重试、到最后才发现本可提前检查的错误，再提出导航或工具改进。 |
| [18:21](https://www.bilibili.com/video/BV1vfyczoE7U/?t=1101) | [no-prose](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/no-prose/SKILL.md) · pstack · [单项 ZIP](https://raw.githubusercontent.com/neko-inverse/AgentSkills/41a4d036a40185ab3a0427d9015d7960e1d64f5b/SKILLS/community-skills/snapshots/no-prose.zip) | 精简给 Agent 的规则、做有无对照 | 把代码已保证的规则与可转成检查的规则分开。余下的再用相同起点和代表性任务比较有无说明的差别；示例分数不是通用基准。 |
| [19:40](https://www.bilibili.com/video/BV1vfyczoE7U/?t=1180) | [improve-codebase-architecture](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/improve-codebase-architecture/SKILL.md) · Matt · [单项 ZIP](https://raw.githubusercontent.com/neko-inverse/AgentSkills/41a4d036a40185ab3a0427d9015d7960e1d64f5b/SKILLS/community-skills/snapshots/improve-codebase-architecture.zip) | 模块边界混乱、变化牵连过大、难单测 | 从频繁变更、理解困难的区域找候选，比较现状与重构后依赖、测试边界和收益。只选一处继续追问，不一次改完所有候选。 |

## 片中另提的两个入口 · 不重复计入精选

| 回看 | 技能原文与单项下载 | 什么时候用 | 演示与适用边界 |
| --- | --- | --- | --- |
| [00:52](https://www.bilibili.com/video/BV1vfyczoE7U/?t=52) | [grill-me](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/productivity/grill-me/SKILL.md) · Matt · [单项 ZIP](https://raw.githubusercontent.com/neko-inverse/AgentSkills/41a4d036a40185ab3a0427d9015d7960e1d64f5b/SKILLS/community-skills/snapshots/grill-me.zip) | 手动进入追问流程的快捷入口 | 片中称它为别名；此版本有自己的入口文件，正文转调 grilling。两者的手动调用标记不同。 |
| [14:33](https://www.bilibili.com/video/BV1vfyczoE7U/?t=873) | [tdd](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/tdd/SKILL.md) · pstack · [单项 ZIP](https://raw.githubusercontent.com/neko-inverse/AgentSkills/41a4d036a40185ab3a0427d9015d7960e1d64f5b/SKILLS/community-skills/snapshots/pstack-tdd.zip) | 修缺陷前先证明能复现，再用同一测试证明修好 | 片中专门对比：先写能暴露原问题的失败测试，再修复并重跑。它是同一个测试主题下的另一份实现，不在片尾七加七名单中。 |

## 看完以后怎么选

- **能说清需求**，先复述核对；**还有决策没做**，再分轮追问。缺的是术语就看 `reframe`，缺的是证据和验收标准就看 `sharpen`。别让四种方法重复做同一件事。
- **怎么证明完成**：`create-verification-skill` 解决“项目怎么启动、怎么操作、靠什么留证”，TDD 解决“怎样先用一个失败用例锁住行为”。一个能跑通界面不代表边界测全了，一组测试全绿也不能代替真实入口验证。
- **反复出错时**：一次具体纠正看 `correct`，整场反复折腾看 `retro`，规则越写越多看 `no-prose`。如果每次修复都牵连一大片，才回到模块边界。

## 容易照搬错的地方

- [02:20 附近](https://www.bilibili.com/video/BV1vfyczoE7U/?t=140)讨论手动触发。核对的 Matt 版本里，`grill-me` 有 `disable-model-invocation: true`，`grilling` 本体没有；对应 Codex 配置也不同。不能推断所有宿主和所有条目都不占上下文。
- 片里的挑战目标、问题数量、工单数量和实验分数是例子，不是使用门槛。发布工单、读取会话、连接设备、安装插件和修改全局规则都不由收藏自动授权。
- 上游核对日为 2026-12-20，和录制时可能不同。[版本清单](snapshots/index.json)中 `matt-tdd`、`pstack-tdd` 的 `upstream_name` 均为 `tdd`；`grill-me` 与 `grilling` 各有文件。单项包不代装其他技能。
