# 状态、检查点与恢复

## 1. 状态边界

完整通道默认使用 `.agent-delivery/state.json`。宿主已有可靠任务/规格/证据系统时复用它，不建平行台账。状态文件只保存路径、ID、摘要、决策和引用，长日志与大型产物外置。

原则：

- 单工作区单写入者；多 Worker 通过外部事务型控制面协调，不能同时改写这个 JSON。
- 密钥、凭证、完整个人数据和大型日志不得写入状态。
- `init` 拒绝覆盖已有状态；已完成项目有新工作段时用 `reopen`。
- 脚本原子替换文件并检查结构与完成门，但不执行证据、不验证截图/日志真伪，也不证明业务结果。

## 2. 核心字段

| 字段 | 用途 |
|---|---|
| `project.title` / `project.goal` | 项目名与可观察目标 |
| `route` / `phase` / `status` | 完整通道、当前阶段、active/done |
| `next_action` | 恢复后唯一下一步；active 时必填 |
| `acceptance[]` | ID、行为描述、验证方法、是否关键 |
| `tasks[]` | ID、状态、依赖、关联验收项、回滚说明和备注 |
| `decisions[]` | 重要选择、理由、候选和取舍 |
| `evidence[]` | 验收项到命令/测试/截图/日志/回读的映射 |
| `approvals[]` | 高风险动作、精确范围与审批结论 |
| `blockers[]` | 开放或已解决阻塞 |
| `checkpoints[]` | 工作段进度、证据位置和下一步 |

阶段依次为 `discovery`、`specification`、`architecture`、`planning`、`implementation`、`verification`、`delivery`。允许根据证据回退。

`decisions` 同时登记用户已确认的稳定规则、重要选择和被否决方案，避免跨会话重复询问或反复推翻；记录适用范围和重新评审触发条件。新证据或范围变化时可重新评审，不得把模型猜测写成既定规则。偶发故障、需人跟进的开放事项用 `blockers`；高风险动作始终用 `approvals`，不以普通决策代替审批。

## 3. 常用命令

以下假定在项目根目录执行；将脚本路径替换为本 Skill 的实际安装路径。

```bash
python scripts/delivery_state.py init --root . --title "订单同步" --goal "订单在目标平台可回读且重复执行不重复创建"
python scripts/delivery_state.py status --root .
python scripts/delivery_state.py set-phase --root . --phase specification
```

添加验收项和任务：

```bash
python scripts/delivery_state.py add-acceptance --root . --id AC-001 \
  --text "有效订单创建后可在平台回读" --method "端到端创建并按业务键查询" --critical
python scripts/delivery_state.py add-task --root . --id T-001 \
  --title "打通最小订单创建与回读" --acceptance AC-001 --rollback "关闭开关并撤销测试记录"
python scripts/delivery_state.py update-task --root . --id T-001 --status in_progress
```

`add-task` 的 `--depends-on` 和 `--acceptance` 都接受多个值；依赖任务必须已经登记。例如：

```bash
python scripts/delivery_state.py add-task --root . --id T-002 \
  --title "验证重复提交" --depends-on T-001 --acceptance AC-001
```

记录证据、决策、阻塞和审批：

```bash
python scripts/delivery_state.py add-evidence --root . --acceptance AC-001 \
  --kind test --ref "tests/test_order.py::test_create_and_readback" --result passed
python scripts/delivery_state.py add-evidence --root . --acceptance AC-001 \
  --kind platform_readback --ref "run-2026-001/order-123" --result passed --independent
python scripts/delivery_state.py add-decision --root . --title "执行方式" \
  --choice "先单进程" --rationale "当前无真实并发需求" --alternatives "队列多 Worker"
python scripts/delivery_state.py add-blocker --root . --id B-001 --description "缺少沙箱权限"
python scripts/delivery_state.py resolve-blocker --root . --id B-001 --resolution "已取得最小只写权限"
python scripts/delivery_state.py request-approval --root . --id A-001 \
  --action "发布到生产" --scope "仅订单同步服务，单店灰度"
python scripts/delivery_state.py resolve-approval --root . --id A-001 --status approved --note "用户明确批准该范围"
```

证据 `--kind` 可选 `test`、`command`、`screenshot`、`log`、`platform_readback`、`manual_review`、`other`。`--independent` 只表示独立审查/验收来源，不能由实现者随意用来冒充独立验证。

## 4. 工作段检查点与恢复

每个工作段结束保存：

```bash
python scripts/delivery_state.py checkpoint --root . \
  --note "最小创建流程通过；证据见 tests 与 run-2026-001；暂无阻塞" \
  --next "独立复核重复提交和平台回读"
```

新会话按顺序恢复：

1. 读取项目规则、状态、最近检查点和未提交差异。
2. 核对当前目录、运行环境、依赖和外部服务是否已变化。
3. 运行最小冒烟检查，确认状态描述与真实系统一致。
4. 从 `next_action` 继续；若现场不符，先修正状态和诊断，不盲目重放外部写入。
5. 新工作段结束再更新检查点；不要从头重建项目。

## 5. 校验与完成

```bash
python scripts/delivery_state.py set-phase --root . --phase delivery
python scripts/delivery_state.py validate --root .
python scripts/delivery_state.py complete --root .
python scripts/delivery_state.py status --root --json
```

`validate` 检查必需字段、合法状态、唯一 ID、引用完整性、任务依赖环、任务完成、验收证据、关键项独立证据、阻塞、审批和 delivery 阶段。`complete` 只有在这些检查通过后才会写入 done。

校验失败时修复真实缺口；不得只修改状态来绕过。项目完成后出现新需求：

```bash
python scripts/delivery_state.py reopen --root . --phase implementation --next "验证新增需求并更新验收项"
```

需要程序化读取错误时：

```bash
python scripts/delivery_state.py validate --root . --json
```

退出码：`0` 成功，`1` 校验或完成门未通过，`2` 命令、文件或状态结构错误。
