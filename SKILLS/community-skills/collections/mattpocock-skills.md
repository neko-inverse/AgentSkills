# Matt Pocock · Skills for Real Engineers

**全仓 39 个 `SKILL.md`，240 个文件。** 固定于 2026-12-20 核对的 [mattpocock/skills](https://github.com/mattpocock/skills) 版本，含项目说明、辅助文件、脚本、测试材料和 [MIT 许可](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/LICENSE)。ZIP 根对应仓库根，不含 Git 历史。只作归档，未授权调用。

**为什么不是 39 个常驻技能？** [插件清单 1.3.2](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/.claude-plugin/plugin.json)列出工程 20 项和生产力 7 项。另有 `misc` 3 项、`in-progress` 9 项。这里按实际入口计数，含组合与快捷入口，不代表 39 种完全独立的工作流。

按问题查：还在做决定看 `grilling`；要把已定事项写清楚看 `to-spec`；一张工单用 `implement`，整组依赖用 `implement-spec`。新功能和修复都可以看 Matt 的 `tdd`。只找缺陷复现流程时，另看 [pstack](pstack.md) 的同名项。

[固定上游](https://github.com/mattpocock/skills/tree/6634aff3416b6cd9cc6ac825ab68349096ff35eb) · [完整 ZIP](mattpocock-skills.zip) · [版本清单](index.json) · [视频精选](../视频精选-BV1vfyczoE7U.md) · [社区目录](../README.md)

点击名称查看该提交的原文。**精选**对应片尾总表；**补充**是片中额外对比或提及的入口。其余条目来自仓库，不代表视频推荐。

## 工程 · 20

| 技能原文 | 用途与区别 |
| --- | --- |
| [ask-matt](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/ask-matt/SKILL.md) | 按处境找本仓有哪些方法可选，适合作为 Matt 系列导览。 |
| [setup-matt-pocock-skills](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/setup-matt-pocock-skills/SKILL.md) | 配置项目的工单系统、标签与文档位置；会写项目约定。 |
| [grill-with-docs](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/grill-with-docs/SKILL.md) | 一边追问设计，一边整理领域词汇和架构决策；组合 grilling 与 domain-modeling。 |
| [domain-modeling](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/domain-modeling/SKILL.md) | 统一业务对象的名字、含义与边界，落到术语表和决策记录。 |
| [research](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/research/SKILL.md) | 找可信一手资料，核实接口或技术事实，写成仓库里的研究笔记。 |
| [prototype](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/prototype/SKILL.md) | 用一次性原型验证交互或状态模型，回答设计问题后再决定是否正式实现。 |
| [wayfinder](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/wayfinder/SKILL.md) | 把跨会话的大项目画成决策工单图，逐步消除阻塞，不是直接写代码。 |
| [to-spec](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/to-spec/SKILL.md) **精选** | 从已有共识提炼规格并交给项目的工单系统；不会替你重新访谈。 |
| [to-tickets](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/to-tickets/SKILL.md) **精选** | 按可演示的端到端结果拆票，标明阻塞关系，确认拆法后再发布。 |
| [triage](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/triage/SKILL.md) | 分诊 Issue 和外部 PR，核实状态并形成下一位执行者能接手的说明。 |
| [implement-spec](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/implement-spec/SKILL.md) | 在同一集成分支上组织整份规格的依赖图、并行执行与评审。 |
| [implement](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/implement/SKILL.md) | 按规格或工单实现一块工作，结合测试与类型检查；不是整批工单调度器。 |
| [tdd](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/tdd/SKILL.md) **精选** | 每次只验证一个公开行为，先看到测试失败，再做最小实现。既可开发功能也可修错。 |
| [diagnosing-bugs](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/diagnosing-bugs/SKILL.md) | 对难复现的异常和性能回退，提出可区分的假设，收集证据定位原因。 |
| [code-review](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/code-review/SKILL.md) | 从指定基准看改动，分开检查项目规范和原始需求是否满足。 |
| [pr](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/pr/SKILL.md) | 用变更摘要、前后证据、影响范围与可逆性撰写 PR 正文。 |
| [retro](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/retro/SKILL.md) **精选** | 从一次会话里找反复查找和返工的原因，改进项目导航、检查与工具。 |
| [codebase-design](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/codebase-design/SKILL.md) | 讨论怎样用简单接口收纳复杂实现、划分依赖边界，给架构分析提供词汇。 |
| [improve-codebase-architecture](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/improve-codebase-architecture/SKILL.md) **精选** | 找难测、难理解的模块边界，输出 HTML 对比，再挑一处深入讨论。 |
| [wizard](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/wizard/SKILL.md) | 为必须由人完成的配置步骤编写交互式 Bash 向导；脚本和凭据处理需单独审查。 |

## 沟通与生产力 · 7

| 技能原文 | 用途与区别 |
| --- | --- |
| [grilling](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/productivity/grilling/SKILL.md) **精选** | 把依赖关系理成决策树，按轮追问当前能决定的问题，并给出建议。 |
| [grill-me](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/productivity/grill-me/SKILL.md) **补充** | 手动快捷入口，只转给 grilling，不是另一套提问方法。 |
| [handoff](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/productivity/handoff/SKILL.md) **精选** | 把会话中尚未落盘的状态、后续目标和引用写进临时交接文档。 |
| [teach](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/productivity/teach/SKILL.md) | 在当前工作区结合真实材料教学；与 pstack 同名，按来源区分。 |
| [to-questionnaire](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/productivity/to-questionnaire/SKILL.md) | 把需要别人拍板的问题整理为可转交的问卷。 |
| [wait-what](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/productivity/wait-what/SKILL.md) | 上一段解释没听懂时，补背景、用项目词汇和简明技术英语重讲。 |
| [writing-for-agents](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/productivity/writing-for-agents/SKILL.md) | 为技能和项目指令编写 AI 能定位、能执行的短文档。 |

## 专项工具 · 3

| 技能原文 | 用途与区别 |
| --- | --- |
| [git-guardrails-claude-code](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/misc/git-guardrails-claude-code/SKILL.md) | 为高影响 Git 操作设置 Claude Code 钩子；涉及宿主配置，不默认启用。 |
| [migrate-to-shoehorn](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/misc/migrate-to-shoehorn/SKILL.md) | 把 TypeScript 测试里的强制类型断言迁移到专用测试数据工具。 |
| [scaffold-exercises](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/misc/scaffold-exercises/SKILL.md) | 生成含练习、解答和说明的课程目录，并按项目规则检查。 |

## 开发中 · 9

| 技能原文 | 用途与区别 |
| --- | --- |
| [claude-handoff](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/in-progress/claude-handoff/SKILL.md) | 将当前任务交给新后台会话继续执行，区别于只写交接文档的 handoff。 |
| [ea](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/in-progress/ea/SKILL.md) | 用委派和长期笔记管理多项事务，涉及跨会话信息保留。 |
| [loop-me](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/in-progress/loop-me/SKILL.md) | 以多轮访谈形成可反复运行的工作流规格，并随决策更新它们。 |
| [perfect-docs](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/in-progress/perfect-docs/SKILL.md) | 规划库文档的入门、学习路径、指南与接口参考，核对示例和导出覆盖。 |
| [setup-ts-deep-modules](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/in-progress/setup-ts-deep-modules/SKILL.md) | 为 TypeScript 项目配置依赖约束，让外部只通过包入口访问实现。 |
| [software-factory](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/in-progress/software-factory/SKILL.md) | 统一自动化软件交付系统中任务、服务和运行方式的设计词汇。 |
| [writing-fragments](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/in-progress/writing-fragments/SKILL.md) | 从素材里挖掘可用片段，暂不定文章结构。 |
| [writing-beats](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/in-progress/writing-beats/SKILL.md) | 组织叙述中的认知顺序，让读者在需要某个概念前先认识它。 |
| [writing-shape](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/in-progress/writing-shape/SKILL.md) | 把原始材料按段落组织成文章。 |
