# 第三方技能

[检索入口](../../FIND.md) · [自定义技能](../README.md) · [来源与取舍](来源核查-2026-12.md) · [快照与许可](snapshots/README.md)

先按问题选一项。**快照**指另存了原件；其余是链接与笔记。这里没有自动调用授权。需要软件本身看[工具目录](../../Tools/README.md)。

## 界面与网页

[界面设计与调试类](界面设计与调试类.md) · 下列均有快照。按完整 ID 定位，避免把两个提取入口混用。

| 任务与条件 | ID |
| --- | --- |
| 从源码、主题变量提取 DESIGN.md，不要求项目能运行 | `extract-design-md`（Stitch 原名 `stitch::extract-design-md`） |
| 只有获准访问的网址，要实测多页颜色、字体与间距 | `extract-design`（Dembrandt，不还原源码） |
| 保存失败、草稿恢复、撤销反馈；不是接口幂等 | `notifications-and-recovery` |
| 高频操作台、批量处理、持久筛选；不是营销首页 | `operational-expert-tool-ui` |
| 地图、图表与表格联动，同步选择 | `coordinated-data-views` |
| 标题长短不一时让价格、按钮对齐 | `repeated-component-alignment` |
| 中文输入法回车、弹窗、排序与浏览器兼容写法 | `modern-web-guidance` |
| 实测键盘焦点、读屏标签、无障碍树 | `a11y-debugging` |
| 首屏主图慢、最大内容绘制 LCP；不是点击卡顿 | `debug-optimize-lcp` |

## 工程与安全

[代码工程类](代码工程类.md) · [技术爬爬虾视频精选 14 项](视频精选-BV1vfyczoE7U.md) · 作者全集：[Matt 39](collections/mattpocock-skills.md) / [土豆姐 pstack 60 + 3](collections/pstack.md)。精选原件只存于全集。查版本看[清单](snapshots/index.json)的 `collection` 和 `entry`。

- 大改动漏审文件、评审覆盖率 → `open-code-review-delegate`（需 OCR CLI，不是文字识别）。
- 简化实现、控制范围 → Ponytail、Stop That Shit；对照假设与验收 → Karpathy Guidelines（`karpathy-guidelines`）。
- Matt Pocock / pstack：复述、追问、术语、规格、拆工单 → `in-your-own-words`、`grilling`（`grill-me`）、`reframe`、`sharpen`、`to-spec`、`to-tickets`。
- 验证、交接、通俗重说 → `create-verification-skill`、`handoff`、`bro`。
- 同名 `tdd`：Matt 公开行为测试 `matt-tdd` / pstack 缺陷复现 `pstack-tdd`。
- 防再犯、复盘、精简规则、重构 → `correct`、`retro`、`no-prose`、`improve-codebase-architecture`。
- 防御性报告、证据分级 → [安全审计类](安全审计类.md) · Cloudflare Security Audit，仅方法参考。

## 图解与配音

[图解与配音类](图解与配音类.md) · 两项均有快照。

- 长文转流程图、架构图、Mermaid 重绘 → `diagram-design`，不是直接生成可编辑 PPT。
- 口播、视频配音、转写字幕 → `voicestudio`，需要已有后端，另核实权重与声音授权。

## 其他专题

- 重点前置、低阅读负担 → [总结汇报类](总结汇报类.md) · i-have-adhd
- 照片、地形与地图线索 → [地理定位类](地理定位类.md) · geo-sleuth
- A 股公告、政策与市场反证 → [金融研究类](金融研究类.md) · A-Share-Catalyst-Lens
- 营销文案、SEO、转化与广告 → [电商营销类](电商营销类.md) · marketingskills
