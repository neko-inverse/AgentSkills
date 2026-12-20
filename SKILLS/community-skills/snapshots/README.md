# 社区技能快照 · 2026-12-20

[按用途选](../README.md) · [文章与上游核查](../来源核查-2026-12.md) · [机器可读清单](index.json)

这里保存的是**待审核的原始资料**。每个 ZIP 只收一个完整技能子目录，保留原有相对路径与文件内容，另附仓库许可及相关声明。没有复制整个项目，也没有安装命令行工具、插件、服务或模型。ZIP 用于存档，不是宿主的一键安装包。查看时按清单内的 `entry` 定位原文；包内的命令、权限声明和联网要求不构成授权。

| 想解决的问题 | 快照 | 使用前要知道 |
| --- | --- | --- |
| 保存失败后怎么继续 | [notifications-and-recovery](notifications-and-recovery.zip) | 纯文字；确认产品真能恢复 |
| 高频批处理不丢操作范围 | [operational-expert-tool-ui](operational-expert-tool-ui.zip) | 纯文字；面向熟练用户 |
| 列表与地图、图表互相定位 | [coordinated-data-views](coordinated-data-views.zip) | 纯文字；两种视图需共享选择 |
| 标题长短不同，按钮仍能对齐 | [repeated-component-alignment](repeated-component-alignment.zip) | 纯文字；要能找回被截断的内容 |
| 从源码梳理设计规范 | [extract-design-md](extract-design-md.zip) | 原名 `stitch::extract-design-md`，部分宿主不接受此名称。只读源码与运行网址脚本是不同权限 |
| 实测网站字体、色值、间距 | [extract-design](extract-design.zip) | 另需 Dembrandt 引擎和浏览器 |
| 输入法、弹窗、表格与浏览器兼容 | [modern-web-guidance](modern-web-guidance.zip) | 可查包内指南；原版 CLI 另计 |
| 键盘、读屏、焦点问题 | [a11y-debugging](a11y-debugging.zip) | 需匹配的 Chrome DevTools MCP |
| 首屏主要内容出现得慢 | [debug-optimize-lcp](debug-optimize-lcp.zip) | 需匹配的 Chrome DevTools MCP |
| 把复杂关系画成可发布的图 | [diagram-design](diagram-design.zip) | 含脚本与 HTML；不是 PPT 生成器 |
| 大改动都审到哪些文件 | [open-code-review-delegate](open-code-review-delegate.zip) | 需 OCR CLI、Git 及宿主模型 |
| 批量旁白、转写、分段配音 | [voicestudio](voicestudio.zip) | 需后端、模型及相应用途许可 |

## 技术爬爬虾视频 · 14 项精选与 2 项补充

[按时间看演示与适用场景](../视频精选-BV1vfyczoE7U.md) · [作者全集另存](../collections/README.md)。以下单项 ZIP 均附各自的 MIT 许可，按视频表格顺序列出。与全集中的对应文件同源，不重复计算。

| 阶段 | 单项 ZIP |
| --- | --- |
| 需求设计 | [in-your-own-words](in-your-own-words.zip)、[grilling](grilling.zip)、[reframe](reframe.zip)、[sharpen](sharpen.zip)、[to-spec](to-spec.zip)、[to-tickets](to-tickets.zip) |
| 计划实施 | [create-verification-skill](create-verification-skill.zip)、[Matt 的 tdd](matt-tdd.zip)、[handoff](handoff.zip)、[bro](bro.zip) |
| 复盘审核 | [correct](correct.zip)、[retro](retro.zip)、[no-prose](no-prose.zip)、[improve-codebase-architecture](improve-codebase-architecture.zip) |
| 另外提到 | [grill-me 快捷入口](grill-me.zip)、[pstack 的 tdd](pstack-tdd.zip) |

## 版本与权限

`index.json` 是收藏清单，**不是 Find My Skill 的可执行白名单**。`queries` 是本地编写的中文检索线索，`exclude` 用于排除相近却不适合的任务，`conditions` 记录依赖和副作用。全部 `approved: false`，不能因命中、已下载或能打开而自动使用。没有批准记录时应当没有可自动调用的结果。

`source` + `commit` + `entry` 指向核对过的原件。`archive` 是本目录下文件名，`sha256` 针对整个 ZIP，`skill_files` 只数技能子目录中的文件，不计外加许可。更新时需另核提交、内容差异、依赖和授权。摘要只验证一致性，不保证运行安全；原文里的 `latest`、外部服务和模型没有被这份快照固定。

## 许可与来源

- [Dembrandt Skills](https://github.com/dembrandt/dembrandt-skills/tree/28a409aedbcc02eb0aed4931d4bee0004fd3560d/skills)：MIT。收 `skills/` 源条目，不重复收 `dist/`；正文中提及的其他指南不自动引入。
- [Stitch Skills](https://github.com/google-labs-code/stitch-skills/tree/10b1e077b1f59054af29a3bce87988741f4784e3/plugins/stitch-design/skills/extract-design-md) 与 [Open Code Review](https://github.com/alibaba/open-code-review/tree/0ec4f613d66e1d291b7d424f154235bebafc58bb/skills/open-code-review-delegate)：Apache-2.0。
- [Modern Web Guidance](https://github.com/GoogleChrome/modern-web-guidance/blob/f86bda736bdb4cf7391e097b74adb0c2c8b700d0/README.md)：代码 Apache-2.0，指南 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，附 `ATTRIBUTION.txt`。保留上游全部 217 份指南文件，其中两份内容相同。
- [Chrome DevTools MCP](https://github.com/ChromeDevTools/chrome-devtools-mcp/tree/a14ac44b81cbfbdd98be13913bcfa86859a15a2c/skills)：BSD-3-Clause。
- [Diagram Design](https://github.com/cathrynlavery/diagram-design/tree/95425ddeaa260935288e498ac36f1a8a7cbd90e6/skills/diagram-design)：MIT。另附隐私、第三方声明与 Tabler、Simple Icons、log-Z、Devicon 的许可文本，商标权不随之转移。
- [VoiceStudio](https://github.com/debpalash/VoiceStudio/blob/9a4bdeb85c02bdc60c7f1378c03da728a2177d3e/LICENSE-NOTICE.md)：随附 AGPL-3.0-only 和原始许可说明，不含权重或声音授权。
