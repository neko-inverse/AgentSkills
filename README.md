# AgentSkills

个人 Agent 技能资源、智能体架构资料与提示词库。由 FlowUs「AIAgent」下的三篇文章整理，采用**分类阅读版 + 原始导出归档**，兼顾浏览、复制与追溯。

## 内容导航

| 入口 | 内容 | 收录范围 |
| --- | --- | --- |
| [技能资源目录](docs/skills/README.md) | 代码工程、总结汇报、地理定位、金融研究、电商营销 | 5 类、7 个资源 |
| [AI 智能体资料](docs/agents/README.md) | 拆分决策树、架构知识、自定义指令、Subagent 提示词 | 4 组资料 |
| [提示词库](prompts/README.md) | 回答规则、深度思考、生图、Agent 协作、输出风格 | 10 类、28 条 |
| [concise-direct](concise-direct/SKILL.md) | 本仓库已有的极简直答 Skill | 原文件和路径保持不变 |
| [来源归档与核对记录](sources/flowus/README.md) | 三篇用户导出原文及完整性说明 | 3 篇完整 Markdown |

## 仓库布局

```text
AgentSkills/
├── concise-direct/       # 现有可复用 Skill，保留原路径
├── docs/
│   ├── skills/           # 第三方技能资源索引
│   ├── agents/           # 4 组智能体资料的阅读版
│   └── MAINTENANCE.md    # 分类与维护约定
├── prompts/              # 10 类提示词及目录
├── sources/flowus/       # 3 篇原始导出 Markdown、清单与核对记录
└── scripts/              # 本地内容完整性检查
```

## 整理原则

- 全文保留：不以摘要代替原文，不删相近版本，不补写来源缺失内容。
- 结构清晰：技能索引、知识资料、提示词和可执行 Skill 分开；不把普通文章误装成 Skill。
- 可以追溯：原始 Markdown 与 ZIP 内对应文件逐字节比对，分类阅读版另作映射检查。
- 保留边界：资源收录不等于安装或效果背书，原文中的研究结论和模型样例不代表已验证事实。

## 本地检查

需要 Python 3.10 或更高版本，仅使用标准库：

```sh
python scripts/check_content.py
```

检查来源摘要、阅读版与原文对应关系、7 个技能资源、4 组资料、28 条提示词和本地文件链接。原始 ZIP 若仍在仓库根目录，还会与其中的 Markdown 逐字节核对。

维护方式见 [维护约定](docs/MAINTENANCE.md)。第三方内容保留来源和原有权利归属；本仓库未为归档资料另行授予统一许可证。
