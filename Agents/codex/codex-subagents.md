[返回智能体目录](../README.md) · [查看导出原文](../../.archive/flowus/agents.md)

> 整理说明：这是来源中的提示词样例，不是已验证的配置文件；模型名称、可用性及配置格式需在实际使用前核实。本次未安装或执行样例。

# Codex使用Subagent

直接把下面这段复制给 Codex。

•   请帮我创建一个名为 luna_worker 的自定义 Subagent。

•   放在 ~/.codex/agents/luna_worker.toml

•   要求使用 gpt-5.6-luna

•   model_reasoning_effort 使用 medium

•   它主要负责代码搜索、文件阅读、日志整理、

•   独立测试和其他边界明确的子任务。

•   不要让它在负责最终架构决策。

•   请按照当前 Codex 官方 custom agent 配置要求，

•   自动补齐 name、description 和 developer_instructions。

•   创建完成后检查 Codex 是否已经识别 luna_worker，

•   并告诉我结果。

•   不要修改当前项目的业务代码。

建好以后，真正干活的时候再复制这一句。

•   把这个任务拆开。

•   需要复杂判断和最终决策的部分由主 Agent 完成。

•   代码搜索、文件阅读、日志分析、独立测试等

•   边界明确且可以并行完成的工作，

•   尽量交给 luna_worker。

•   等待所有子 Agent 返回后再统一判断和汇总。
