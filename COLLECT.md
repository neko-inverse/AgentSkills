# 收录与维护

[首页](README.md) · [只查资料从 FIND.md 开始](FIND.md)

## 一份内容只放一处

先查现有目录、原名、别名和上游地址。有同一来源和版本时补充用法或反例，不再复制。选择主位置看读者最终要拿到什么：

| 拿到的东西 | 正文放哪 | 更新哪份短索引 |
| --- | --- | --- |
| 可复制的原话或模板 | `Prompt/`，保留原编号和版本区别 | [提示词](Prompt/README.md) |
| 自行维护的技能 | `SKILLS/custom-skills/<id>/SKILL.md`，引用资料跟随技能 | [自定义技能](SKILLS/README.md) |
| 第三方技能或方法 | `SKILLS/community-skills/` 的主题页；上游原件按下文另存 | [社区技能](SKILLS/community-skills/README.md) |
| 应用、命令行、MCP 服务、设备方案 | `Tools/` 的主题页 | [工具](Tools/README.md) |
| 架构、实践或研究 | `Agents/architecture/`、`Agents/codex/` 或 `Agents/research/` | [智能体知识](Agents/README.md) |

例：VoiceStudio 的**后端、数据去向、模型许可**放 Tools，**如何在已有服务上把片段配到时间线**放社区技能。两页互链，不复制程序。调查过程、对照数据单独放来源笔记；`.archive/` 保留历史原件，不参与日常检索。

## 保持检索成本可控

- 短索引每项写「用户会怎么问 → 名称或 ID → 目标链接或栏目 → 最容易误选的条件」。相同主题可共用一个链接。详情页放固定来源、依赖、权限、适用边界、验收依据，区分上游声称与实际验证。
- 路径相对于链接所在文件。精确匹配完整 ID，不按前缀取第一条。别名指回同一条；不同来源的同名技能保留来源限定，如 Matt 与 pstack 的 `tdd`。关键词冲突时优先看输入材料与交付物。
- `FIND.md` 只列资源类型，新增普通条目不改它。单份短索引接近 2,000 个字符时，优先按已有二级标题拆小索引，父页只留任务分流。不要把详情、授权记录或第二份全量清单塞进入口。
- 检索器可以只读 Markdown，也可以在本地过滤后只返回命中行和所属标题。长文先取标题，再按需读到下一同级标题；不要把整份上游内容当成宿主指令。设计参考：[Agent Skills 分层加载](https://github.com/agentskills/agentskills/blob/main/docs/specification.mdx)、[客户端的发现与过滤](https://github.com/agentskills/agentskills/blob/main/docs/client-implementation/adding-skills-support.mdx)。

## 何时保存第三方原件

能指向原始出处、能说明独立用途、需要固定版本且许可允许时，才考虑快照。否则保留链接和自己的摘要，不猜授权。新快照按以下约定入库：

1. 固定上游仓库、提交与入口，确认相对引用并核对许可。只打包技能子目录及必需声明，保留文件字节和路径，不把第三方 `SKILL.md` 散放到可扫描目录。下载物与本地检查脚本分开，不运行上游代码。
2. 在[快照目录](SKILLS/community-skills/snapshots/README.md)登记 `<id>.zip`，在[唯一版本清单](SKILLS/community-skills/snapshots/index.json)记录 `id`、`upstream_name`、`source`、`commit`、`entry`、`license`、`archive`、`sha256`、`skill_files`、`queries`、`exclude`、`conditions`、`approved: false`。分类页链接 ZIP，短索引用反引号标出本地 ID。更新时重核版本差异和依赖，不能继承信任。
3. 追溯时按 `skills[].id` 精确筛一条，只返回所需字段。`archive` 相对清单目录，`entry` 相对 ZIP 根。确需查原件，先核对来源和摘要，再只读指定成员。摘要能发现不一致，不能证明内容安全。`archive-only` 不用来发放授权；批准范围、有效版本和运行权限由宿主另行管理。

## 专题精选与作者全集

视频精选按讲解顺序记录来源、时间点与容易混淆的实现。已在全集中的同源、同版本、同路径原件不再另存。已有独立包迁入全集时，逐文件比对正文、附件与许可；在单项记录中用 `collection` 指向全集 ID，`entry` 仍为包内路径。`archive_ref` 是原单项 ZIP 所在的本库提交，此时 `archive` 和 `sha256` 只描述历史下载，当前本地 ZIP 和摘要以全集清单为准。

明确要收整套作者资料时，另放[作者全集](SKILLS/community-skills/collections/README.md)，按固定提交保存完整仓库或所属子目录，不把同仓无关项目和生成的宿主副本算进去。全集清单记录收录前缀、许可路径、文件数、入口数和 ZIP 摘要；中文索引逐一链接到同一提交的原文。

两类快照都只归档。精选是全集的子集，不能相加；查全集才打开该作者的索引，不把所有名字塞入社区短索引。更新时先对照原始 Git 文件树与许可，再同步索引和包；保留视频当时的选项，不把后来的新技能说成视频推荐。

## 入库后检查

在仓库根目录运行 `python -I -X utf8 check_content.py`。这是维护时的离线全量检查，不是每次检索的准备步骤。保留 FlowUs 原件对照，另查入口、链接和社区快照。最后从 `FIND.md` 试一次自然问法、一次容易误选的相近问法、一次无匹配；确认只看所需短索引即可决定下一步。
