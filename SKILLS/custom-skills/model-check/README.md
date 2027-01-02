# Model Check 3.0

用同一次请求的客户端记录查可见的转路由，用额外授权的数字题判断行为更接近哪个系列，再用固定任务对比表现。三种结果分别报告。服务商没有披露的静默换模仍可能无法确认。

保留整个 `model-check` 文件夹。宿主发现 [SKILL.md](SKILL.md) 后，可说“检查当前模型路由”或“测一轮指纹”。项目里的普通副本不会自动注册为全局技能。下面也可直接运行。示例从含有该文件夹的上一级项目目录执行。

## 先做免费检查

```powershell
python -I -B -X utf8 .\model-check\scripts\check.py status
python -I -B -X utf8 .\model-check\scripts\check.py selftest
```

第一条要在当前助手会话内执行，独立终端可能没有线程 ID。第二条离线跑 3 个公开对照，6.2 Astra 只报 Astra 是预期行为，两个引擎在这个版本上有分歧。

只读路由和能力题使用 Python 3.10+ 标准库。计算数字指纹还需可从 PATH 找到的 Node.js 22.13+，须支持 `--permission`。本机验证用 Python 3.14 和 Node.js 26.15。保留 assets 目录原始字节。加载时核对 SHA-256，无需 npm install、数据库服务或检测站账号。

## 原生 Codex 或 Mira 中的 Codex

**下面的主动命令会消耗模型额度。** 预期型号只参与比较，不改变实际请求。`preflight` 可单独验证临时线程隔离，会启动客户端，不发题。

```powershell
python -I -B -X utf8 .\model-check\scripts\check.py native quick --expect gpt-6.3-astra --confirm
```

默认 3 题，不保存。`deep` 分三组共 9 题。`ability` 只做 6 道能力题。`audit` 先做能力再做指纹，合计 9 题。每题单开临时线程。客户端设置一致仍无法保证和原对话使用同一个后端。遇到错误或重试通知立即停下。

### 分次测或从断点继续

仅在需要恢复且同意把数字和检测条件写到本机时这样运行。下面演示先发两题，离线检查，再获准补最后一题的过程。第一条需要一个尚不存在的新目录，第三条会新增一次提交。

```powershell
python -I -B -X utf8 .\model-check\scripts\check.py native quick --expect gpt-6.3-astra --confirm --budget 2 --checkpoint .\mc-round-01
python -I -B -X utf8 .\model-check\scripts\check.py replay .\mc-round-01
python -I -B -X utf8 .\model-check\scripts\check.py native quick --expect gpt-6.3-astra --confirm --resume .\mc-round-01 --budget 1
```

如果第二题失败、第一题保存成功，回放会显示一条有效回答。补齐需要再提交两道题，新增上限要在授权范围内。一个断点只能由一个进程操作。超过一小时、切换请求设置、客户端版本变化、文件损坏或不连续时无法续测。强制结束后如果残留 `.running`，只回放，不并发重启。校验和只能发现部分意外变动，不能验证样本来源。代理换账号或内部换线未必可见。

### 对比不同条件

- 固定题组用于主要判断。`--suite multi --seed 27` 在 11 种语言中组合题面，省略种子会自动生成并打印。`deep --suite context` 在中间三题前添加固定背景。两种额外题组未单独校准，最多报告系列。
- Windows 本机 CLIProxyAPI 的参数见 [技能入口](SKILL.md)。支持同样的 quick、deep、断点和题组。仅在自己的交互终端隐藏输入客户端密钥。不要在对话中提供 Key。
- `--save` 单独把完整组存到 `~/.model-check/history/`，用 `history` 看同条件对比。历史和断点均为明文本地文件，避免放入会同步的仓库。`replay` 也能读已保存的完整 JSON 或旧的三题 round.jsonl。回放按 3.0 算法重新评分。

## 不给网站密钥的手动检测

```powershell
python -I -B -X utf8 .\model-check\scripts\check.py prompts
python -I -B -X utf8 .\model-check\scripts\check.py manual .\1.txt .\2.txt .\3.txt --expect gpt-6.3-astra
```

两条命令本身都不发题。中间需要在获准测试的客户端分别新建空白会话作答，会用掉相应额度。按顺序把每条原始数字回答保存到一个 UTF-8 文本文件，不带题面、日志或其他文字。可以只导入前一或两条看初排。多语种时两条命令都加同一组 `--suite multi --seed 27`。没有核实外部题面时避免套用。

[核验方法与误判案例](references/evidence.md) · [两套引擎及数据的 MIT 许可](references/DUBIAS-LICENSE.txt)
