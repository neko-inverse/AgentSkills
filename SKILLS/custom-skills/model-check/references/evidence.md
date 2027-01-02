# Model Check 3.0 核验依据

2027-01-02 核查。判断是否发生路由改变，最有价值的是这次主回复对应的服务端记录。数字指纹只能描述拿到的回答。六道固定任务只衡量这套任务的完成情况。如果三者不一致，报告各自的范围，保留矛盾。

## 同类站点的做法和取舍

- [ModelDial](https://modeldial.com/model-detector) 的 [开源声明](https://modeldial.com/fingerprint-v1/NOTICE.txt) 列出 lm-detector 主库和 ModelTrace 补充库。网页使用随机多语种题、两条起测、必要时再补一条，预期型号只用于对照。借鉴多语种、手动、分次采集、保存后恢复和两套评分分开展示。这里默认三题一次收齐，允许用户限制为一两题。任何补题都要看本次授权。网页的候选分类与本站本地实现有差异。
- [ModelTool](https://www.modeltool.cn/trace.html) 提供三道数字题及免密钥的手动模式，更新记录说明不同版本用过不同的开源库，部分数据来自 ModelTrace。[APIvs](https://apivs.si/tools/fingerprint) 也使用 ModelTrace。因此多个网站给出相同结果可能只是重复使用相同来源。3.0 不合并两个分数，不将它们相乘，也不按网站数投票。
- [Dubias 结果说明](https://lm.ikale.io/docs/results/) 讨论近邻版本、同一参考项的不同标签和库外情况。采用其公开评分代码、部分样本排序、序列筛查、近重复与参考重放检测。[ModelTrace](https://github.com/xqy2006/ModelTrace/tree/9dfc8ae9e6a162b5a7f27e088bf7db7e2ecca6ab) 提供含未知来源的第二种评分。两者都只在本机运行，不经过检测站的 API 转发或样本提交接口。网页配置与算法版本可能随时间变化。
- [IRIS](https://arxiv.org/abs/2607.20860) 讨论同名模型在不同提供商之间的输出差异。[黑盒模型替换研究](https://arxiv.org/abs/2504.04715) 提醒，细微替换和推理随机性都会限制回答检验。不同语言、提示词、推理强度、缓存、上下文、采样策略和工具权限也会改变结果。行为接近不足以确认权重或算力，行为有异也不能直接证明偷换。保留固定题作为基准，把多语种、背景对照单独列为探索结果。

## 数字指纹如何判读

1. 预期、响应标签和服务端标识仅进入报告。评分进程只收题长和数字序列。固定题每项要求在 1 到 355 内选整数，首组三条为 322、303、312，第二组为 294、325、297，第三组为 309、318、301。最后一组是首组的变体，没有同题公开验证。多语种从 11 种语言各 5 个模板按种子生成。背景实验用首组三题、加固定背景的相同三题、另一组三题。回答顺序和背景有混杂，不能由差异定位上下文阈值。
2. 只接受纯数字及指定分隔符。少于目标数的 90%、多于 110%、越界、过度机械或前 64 个数完全重复都会中止。合格样本取前 N 个数。输入规则比网站严格，覆盖率因此受限。已有有效回答可回放。原始输出已被处理的历史样本无法复核处理前的文本。
3. Dubias 用 90 个标签排名。检查序列形态、位置和数字偏好、近重复及与参考序列的重放。只有一两条时仅给初排。完整组还要核对每条单独排序和依次删掉一条的排序。分布异常、疑似重放、主排名首位库内相对分低于 0.75 或缺失、单条或删一条跨系列，均不归因。0.75 是保守的工程门槛，无法据此计算误报概率。
4. ModelTrace v6 复核 23 个 GPT 和 Claude 标签。按其平衡模式，候选须达到 0.46 并满足对次位和未知来源的比值要求，分别为 1.65 和 1.40。若覆盖主候选但拒绝归因，或认可其他系列，保留不确定。主候选未被复核库覆盖时最多报系列。GPT 只按明确的 Astra、Luna、Terra、Sol 分组，其他厂家按主库 family_name，范围可能较宽。两库对 6 Astra 和 6.1 Sol 的标注口径有别，不据此宣告跨系列切换。
5. 仅当两库均支持同一具体版本，三次单题和三次删一题也全部一致，才报告该版本的行为倾向。只在系列内分歧时最多判系列。多组必须一致才汇总，任一组证据不足不判单一型号。实验题组最多判系列。预期未入库时不判换模。指纹始终不能覆盖同一次请求的转路由证据。
6. 逐题断点使用单独的新目录、占用标记和原子替换。校验记录连续性、引擎版本、题组、种子、模式、请求配置及原生客户端版本。允许续测的时间窗是本地选择的一小时，无法保证该时段后端不变。每次仍须有新的题量上限。不能恢复未写入文件的回答。只载入自己保存的文件，摘要不是来源证明。

## 离线对照结果

用 [Dubias 公开实测文件](https://github.com/Ikaleio/dubias/blob/a83878c97a1f4a99168e02ad1b4f760ea99dde1e/holdout/samples.jsonl) 按型号和组别匹配题面及数量。188 个型号与组别组合中，170 个可按精确入库名及组别比较。其余 18 个排除在下表之外。两个版本都只比较相同合格输入。首位命中表示最高排名与公开标签相同，实际输出另行考虑是否应该保留判断。

| 每道题的选取方式 | 合格三题组 | 2.0 首位命中 | 3.0 首位命中 | 3.0 至少支持系列 | 其中支持具体版本 |
|---|---:|---:|---:|---:|---:|
| 最早记录，失败留在总分母 | 78/170 | 67/78 | 75/78 | 61/78 | 12/78 |
| 最后一条 accepted 记录 | 119/170 | 101/119 | 112/119 | 89/119 | 16/119 |

首次记录的 170 组中有 92 组缺少合格的完整输入。即便在其余 78 组里，仍有 17 组不支持系列、49 组仅支持系列。接受的系列和版本在此数据中未见与公开标签不符的情况。公开标签不等于后台真值。两行共享样本，后一行有补采选择偏差。样本参与开发与核对，不能作为独立认证或推算用户线路识别率。

- 6.3 Astra、6.2 Astra、5.6 Luna 各只有两组。6.3 和 Luna 的四组都支持对应版本。6.2 的两组主排名都命中，复核引擎却选 6.3，因此只报 Astra。另有两组标为 6 Sol 的回答，主排名都选 DeepSeek V4 Pro，3.0 均保留不确定。
- 由公开首组回答拼成的 12 组 Astra/Luna 混合样本全部未归到单一系列。两条 6.3 加一条 Luna 的其中一组，两套引擎都选 6.3，主排名库内相对分约 0.996，逐条检查才发现矛盾。6 组相邻 Astra 版本混合样本也都未判具体版本。
- 另取最后合格记录中主库未列的 OpenPangu 2.0 Flash 两组。主排名均错误指向 MiMo，最终都拒判。50 组固定种子的均匀随机数字也都未归因。仅覆盖这些反例，不能推断对未知模型、刻意伪装或低比例混用的检出率。
- 本地转换的 Dubias 引擎在 [21 个上游一致性用例](https://github.com/Ikaleio/dubias/blob/a83878c97a1f4a99168e02ad1b4f760ea99dde1e/sdk/conformance/analyze.json) 上的决策、排序和重放标记一致，逐项分差小于 0.000001。该项只验证上游计算复现，不验证用户线路。

## 代码来源与复核

- [Dubias 固定提交](https://github.com/Ikaleio/dubias/tree/a83878c97a1f4a99168e02ad1b4f760ea99dde1e) 的 `data/shared_detector.bin` 原样保存。`dubias.json` 提取 `data/unified_bank.json` 的必要元数据，`questions.json` 是按其多语种题生成器整理的模板。`shared/` 内 detector-codec、positional、replay、rerank、rerank-wasm、shared-detector 和 fingerprint-core 转为本地 ES 模块，去除 TypeScript 类型并调整导入路径。`reference.json` 保留 2.0 的固定题、公开对照和频率汇总，旧频率法只用于基准比较。两次所用原始 bank 和 holdout 文件哈希一致。
- [ModelTrace 固定提交](https://github.com/xqy2006/ModelTrace/tree/9dfc8ae9e6a162b5a7f27e088bf7db7e2ecca6ab) 的 `static/fingerprint-core.js` 和 `data/unified_bank.json` 分别原样保存为 `modeltrace.mjs` 和 `modeltrace.json`。两项目许可文件相同，见 [MIT 声明](DUBIAS-LICENSE.txt)。`run.mjs` 为本地包装。`assets/engines.json` 逐项列 SHA-256，清单摘要在 `scripts/rank.py`。固定文件做一致性检查，不自动联网更新。
- 在技能目录运行 `python -I -B -X utf8 -m unittest discover -s tests -q`。另将上述 Dubias 固定提交的 `holdout/samples.jsonl` 和 `sdk/conformance/analyze.json` 放在自选本地目录，运行 `python -I -B -X utf8 tests/evaluate_v3.py <samples.jsonl路径> <analyze.json路径>` 可复算主表和跨系列、随机、库外反例。两文件必须匹配固定摘要。相邻版本混合反例在 `tests/test_v3.py`。均不调模型服务。

## Codex 原生入口与 Mira

- 对照 Codex 0.180.0 的 [用量写入](https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/core/src/session/mod.rs#L6325-L6338) 和 [用量模型来源](https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/core/src/state/session.rs#L272-L282)。用量标签来自客户端的采样设置。只读入口按 CODEX_THREAD_ID 精确匹配一份 rollout，核对目录，限定最新轮次，排除工具文本和 guardian。按同一线程与轮次读取现有诊断库，只取白名单字段。日志缺失时不推断协议和认证。
- [WebSocket 客户端](https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/codex-api/src/endpoint/responses_websocket.rs#L1225-L1235) 可收到服务端型号。[不匹配处理](https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/core/src/session/mod.rs#L5286-L5320) 可能触发实时 model/rerouted，但[保存策略](https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/rollout/src/policy.rs#L199-L244) 不保证能在会话文件找回。工具只把同线程同轮次的服务报告或明确转路由计入证据。没有通知不排除静默替换。审核模型、缓冲模型、不带目标型号的警告和账户验证提示不计入。
- 原生测试通过已安装的 Codex App Server stdio 协议，每题一个[隔离临时线程](https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/app-server/README.md#isolated-dynamic-tools)。只支持现有 OpenAI 提供方、ChatGPT 登录和 Responses WebSocket。预检核实客户端目录、登录类型、模型、强度、服务层和隔离确认。运行时按临时线程和轮次接收明确的转路由事件，尝试再从诊断日志核对传输与服务报告。实际传输缺失时单独标注，已知发生变化时停止。环境或客户端不支持时不得自动改测代理。
- 测试依赖 Codex 自行认证，脚本不打开凭据文件、不写入登录设置。独立进程复用同一 Codex 目录和登录类型，不比对账号标识，不保证原对话的账号、流量分配、上下文或后端节点。只向模型提供固定指令与题目。宿主、服务和托管钩子仍可能有各自的留存、重试和额度规则。客户端实验协议升级后须重新预检。
- 原生记录 schema 2 存储时间、程序版本、入口条件、参考版本、逐题转路由、服务端报告、传输核验状态与数字或对错。与 schema 1 的代理记录和旧版三题分开。只有明确请求 --save 时才写入历史。原生 audit 分成两份可独立回放的记录。新一轮开始前仍需授权，不会后台连续采样。

## 路由：尽量贴近同一次请求

1. 优先看能对应同一时间、同一请求的供应商处理记录或明确的转路由通知。区分主回复、重试、工具、审核、摘要和后台辅助调用。若要请服务商复核，保留当时的时间、入口、请求型号、已脱敏的对应标识和问题描述，问的是“生成主回复的模型快照和是否回退”，不是“我选了什么”。不要公开认证头或整份会话。
2. Claude Code 的 `status` 按当前目录和 `CLAUDE_CODE_SESSION_ID` 精确定位主会话 JSONL，按消息 ID 去重，最多显示最近 20 条。别名和 `message.model` 不同可以是有意映射，两者相同也可能经过改写。没有会话环境变量、目录名被截短、从子目录启动或宿主使用另一套日志时，可能无法定位。不会自动找最近文件代替。
3. [Codex 的 SSE 解析](https://github.com/openai/codex/blob/main/codex-rs/codex-api/src/sse/responses.rs)读取 `openai-model` 等响应头；`ServerModel` 是服务端报告，不是权重证明。[CLIProxyAPI 转换层](https://github.com/router-for-me/CLIProxyAPI/blob/main/internal/translator/codex/claude/codex_claude_response.go)会将 `response.model` 写入 Claude 消息。维护者介绍过[别名改写](https://github.com/router-for-me/CLIProxyAPI/issues/7409)，[示例配置](https://github.com/router-for-me/CLIProxyAPI/blob/main/config.example.yaml)还允许代理重试并控制响应头传递。安装版本与具体配置未必相同。脚本只记录本机实际收到的这两个模型头 `openai-model` / `x-openai-model`，不假定它们直通或可信；缺失不是未回退的证据。
4. 主动请求在 Windows 通过 `127.0.0.1:<端口>/v1/messages` 发送，先后核对监听进程名和 PID。只允许本机 CLIProxyAPI，进程检查不是软件签名验证。非流式、无工具、无项目提示词，每题独立；指定的是客户端 `output_config.effort`，代理和上游可能转换或忽略。数字题单条 `max_tokens=8192`，能力题 4096；这不是实际费用。原聊天如果用了流式、长上下文、其他服务等级或会话黏性，就不是同一条件。代理自身的日志、配额与账号池不受本技能控制。

## 能力与历史

`ability` 的六题分别考筛选、代码跟踪、区间、约束、状态更新与组合。只比较去掉首尾空白后的最终答案；非空答案格式错也算未通过。若接口标明拒绝、截断或没有返回可见文字，立即停止，整轮无成绩。不运行模型给出的代码。用相同条件的 `ability --save` 记录做题目级对照；已有结果里题目从对变错才描述变化，先排除格式和环境差异。题量小，重复题可被记忆；不能证明智能、推理预算、可用上下文或真实工作效率下降。第一个成绩只是基线。

`history` 仅看 `~/.model-check/history/` 最近最多 100 份显式保存的记录，每组列最近 5 次。保存的是 UTC 完成时间、格式及参考版本、请求条件、逐条标签与允许的模型头、纯数字或题目对错。没有账号标识，不会证明同一账号；默认不开启，不自动上传、删除、轮询或修改客户端设置。需要复查一条时用 `replay`。不要发出密钥、令牌、完整日志、项目内容或个人路径。

## 研究依据与适用范围

- [基于排名的检验](https://arxiv.org/abs/2506.06975)要求能接触可信模型；[MeterPrint](https://arxiv.org/abs/2612.06667)结合计量与行为特征，单一 tokenizer 或代理计费值不等价于版本号。本技能不为此追加请求。
- [双账号对照](https://github.com/openai/codex/issues/71830)、[多配置报告](https://github.com/openai/codex/issues/71029)与[未复现替换的反例](https://community.openai.com/t/i-audited-whether-codex-silently-downgrades-me-the-server-holds-every-routing-control-and-the-client-is-structurally-blind-to-it/1403646)是用户观察，不是供应商最终裁定。[日文实测](https://zenn.dev/kaz_hira/articles/codex-model-effort-measured)也展示相同通过数可能对应不同 token 消耗。
- [OpenAI 评测说明](https://openai.com/index/trustworthy-third-party-evaluations-foundations/)与 [Anthropic 评测实践](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)：固定条件、独立试次与可执行评分。使用前确认所在服务允许的测试与预算，不能由本机代理可用推定上游授权；参见 [个人条款](https://openai.com/policies/terms-of-use/)与[服务协议](https://openai.com/policies/services-agreement/)。
- 封装遵循 [Agent Skills](https://agentskills.io/specification) 和 [Claude Code Skills](https://code.claude.com/docs/en/skills)。2.0 频率基线的离线复现方法为 `tests/build_reference.py` 接收原始 bank、samples 和新输出文件三个位置参数；`tests/evaluate.py` 接收同版本 samples。两者校验固定 SHA-256，不联网、不运行所读数据。换库后需重校验门槛和历史版本，不能只替换文件。
