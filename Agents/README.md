# Agents · 智能体知识库

## 架构设计

- [智能体拆分决策树](architecture/智能体拆分决策树.md)用于判断何时拆分任务，以及按什么维度划分职责。
- [架构设计知识体系](architecture/AI智能体架构设计的系统性知识体系.md)收录原文 12 个部分，涵盖执行拓扑、工具选择、记忆、通信、护栏，以及选品和上架案例。
- [SuperAgent（SA）系统搭建全记录](architecture/用一台%20Mac%20+%20无人值守%20Claude%20跑五个电商店铺：SuperAgent（SA）系统搭建全记录.md)记录一台 Mac 与无人值守 Claude Code 支撑五个电商店铺的完整实践，附 9 张架构与流程图。
- [Mac 主控 + EC2 执行机：SQS 架构设计](architecture/Mac%20主控%20+%20EC2%20执行机：SQS%20架构设计.md)说明任务队列、故障接管、DynamoDB 共用记录、实施步骤与费用，附 2 张架构图。
- [自主项目交付系统搭建手册](architecture/自主项目交付系统搭建手册.md)提供可交给 Coding Agent 施工的技术规格，包含参考架构、现成组件组合、自研备用方案、部署安全、34 项验收用例与施工提示词。
- [开物机杼 · The Loom of Creation](https://github.com/neko-inverse/Loom-of-Creation)（私有，需访问权限）：想把一个需求做成能独立运行的系统时，把工作规则交给 AI。它按任务设计操作规程、程序或人机协作流程。成品不依赖母系统，无需安装 Skill。

## 研究与实验

- [Harness²：怎样判断一条经验值得复用？](research/Harness2.md) 对照候选做法、经验库消融和选错方案的反例。研究笔记，不是可安装技能。

## Codex 实践

- [自定义指令](codex/Codex%20系统提示词（自定义指令）.md)包含中文回复、敏感信息保护、编码前澄清与结果验证等约定。
- [Subagent 使用样例](codex/Codex使用Subagent.md)给出创建子智能体和分配任务的提示词。

[仓库首页](../README.md) · [FlowUs 导出原文](../.archive/flowus/AI智能体.md)
