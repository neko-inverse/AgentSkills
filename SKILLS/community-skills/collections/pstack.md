# Lauren Tan（Poteto，土豆姐）· pstack

**完整 `pstack/` 目录：60 个主技能入口，另有 3 个 Benny 自动化配套入口，共 643 个文件。** 2026-12-20 核对。[插件清单 0.15.51](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/.cursor-plugin/plugin.json)标明作者和主目录。保留 `pstack/` 路径、[MIT 许可](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/LICENSE)、文档、脚本和配套资料。仅作归档，无执行授权。

**按问题选**：想先听懂看 `bro`，需要恢复工作上下文看 `recall`；想验证一次改动看 `blast-radius` 或 `tdd`，需要项目长期验证流程看 `create-verification-skill`。主目录里的 `principle-*` 也是独立入口，下表单列但不重复计数。

**范围**：视频指向 `cursor/plugins` 中的 pstack，不是整个 Cursor 插件市场。[Claude Code 移植版](https://github.com/cursor/plugins/tree/6e5454d3122958dd6a90e7299668a37cf2440ec3/harness/pstack)由上游生成，有独立的调用名和适配规则，未重复收包。以下说明针对源目录，不保证其他宿主支持相同命令。

[固定上游](https://github.com/cursor/plugins/tree/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack) · [完整 ZIP](pstack.zip) · [版本清单](index.json) · [视频精选](../视频精选-BV1vfyczoE7U.md) · [社区目录](../README.md)

点击名称查看该提交的原文。**精选**对应片尾总表；**补充**是片中额外对比或提及的入口。其余条目来自仓库，不代表视频推荐。

## 工作方法 · 36

| 技能原文 | 用途与区别 |
| --- | --- |
| [poteto-help](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/poteto-help/SKILL.md) | 查询 pstack 的使用方法，按任务选技能、流程或原则。 |
| [setup-pstack](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/setup-pstack/SKILL.md) | 按角色设定模型和推理预算，可能写入长期生效的宿主规则。 |
| [poteto-mode](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/poteto-mode/SKILL.md) | 综合工作方式，组合工程原则、验证和协作；不是每次都要加载整套。 |
| [automate-me](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/automate-me/SKILL.md) | 把个人偏好整理成专属模式技能，可能创建或修改配置。 |
| [in-your-own-words](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/in-your-own-words/SKILL.md) **精选** | 用自己的话复述用户的目标和问题，检查是否听偏。 |
| [reframe](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/reframe/SKILL.md) **精选** | 从实际材料提炼 8–12 个有用的术语，解释区别，再据此重述需求。 |
| [sharpen](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/sharpen/SKILL.md) **精选** | 保持范围不变，补上关键步骤、原始材料、方法和外部验收依据。 |
| [bro](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/bro/SKILL.md) **精选** | 用简明口语重说上一条消息，不做全场复盘。 |
| [ketchup](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/ketchup/SKILL.md) | 汇总用户离开后这段对话里的进展和待决定事项。 |
| [ketchup-video](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/ketchup-video/SKILL.md) | 将进展做成短字幕视频，待决定事项另列文字。 |
| [recall](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/recall/SKILL.md) | 从获准的会话和当前项目状态还原工作背景；注意历史记录隐私。 |
| [reflect](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/reflect/SKILL.md) | 从当前对话提炼长期经验，定位到已有技能的具体修改。 |
| [how](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/how/SKILL.md) | 追踪子系统实际怎样工作，代码放哪一层、由谁负责。 |
| [why](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/why/SKILL.md) | 查有依据的设计动机、历史取舍和阈值来源，不只复述现状。 |
| [teach](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/teach/SKILL.md) | 结合 how 和 why 解释一项改动，与 Matt 的跨会话教学不同。 |
| [architect](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/architect/SKILL.md) | 先草拟类型、签名和模块边界，再对照实现调整设计。 |
| [figure-it-out](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/figure-it-out/SKILL.md) | 对没有现成流程的迁移或多阶段任务，拟定可核查的计划和假设验证记录。 |
| [show-me-your-work](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/show-me-your-work/SKILL.md) | 用本地 TSV 记录关键决定、理由、证据与结果，方便回查。 |
| [arena](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/arena/SKILL.md) | 让多个候选解决同一题，选基线并比较各自可取部分；需要额外模型预算。 |
| [swarm](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/swarm/SKILL.md) | 分派多路独立工作，收齐结果并汇总；注意成本和并发写入。 |
| [interrogate](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/interrogate/SKILL.md) | 以多种视角质疑变更与设计，要求每个结论都能举证。 |
| [blast-radius](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/blast-radius/SKILL.md) | 查差异以外的受影响调用者，并验证安全成立的关键条件。 |
| [benchmark-checklist](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/benchmark-checklist/SKILL.md) | 复查性能数字的瓶颈、误差、重复性和实际工作量。 |
| [tdd](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/tdd/SKILL.md) **补充** | 为有明确、低成本复现路径的缺陷先写失败测试。环境代价过高时说明限制。 |
| [create-verification-skill](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/create-verification-skill/SKILL.md) **精选** | 为具体应用生成能实际操作、收集证据的本地验证技能。 |
| [maintain-verification-skill](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/maintain-verification-skill/SKILL.md) | 复验已有验证流程和功能地图，查明哪些步骤过时；可能生成 PR。 |
| [create-formal-verification-skill](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/create-formal-verification-skill/SKILL.md) | 为高代价、常规测试难覆盖的逻辑建立项目专用形式化验证。 |
| [maintain-formal-verification-skill](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/maintain-formal-verification-skill/SKILL.md) | 代码变化后同步模型、性质与验证工具，再重跑对照。 |
| [statechart](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/statechart/SKILL.md) | 检查 TLA+ 模型或 Lean 4 证明，用 Mermaid 展示路径、依赖和缺口。 |
| [correct](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/correct/SKILL.md) **精选** | 针对重复错误，优先用架构、类型、检查和测试阻止复发。 |
| [no-comments](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/no-comments/SKILL.md) | 审查代码注释，保留有依据的约束，考虑改由代码强制执行。 |
| [no-prose](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/no-prose/SKILL.md) **精选** | 盘点给 Agent 的文字规则，用自动检查或有无对照判断保留哪些。 |
| [technical-writing](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/technical-writing/SKILL.md) | 按读者任务组织技术文档、RFC、README 和变更说明。 |
| [unslop](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/unslop/SKILL.md) | 去掉泛泛的 AI 腔，保留原意与必要细节。 |
| [typescript-best-practices](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/typescript-best-practices/SKILL.md) | 阅读或改动 TypeScript 和 TSX 时的语言实践。 |
| [make-bot-ui](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/make-bot-ui/SKILL.md) | 构建通过 webhook 唤起 Grok Bot 的界面，涉及密钥和网络暴露范围。 |

## 工程原则 · 24

| 技能原文 | 用途与区别 |
| --- | --- |
| [principle-attack-the-premise](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-attack-the-premise/SKILL.md) | 两个方案因同一前提失败时，先验证前提。 |
| [principle-boundary-discipline](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-boundary-discipline/SKILL.md) | 在外部边界验证输入和错误，内部逻辑保持清晰。 |
| [principle-build-the-lever](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-build-the-lever/SKILL.md) | 把重复操作或验证变成能复用的工具。 |
| [principle-encode-lessons-in-structure](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-encode-lessons-in-structure/SKILL.md) | 把反复提醒变成类型、元数据、脚本或自动检查。 |
| [principle-exhaust-the-design-space](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-exhaust-the-design-space/SKILL.md) | 无现成先例时，用几个小原型比较设计选择。 |
| [principle-experience-first](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-experience-first/SKILL.md) | 产品取舍以实际用户体验为先。 |
| [principle-explain-the-number](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-explain-the-number/SKILL.md) | 测量前先定义对象和瓶颈，避免拿无关数字证明效果。 |
| [principle-fix-root-causes](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-fix-root-causes/SKILL.md) | 追溯首次出错的位置，不用兜底隐藏症状。 |
| [principle-foundational-thinking](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-foundational-thinking/SKILL.md) | 先想清数据结构和共享状态，再定实现顺序。 |
| [principle-guard-the-context-window](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-guard-the-context-window/SKILL.md) | 约束长输出与重复读取，主上下文只留决策所需信息。 |
| [principle-laziness-protocol](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-laziness-protocol/SKILL.md) | 偏向删减和最小充分改动，避免凭空抽象。 |
| [principle-make-operations-idempotent](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-make-operations-idempotent/SKILL.md) | 让中断和重试后的操作收敛到同一结果。 |
| [principle-migrate-callers-then-delete-legacy-apis](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md) | 迁移完内部调用方再移除旧接口。 |
| [principle-minimize-reader-load](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-minimize-reader-load/SKILL.md) | 缩短读者追踪路径，减少隐式状态和单次包装。 |
| [principle-model-the-domain](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-model-the-domain/SKILL.md) | 用领域模型表达状态与重复出现的约束。 |
| [principle-never-block-on-the-human](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-never-block-on-the-human/SKILL.md) | 对可逆且已授权的事项自主判断，不能替代必要审批。 |
| [principle-outcome-oriented-execution](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-outcome-oriented-execution/SKILL.md) | 迁移按目标状态分阶段推进，避免维护短命过渡层。 |
| [principle-prove-it-works](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-prove-it-works/SKILL.md) | 用实际产物和真实行为验收，不只看编译或自报。 |
| [principle-redesign-from-first-principles](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-redesign-from-first-principles/SKILL.md) | 从新需求重新审视原设计，不盲目叠加补丁。 |
| [principle-separate-before-serializing-shared-state](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-separate-before-serializing-shared-state/SKILL.md) | 并发写入优先隔离，再考虑确需共享时的串行化。 |
| [principle-sequence-verifiable-units](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-sequence-verifiable-units/SKILL.md) | 多步改动按可独立核验的单元推进。 |
| [principle-subtract-before-you-add](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-subtract-before-you-add/SKILL.md) | 增加功能前先识别能清掉的冗余逻辑。 |
| [principle-test-behavior-not-implementation](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-test-behavior-not-implementation/SKILL.md) | 测可观察行为，让内部重构不破坏有效测试。 |
| [principle-type-system-discipline](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-type-system-discipline/SKILL.md) | 用类型排除非法状态并覆盖所有分支。 |

## Benny 自动化配套 · 3

| 技能原文 | 用途与区别 |
| --- | --- |
| [setup-benny](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/automations/benny/skills/setup-benny/SKILL.md) | 配置 Slack、工单、仓库、模型与预算；不是通用安装入口。 |
| [triage-issue-reports](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/automations/benny/skills/triage-issue-reports/SKILL.md) | 仅供 Benny 分诊自动化：核对 Slack 反馈、去重并路由工单。 |
| [reproduce-and-fix-issues](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/automations/benny/skills/reproduce-and-fix-issues/SKILL.md) | 仅供 Benny 复现自动化：在配置的应用环境对照修复前后证据，可能创建草稿 PR。 |
