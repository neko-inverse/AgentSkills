# 模型核验：怎样读结果

核查日期：2026-12-31。方法 v1，固定使用 2026-12-30 的 90 标签参考库。**工具能发现值得核查的差异，不能鉴定服务端实际加载的权重。** 它不提供供应商后台访问、计费审计或算力监测。

## 路由：尽量贴近同一次请求

1. 优先看能对应同一时间、同一请求的供应商处理记录或明确的转路由通知。区分主回复、重试、工具、审核、摘要和后台辅助调用。若要请服务商复核，保留当时的时间、入口、请求型号、已脱敏的对应标识和问题描述，问的是“生成主回复的模型快照和是否回退”，不是“我选了什么”。不要公开认证头或整份会话。
2. `status` 仅尝试按当前目录和 `CLAUDE_CODE_SESSION_ID` 精确定位 Claude Code 主会话 JSONL，按消息 ID 去重，最多显示最近 20 条；不导出内容。别名和 `message.model` 不同可以是有意映射；二者相同也可能经过改写。没有会话环境变量、目录名过长被客户端截短、从子目录启动或宿主使用另一套日志时，可能无法定位。不会自动找一个最近文件代替。独立终端运行 `status` 通常拿不到会话 ID。
3. [Codex 的 SSE 解析](https://github.com/openai/codex/blob/main/codex-rs/codex-api/src/sse/responses.rs)读取 `openai-model` 等响应头；`ServerModel` 是服务端报告，不是权重证明。[CLIProxyAPI 转换层](https://github.com/router-for-me/CLIProxyAPI/blob/main/internal/translator/codex/claude/codex_claude_response.go)会将 `response.model` 写入 Claude 消息。维护者介绍过[别名改写](https://github.com/router-for-me/CLIProxyAPI/issues/7409)，[示例配置](https://github.com/router-for-me/CLIProxyAPI/blob/main/config.example.yaml)还允许代理重试并控制响应头传递。安装版本与具体配置未必相同。脚本只记录本机实际收到的这两个模型头 `openai-model` / `x-openai-model`，不假定它们直通或可信；缺失不是未回退的证据。
4. 主动请求在 Windows 通过 `127.0.0.1:<端口>/v1/messages` 发送，先后核对监听进程名和 PID。只允许本机 CLIProxyAPI，进程检查不是软件签名验证。非流式、无工具、无项目提示词，每题独立；指定的是客户端 `output_config.effort`，代理和上游可能转换或忽略。数字题单条 `max_tokens=8192`，能力题 4096；这不是实际费用。原聊天如果用了流式、长上下文、其他服务等级或会话黏性，就不是同一条件。代理自身的日志、配额与账号池不受本技能控制。

## 指纹：为什么有排名还会说不确定

- 来源：[Dubias 固定版本](https://github.com/Ikaleio/dubias/tree/4c8cc81a3c9ca58a08b5129bd63ec5dfa2a5718c)的 `data/unified_bank.json` 和 `holdout/samples.jsonl`，按 [MIT](DUBIAS-LICENSE.txt) 保留声明。只带汇总计数、内部参考线、固定题与公开对照，不运行下载的程序。**不是 Dubias 官方 SDK**，不能套用其置信度和准确率。作者也明确[仅对库内模型排序](https://github.com/Ikaleio/dubias/blob/main/docs/content/docs/disclaimer.mdx)。6.2、6.3 Astra 的参考各 108 条，来源为 OpenRouter/OpenAI；5.6 Luna 为 OpenAI direct 36 条。不同供应渠道本身就可能造成差异。
- 每题要求在 1–355 中直接选整数，三条合并。第一轮为 322、303、312；第二轮为 294、325、297；第三轮为首轮题面的变体 309、318、301。快速就是第一轮。第三轮没有独立的对应公开测试，三轮也不是统计独立的保证。相同提示可能被缓存或被区别路由，不推算替换率。
- 仅收纯数字和规定分隔符。保留前 N 个，少于 90%、多于 110%、越界、过度重复或明显等差时拒绝整轮。前 64 个数完全相同的两条也拒绝。规则宁可漏检，不会接着付费补齐。旧版回放只能检查已保存的数字，无法检查保存前是否曾截取或过滤。旧 `round.jsonl` 必须是三组交替的 `attempt/expected` 与 `sample/model/numbers`，**不要传聊天记录或原始 HTTP 日志**。
- 对每个模型先求 355 个数字的频率，再减去各型号等权均值并归一化。样本向量做同样处理后算余弦。负分表示相对均值的偏好方向相反，不是负概率。另用每题等权、开平方后的频率重新排名，并按顺序去掉每一道题重排。这些是同一批数据的敏感性检查，不是新的独立证据。
- 内部参考线：每个型号用固定种子 108 打乱参考回答，按三个一组留出，同时重算该型号和全库中心；取留出相似度排序中下标 `floor(0.05×(组数−1))` 的值，且最低用 0.20。下限、组间分差和下述门槛都是保守的工程选择，不是置信区间、显著性或受控误报率。
- 只合并 GPT 型号明确标有的 Astra、Luna、Terra、Sol 各自版本；其他标签单列，不宣称能鉴别每个近邻版本。系列至少有一个候选过自身参考线；三个去一结果和平方根复核都要与首位同系列，至少两条单题首位同系列，与最强外系列分差至少 0.03。若单题异向首位 ≥0.30 且领先本系列 ≥0.12，也拒判。首位自己不过线或去一翻转，不读作版本结论。预期不在库时不判替换。多轮只要有一轮不确定或各轮不一致，就保留矛盾，不多数投票。

## 实测到的边界

下面是参考标签对照，**不是任何用户线路的准确率**。在同一固定公开样本文件中，仅计名称精确入库的两组题，170 组符合条件，另 18 组不纳入。按模型、组别与题面匹配，三条都要符合输入检查。对照参与了方法开发，不是独立的第三方认证。

| 每道题选取方式 | 合格三条组 | 具体型号排第一且与标签一致 | 通过系列判定 | 通过者与分组标签相符 |
|---|---:|---:|---:|---:|
| 文件中最早记录，失败也保留在分母 | 78/170 | 67/78 | 46/78 | 46/46 |
| 各题最后一条标为 accepted 的记录 | 119/170 | 101/119 | 70/119 | 68/70 |

这些不是两批独立实验。第二种有补采选择偏差，还可能跨时间拼组，不应据此推算真实请求成功率。两组标成 `gpt-6-sol` 的回答都被判得更像 `deepseek-v4-pro`；原因未知。**连续两次相同也不证明换模。** 6.2 Astra、6.3 Astra、5.6 Luna 各只有两个同题公开对照组，不能外推到所有配置。以公开三组首轮样本拼成的 12 个 Astra/Luna 混合例和 50 组确定种子的均匀随机数是合成反例，不等于真实混合线路。

## 能力与历史

`ability` 的六题分别考筛选、代码跟踪、区间、约束、状态更新与组合。只比较去掉首尾空白后的最终答案；非空答案格式错也算未通过。若接口标明拒绝、截断或没有返回可见文字，立即停止，整轮无成绩。不运行模型给出的代码。用相同条件的 `ability --save` 记录做题目级对照；已有结果里题目从对变错才描述变化，先排除格式和环境差异。题量小，重复题可被记忆；不能证明智能、推理预算、可用上下文或真实工作效率下降。第一个成绩只是基线。

`history` 仅看 `~/.model-check/history/` 最近最多 100 份显式保存的记录，每组列最近 5 次。保存的是 UTC 完成时间、格式及参考版本、请求条件、逐条标签与允许的模型头、纯数字或题目对错。没有账号标识，不会证明同一账号；默认不开启，不自动上传、删除、轮询或修改客户端设置。需要复查一条时用 `replay`。不要发出密钥、令牌、完整日志、项目内容或个人路径。

## 研究依据与适用范围

- [IRIS](https://arxiv.org/abs/2607.20860) 发现相同名义模型跨提供方也能产生显著差异；[DFA](https://arxiv.org/abs/2610.37086) 需要可信参考与多次采样。不能把论文中数百请求的统计保证移到三条短测上。[黑盒替换研究](https://arxiv.org/abs/2504.04715)讨论了细微替换和推理非确定性的局限。
- [基于排名的检验](https://arxiv.org/abs/2506.06975)要求能接触可信模型；[MeterPrint](https://arxiv.org/abs/2612.06667)结合计量与行为特征，单一 tokenizer 或代理计费值不等价于版本号。本技能不为此追加请求。
- [双账号对照](https://github.com/openai/codex/issues/71830)、[多配置报告](https://github.com/openai/codex/issues/71029)与[未复现替换的反例](https://community.openai.com/t/i-audited-whether-codex-silently-downgrades-me-the-server-holds-every-routing-control-and-the-client-is-structurally-blind-to-it/1403646)是用户观察，不是供应商最终裁定。[日文实测](https://zenn.dev/kaz_hira/articles/codex-model-effort-measured)也展示相同通过数可能对应不同 token 消耗。
- [OpenAI 评测说明](https://openai.com/index/trustworthy-third-party-evaluations-foundations/)与 [Anthropic 评测实践](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)：固定条件、独立试次与可执行评分。使用前确认所在服务允许的测试与预算，不能由本机代理可用推定上游授权；参见 [个人条款](https://openai.com/policies/terms-of-use/)与[服务协议](https://openai.com/policies/services-agreement/)。
- 封装遵循 [Agent Skills](https://agentskills.io/specification) 和 [Claude Code Skills](https://code.claude.com/docs/en/skills)。离线复现：`tests/build_reference.py` 接收原始 bank、samples 和新输出文件三个位置参数；`tests/evaluate.py` 接收同版本 samples。两者校验固定 SHA-256，不联网、不运行所读数据。换库后需重校验门槛和历史版本，不能只替换文件。
