# Model Check ｜ 我这次用到的是什么模型？

优先查记录，必要时才花额度发题。能看出探针表现是否明显偏向别的系列，不能透过代理证明上游加载的权重。**命令中的请求别名是实际入口，预期型号是你要验证的目标，两者可以不同。**

## 使用入口

这是完整的 `model-check` 技能文件夹。安装到 Claude Code 时保留整个文件夹，个人技能放在 `~/.claude/skills/model-check/`，只在某项目使用则放到该项目的 `.claude/skills/model-check/`。确认 `SKILL.md` 就在这个目录下，不要多套一层。发现同名技能时先比较，不要直接覆盖。无需安装 Python 包或改客户端设置。使用 Python 3.10 或更高版本。

| 安装后输入 | 得到什么 |
|---|---|
| `/model-check` | 只读看当前主会话的请求名、响应标签和能拿到的模型头。没有证据就说缺失。 |
| `/model-check quick` | 明确要实测当前线路：最多 3 条数字题，查看相似度、分开看和去掉一题后会不会翻转。 |
| `/model-check deep` | 最多 9 条数字题，保留每轮分歧。不是先测 3 条再测 9 条。 |
| `/model-check ability --save` | 最多 6 道小题，本机保存每题对错，供以后同条件比较。不是智商分或算力表。 |
| `/model-check history` | 只比较主动加了 `--save` 的本机历史。快速和深度也支持保存。 |
| `/model-check replay 路径` | 对本技能保存的 JSON 或早期三题版 `round.jsonl` 离线复算。旧版可补 `--expect gpt-6.3-astra`。 |
| `/model-check selftest` | 只用三组已知公开答案验证程序。不是你当前账号的检测。 |

**实测前**，确认要测的确实是终端显示的端口和别名，只对已获准的服务进行。当前主动模式支持 Windows 的本机 CLIProxyAPI，使用非流式 `/v1/messages`。在终端出现隐藏输入提示后，输入代理的**客户端密钥**，不要输入管理密钥、账号密码或上游令牌，不要把密钥贴到聊天里。空回车取消。每次单独授权。脚本不保留密钥，不打开代理或 Claude 的设置，不发送聊天内容，不自动重试，不把数据传给指纹网站。代理如何分配账号、记日志和重试由它自己决定。

## 不安装也能先试

在包含 `model-check` 文件夹的目录，下面这条 PowerShell 命令只用公开数据、不会发请求：

```powershell
python -I -X utf8 .\model-check\scripts\check.py selftest
```

要实测，先把示例别名 `my-astra-alias` 换成客户端实际请求的名称，再核对 `--expect`（预期上游）、`--effort`（请求强度）和 `--port`（本机端口）。**输入密钥后会消耗额度，最多 3 条。** 它只能检测此刻新发出的请求，不能追溯以前的回复。

```powershell
python -I -X utf8 .\model-check\scripts\check.py quick --alias my-astra-alias --expect gpt-6.3-astra --effort high --port 8317
```

[证据与误判案例](references/evidence.md) · [技能入口](SKILL.md) · [Dubias 数据许可](references/DUBIAS-LICENSE.txt)
