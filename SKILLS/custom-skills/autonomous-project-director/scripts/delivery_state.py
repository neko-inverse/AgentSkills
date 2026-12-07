#!/usr/bin/env python3
"""Persist and validate an autonomous project's delivery state.

Standard library only. This tool validates state and evidence mappings; it does
not execute evidence or prove that a claimed result is authentic.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1
PHASES = (
    "discovery",
    "specification",
    "architecture",
    "planning",
    "implementation",
    "verification",
    "delivery",
)
TASK_STATUSES = ("pending", "in_progress", "done")
APPROVAL_STATUSES = ("pending", "approved", "rejected", "not_required")
EVIDENCE_RESULTS = ("passed", "failed")
EVIDENCE_KINDS = (
    "test",
    "command",
    "screenshot",
    "log",
    "platform_readback",
    "manual_review",
    "other",
)
ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")


class StateError(Exception):
    """A user-correctable state or command error."""


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace(
        "+00:00", "Z"
    )


def state_path(root: str) -> Path:
    return Path(root).expanduser().resolve() / ".agent-delivery" / "state.json"


def require_text(value: str, label: str) -> str:
    value = value.strip()
    if not value:
        raise StateError(f"{label}不能为空")
    return value


def require_id(value: str, label: str = "ID") -> str:
    value = require_text(value, label)
    if not ID_PATTERN.fullmatch(value):
        raise StateError(
            f"{label} {value!r} 无效；仅允许字母、数字、点、下划线、连字符，最长 64 字符"
        )
    return value


def load_state(root: str) -> dict[str, Any]:
    path = state_path(root)
    if not path.is_file():
        raise StateError(f"找不到状态文件：{path}；先运行 init")
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise StateError(f"状态 JSON 无法解析：第 {exc.lineno} 行第 {exc.colno} 列：{exc.msg}") from exc
    except OSError as exc:
        raise StateError(f"无法读取状态文件：{exc}") from exc
    if not isinstance(state, dict):
        raise StateError("状态文件顶层必须是 JSON 对象")
    return state


def save_state(root: str, state: dict[str, Any]) -> Path:
    path = state_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    state["updated_at"] = now()
    temporary = path.with_name(path.name + ".tmp")
    try:
        temporary.write_text(
            json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        os.replace(temporary, path)
    except OSError as exc:
        raise StateError(f"无法写入状态文件：{exc}") from exc
    return path


def ensure_editable(state: dict[str, Any]) -> None:
    if state.get("status") == "done":
        raise StateError("项目已 done；有新工作段时使用 reopen，不要直接改写完成记录")


def records(state: dict[str, Any], key: str) -> list[dict[str, Any]]:
    value = state.get(key, [])
    if not isinstance(value, list):
        raise StateError(f"字段 {key} 必须是数组")
    if not all(isinstance(item, dict) for item in value):
        raise StateError(f"字段 {key} 的每一项都必须是对象")
    return value


def find_record(state: dict[str, Any], key: str, record_id: str) -> dict[str, Any]:
    for item in records(state, key):
        if item.get("id") == record_id:
            return item
    raise StateError(f"{key} 中找不到 {record_id}")


def ensure_new_id(state: dict[str, Any], key: str, record_id: str) -> str:
    require_id(record_id)
    for item in records(state, key):
        if item.get("id") == record_id:
            raise StateError(f"{key} 中已存在 {record_id}")
    return record_id


def next_id(state: dict[str, Any], key: str, prefix: str) -> str:
    used = {str(item.get("id", "")) for item in records(state, key)}
    number = 1
    while f"{prefix}-{number:03d}" in used:
        number += 1
    return f"{prefix}-{number:03d}"


def cmd_init(args: argparse.Namespace) -> int:
    path = state_path(args.root)
    if path.exists():
        raise StateError(f"状态文件已存在：{path}；不要覆盖，使用 status/reopen 恢复")
    timestamp = now()
    state = {
        "schema_version": SCHEMA_VERSION,
        "project": {
            "title": require_text(args.title, "项目名"),
            "goal": require_text(args.goal, "目标"),
        },
        "route": "full",
        "phase": "discovery",
        "status": "active",
        "next_action": "完成发现：确认现状、约束、授权边界和验收条件",
        "acceptance": [],
        "tasks": [],
        "decisions": [],
        "approvals": [],
        "blockers": [],
        "evidence": [],
        "checkpoints": [],
        "created_at": timestamp,
        "updated_at": timestamp,
    }
    save_state(args.root, state)
    print(f"已初始化：{path}")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    state = load_state(args.root)
    if args.json:
        print(json.dumps(state, ensure_ascii=False, indent=2))
        return 0
    project = state.get("project", {})
    acceptance = records(state, "acceptance")
    evidence = records(state, "evidence")
    tasks = records(state, "tasks")
    print(f"项目：{project.get('title', '')}")
    print(f"目标：{project.get('goal', '')}")
    print(f"状态：{state.get('status')}｜阶段：{state.get('phase')}｜通道：{state.get('route')}")
    print(f"下一步：{state.get('next_action') or '无'}")
    print(f"任务：{len(tasks)}｜验收项：{len(acceptance)}｜证据：{len(evidence)}")
    for task in tasks:
        print(f"- {task.get('id')} [{task.get('status')}] {task.get('title')}")
    for item in acceptance:
        passed = [
            e
            for e in evidence
            if e.get("result") == "passed" and item.get("id") in e.get("acceptance_ids", [])
        ]
        independent = any(e.get("independent") is True for e in passed)
        suffix = "，含独立验收" if independent else ""
        print(f"- {item.get('id')}：{len(passed)} 条通过证据{suffix}｜{item.get('text')}")
    open_blockers = [b for b in records(state, "blockers") if b.get("status") == "open"]
    pending_approvals = [
        a for a in records(state, "approvals") if a.get("status") == "pending"
    ]
    print(f"开放阻塞：{len(open_blockers)}｜待审批：{len(pending_approvals)}")
    return 0


def cmd_set_phase(args: argparse.Namespace) -> int:
    state = load_state(args.root)
    ensure_editable(state)
    state["phase"] = args.phase
    save_state(args.root, state)
    print(f"阶段已改为 {args.phase}")
    return 0


def cmd_set_next(args: argparse.Namespace) -> int:
    state = load_state(args.root)
    ensure_editable(state)
    state["next_action"] = require_text(args.next, "下一步")
    save_state(args.root, state)
    print("下一步已更新")
    return 0


def cmd_add_acceptance(args: argparse.Namespace) -> int:
    state = load_state(args.root)
    ensure_editable(state)
    item = {
        "id": ensure_new_id(state, "acceptance", args.id),
        "text": require_text(args.text, "验收行为"),
        "method": require_text(args.method, "验证方法"),
        "critical": args.critical,
    }
    state["acceptance"].append(item)
    save_state(args.root, state)
    print(f"已添加验收项 {item['id']}")
    return 0


def cmd_add_task(args: argparse.Namespace) -> int:
    state = load_state(args.root)
    ensure_editable(state)
    task_id = ensure_new_id(state, "tasks", args.id)
    acceptance_ids = [require_id(value, "验收项 ID") for value in args.acceptance]
    dependencies = [require_id(value, "依赖任务 ID") for value in args.depends_on]
    for acceptance_id in acceptance_ids:
        find_record(state, "acceptance", acceptance_id)
    for dependency in dependencies:
        find_record(state, "tasks", dependency)
    if task_id in dependencies:
        raise StateError("任务不能依赖自身")
    item = {
        "id": task_id,
        "title": require_text(args.title, "任务标题"),
        "status": "pending",
        "depends_on": dependencies,
        "acceptance_ids": acceptance_ids,
        "rollback": args.rollback.strip(),
        "notes": [],
    }
    state["tasks"].append(item)
    save_state(args.root, state)
    print(f"已添加任务 {task_id}")
    return 0


def cmd_update_task(args: argparse.Namespace) -> int:
    state = load_state(args.root)
    ensure_editable(state)
    task = find_record(state, "tasks", args.id)
    task["status"] = args.status
    if args.note:
        task.setdefault("notes", []).append({"at": now(), "text": args.note.strip()})
    save_state(args.root, state)
    print(f"任务 {args.id} 已改为 {args.status}")
    return 0


def cmd_add_evidence(args: argparse.Namespace) -> int:
    state = load_state(args.root)
    ensure_editable(state)
    acceptance_ids = [require_id(value, "验收项 ID") for value in args.acceptance]
    for acceptance_id in acceptance_ids:
        find_record(state, "acceptance", acceptance_id)
    evidence_id = args.id or next_id(state, "evidence", "E")
    item = {
        "id": ensure_new_id(state, "evidence", evidence_id),
        "acceptance_ids": acceptance_ids,
        "kind": args.kind,
        "ref": require_text(args.ref, "证据引用"),
        "result": args.result,
        "independent": args.independent,
        "notes": args.notes.strip(),
        "verified_at": now(),
    }
    state["evidence"].append(item)
    save_state(args.root, state)
    print(f"已添加证据 {item['id']}；仍须人工或独立执行器核对证据真实性")
    return 0


def cmd_add_decision(args: argparse.Namespace) -> int:
    state = load_state(args.root)
    ensure_editable(state)
    decision_id = args.id or next_id(state, "decisions", "D")
    item = {
        "id": ensure_new_id(state, "decisions", decision_id),
        "title": require_text(args.title, "决策标题"),
        "choice": require_text(args.choice, "选择"),
        "rationale": require_text(args.rationale, "理由"),
        "alternatives": args.alternatives.strip(),
        "at": now(),
    }
    state["decisions"].append(item)
    save_state(args.root, state)
    print(f"已记录决策 {item['id']}")
    return 0


def cmd_request_approval(args: argparse.Namespace) -> int:
    state = load_state(args.root)
    ensure_editable(state)
    item = {
        "id": ensure_new_id(state, "approvals", args.id),
        "action": require_text(args.action, "审批动作"),
        "scope": require_text(args.scope, "审批范围"),
        "status": "pending",
        "note": "",
        "requested_at": now(),
    }
    state["approvals"].append(item)
    save_state(args.root, state)
    print(f"已登记待审批 {item['id']}；批准前不得执行该高风险动作")
    return 0


def cmd_resolve_approval(args: argparse.Namespace) -> int:
    state = load_state(args.root)
    ensure_editable(state)
    item = find_record(state, "approvals", args.id)
    item["status"] = args.status
    item["note"] = args.note.strip()
    item["resolved_at"] = now()
    save_state(args.root, state)
    print(f"审批 {args.id} 已改为 {args.status}")
    return 0


def cmd_add_blocker(args: argparse.Namespace) -> int:
    state = load_state(args.root)
    ensure_editable(state)
    item = {
        "id": ensure_new_id(state, "blockers", args.id),
        "description": require_text(args.description, "阻塞描述"),
        "status": "open",
        "created_at": now(),
    }
    state["blockers"].append(item)
    save_state(args.root, state)
    print(f"已登记阻塞 {item['id']}")
    return 0


def cmd_resolve_blocker(args: argparse.Namespace) -> int:
    state = load_state(args.root)
    ensure_editable(state)
    item = find_record(state, "blockers", args.id)
    item["status"] = "resolved"
    item["resolution"] = require_text(args.resolution, "解决说明")
    item["resolved_at"] = now()
    save_state(args.root, state)
    print(f"阻塞 {args.id} 已解决")
    return 0


def cmd_checkpoint(args: argparse.Namespace) -> int:
    state = load_state(args.root)
    ensure_editable(state)
    note = require_text(args.note, "检查点说明")
    next_action = require_text(args.next, "下一步")
    checkpoint = {
        "at": now(),
        "phase": state.get("phase"),
        "note": note,
        "next_action": next_action,
    }
    state.setdefault("checkpoints", []).append(checkpoint)
    state["next_action"] = next_action
    save_state(args.root, state)
    print(f"已保存检查点 #{len(state['checkpoints'])}")
    return 0


def validate_state(state: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if state.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version 必须为 {SCHEMA_VERSION}")
    project = state.get("project")
    if not isinstance(project, dict):
        errors.append("project 必须是对象")
    else:
        if not isinstance(project.get("title"), str) or not project["title"].strip():
            errors.append("project.title 不能为空")
        if not isinstance(project.get("goal"), str) or not project["goal"].strip():
            errors.append("project.goal 不能为空")
    if state.get("route") != "full":
        errors.append("route 必须为 full；快速通道无需创建此状态")
    if state.get("phase") not in PHASES:
        errors.append(f"phase 非法：{state.get('phase')!r}")
    if state.get("status") not in ("active", "done"):
        errors.append(f"status 非法：{state.get('status')!r}")
    if state.get("status") == "active" and not str(state.get("next_action", "")).strip():
        errors.append("active 状态必须有 next_action")

    collections: dict[str, list[dict[str, Any]]] = {}
    for key in ("acceptance", "tasks", "decisions", "approvals", "blockers", "evidence", "checkpoints"):
        value = state.get(key, [])
        if not isinstance(value, list):
            errors.append(f"{key} 必须为数组")
            collections[key] = []
            continue
        valid_items = []
        for index, item in enumerate(value):
            if not isinstance(item, dict):
                errors.append(f"{key}[{index}] 必须是对象")
            else:
                valid_items.append(item)
        collections[key] = valid_items

    ids: dict[str, set[str]] = {}
    for key in ("acceptance", "tasks", "decisions", "approvals", "blockers", "evidence"):
        seen: set[str] = set()
        for item in collections[key]:
            item_id = item.get("id")
            if not isinstance(item_id, str) or not ID_PATTERN.fullmatch(item_id):
                errors.append(f"{key} 含无效 ID：{item_id!r}")
                continue
            if item_id in seen:
                errors.append(f"{key} 含重复 ID：{item_id}")
            seen.add(item_id)
        ids[key] = seen

    for item in collections["acceptance"]:
        for field in ("text", "method"):
            if not isinstance(item.get(field), str) or not item[field].strip():
                errors.append(f"验收项 {item.get('id')} 缺少 {field}")
        if not isinstance(item.get("critical"), bool):
            errors.append(f"验收项 {item.get('id')} 的 critical 必须是布尔值")

    graph: dict[str, list[str]] = {}
    for task in collections["tasks"]:
        task_id = str(task.get("id", ""))
        if not isinstance(task.get("title"), str) or not task["title"].strip():
            errors.append(f"任务 {task_id} 缺少 title")
        if task.get("status") not in TASK_STATUSES:
            errors.append(f"任务 {task_id} 状态非法：{task.get('status')!r}")
        dependencies = task.get("depends_on", [])
        acceptance_ids = task.get("acceptance_ids", [])
        if not isinstance(dependencies, list) or not all(isinstance(v, str) for v in dependencies):
            errors.append(f"任务 {task_id} 的 depends_on 必须是字符串数组")
            dependencies = []
        if not isinstance(acceptance_ids, list) or not all(isinstance(v, str) for v in acceptance_ids):
            errors.append(f"任务 {task_id} 的 acceptance_ids 必须是字符串数组")
            acceptance_ids = []
        graph[task_id] = dependencies
        for dependency in dependencies:
            if dependency == task_id:
                errors.append(f"任务 {task_id} 不能依赖自身")
            elif dependency not in ids["tasks"]:
                errors.append(f"任务 {task_id} 依赖不存在的 {dependency}")
        for acceptance_id in acceptance_ids:
            if acceptance_id not in ids["acceptance"]:
                errors.append(f"任务 {task_id} 引用不存在的验收项 {acceptance_id}")

    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node: str, trail: list[str]) -> None:
        if node in visiting:
            cycle = " -> ".join(trail + [node])
            errors.append(f"任务依赖存在环：{cycle}")
            return
        if node in visited or node not in graph:
            return
        visiting.add(node)
        for dependency in graph[node]:
            if dependency in graph:
                visit(dependency, trail + [node])
        visiting.remove(node)
        visited.add(node)

    for task_id in graph:
        visit(task_id, [])

    passed_by_acceptance: dict[str, list[dict[str, Any]]] = {}
    for evidence in collections["evidence"]:
        evidence_id = evidence.get("id")
        if evidence.get("kind") not in EVIDENCE_KINDS:
            errors.append(f"证据 {evidence_id} 的 kind 非法")
        if evidence.get("result") not in EVIDENCE_RESULTS:
            errors.append(f"证据 {evidence_id} 的 result 非法")
        if not isinstance(evidence.get("ref"), str) or not evidence["ref"].strip():
            errors.append(f"证据 {evidence_id} 缺少 ref")
        if not isinstance(evidence.get("independent"), bool):
            errors.append(f"证据 {evidence_id} 的 independent 必须是布尔值")
        acceptance_ids = evidence.get("acceptance_ids", [])
        if (
            not isinstance(acceptance_ids, list)
            or not acceptance_ids
            or not all(isinstance(value, str) for value in acceptance_ids)
        ):
            errors.append(f"证据 {evidence_id} 的 acceptance_ids 必须是非空字符串数组")
            continue
        for acceptance_id in acceptance_ids:
            if acceptance_id not in ids["acceptance"]:
                errors.append(f"证据 {evidence_id} 引用不存在的验收项 {acceptance_id}")
            elif evidence.get("result") == "passed":
                passed_by_acceptance.setdefault(acceptance_id, []).append(evidence)

    for approval in collections["approvals"]:
        if approval.get("status") not in APPROVAL_STATUSES:
            errors.append(f"审批 {approval.get('id')} 状态非法")
        for field in ("action", "scope"):
            if not isinstance(approval.get(field), str) or not approval[field].strip():
                errors.append(f"审批 {approval.get('id')} 缺少 {field}")
    for blocker in collections["blockers"]:
        if blocker.get("status") not in ("open", "resolved"):
            errors.append(f"阻塞 {blocker.get('id')} 状态非法")

    # Completion gate. Structural errors above are always reported; these checks
    # explain what still prevents a full-route project from becoming done.
    if not collections["acceptance"]:
        errors.append("完成门：至少需要一个验收项")
    if not collections["tasks"]:
        errors.append("完成门：至少需要一个任务")
    for task in collections["tasks"]:
        if task.get("status") != "done":
            errors.append(f"完成门：任务 {task.get('id')} 尚未 done")
    for item in collections["acceptance"]:
        acceptance_id = item.get("id")
        if not isinstance(acceptance_id, str):
            continue
        passed = passed_by_acceptance.get(acceptance_id, [])
        if not passed:
            errors.append(f"完成门：验收项 {acceptance_id} 缺少通过证据")
        if item.get("critical") is True and not any(
            evidence.get("independent") is True for evidence in passed
        ):
            errors.append(f"完成门：关键验收项 {acceptance_id} 缺少独立通过证据")
    for blocker in collections["blockers"]:
        if blocker.get("status") == "open":
            errors.append(f"完成门：阻塞 {blocker.get('id')} 未解决")
    for approval in collections["approvals"]:
        if approval.get("status") in ("pending", "rejected"):
            errors.append(f"完成门：审批 {approval.get('id')} 为 {approval.get('status')}")
    if state.get("phase") != "delivery":
        errors.append("完成门：完成前必须进入 delivery 阶段")
    if state.get("status") == "done" and errors:
        errors.append("状态为 done 但完成门未通过；应 reopen 修复，不得保留伪完成状态")
    return errors


def print_errors(errors: list[str]) -> None:
    for error in errors:
        print(f"- {error}", file=sys.stderr)


def cmd_validate(args: argparse.Namespace) -> int:
    state = load_state(args.root)
    errors = validate_state(state)
    if args.json:
        print(json.dumps({"valid": not errors, "errors": errors}, ensure_ascii=False, indent=2))
        return 1 if errors else 0
    if errors:
        print_errors(errors)
        print(f"校验未通过：{len(errors)} 项", file=sys.stderr)
        return 1
    print("结构与完成门校验通过；仍须核对证据真实性、充分性和实际运行结果")
    return 0


def cmd_complete(args: argparse.Namespace) -> int:
    state = load_state(args.root)
    ensure_editable(state)
    errors = validate_state(state)
    if errors:
        print_errors(errors)
        print("不能标记 done", file=sys.stderr)
        return 1
    state["status"] = "done"
    state["next_action"] = ""
    state.setdefault("checkpoints", []).append(
        {
            "at": now(),
            "phase": "delivery",
            "note": "结构与完成门校验通过；交付时仍须核对真实证据和未覆盖范围",
            "next_action": "",
        }
    )
    save_state(args.root, state)
    print("已标记 done；这不替代对证据真实性和实际业务结果的独立判断")
    return 0


def cmd_reopen(args: argparse.Namespace) -> int:
    state = load_state(args.root)
    if state.get("status") != "done":
        raise StateError("只有 done 状态需要 reopen")
    next_action = require_text(args.next, "下一步")
    state["status"] = "active"
    state["phase"] = args.phase
    state["next_action"] = next_action
    state.setdefault("checkpoints", []).append(
        {"at": now(), "phase": args.phase, "note": "开启新工作段", "next_action": next_action}
    )
    save_state(args.root, state)
    print(f"已重新打开，阶段为 {args.phase}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    root = argparse.ArgumentParser(add_help=False)
    root.add_argument("--root", default=".", help="项目根目录，默认当前目录")

    command = subparsers.add_parser("init", parents=[root], help="初始化完整通道状态")
    command.add_argument("--title", required=True)
    command.add_argument("--goal", required=True)
    command.set_defaults(func=cmd_init)

    command = subparsers.add_parser("status", parents=[root], help="读取恢复现场")
    command.add_argument("--json", action="store_true")
    command.set_defaults(func=cmd_status)

    command = subparsers.add_parser("set-phase", parents=[root], help="更新交付阶段")
    command.add_argument("--phase", required=True, choices=PHASES)
    command.set_defaults(func=cmd_set_phase)

    command = subparsers.add_parser("set-next", parents=[root], help="设置唯一下一步")
    command.add_argument("--next", required=True)
    command.set_defaults(func=cmd_set_next)

    command = subparsers.add_parser("add-acceptance", parents=[root], help="添加行为验收项")
    command.add_argument("--id", required=True)
    command.add_argument("--text", required=True)
    command.add_argument("--method", required=True)
    command.add_argument("--critical", action="store_true", help="要求独立通过证据")
    command.set_defaults(func=cmd_add_acceptance)

    command = subparsers.add_parser("add-task", parents=[root], help="添加可验证任务")
    command.add_argument("--id", required=True)
    command.add_argument("--title", required=True)
    command.add_argument("--depends-on", nargs="*", default=[])
    command.add_argument("--acceptance", nargs="*", default=[])
    command.add_argument("--rollback", default="")
    command.set_defaults(func=cmd_add_task)

    command = subparsers.add_parser("update-task", parents=[root], help="更新任务状态")
    command.add_argument("--id", required=True)
    command.add_argument("--status", required=True, choices=TASK_STATUSES)
    command.add_argument("--note", default="")
    command.set_defaults(func=cmd_update_task)

    command = subparsers.add_parser("add-evidence", parents=[root], help="登记验收证据映射")
    command.add_argument("--id")
    command.add_argument("--acceptance", nargs="+", required=True)
    command.add_argument("--kind", required=True, choices=EVIDENCE_KINDS)
    command.add_argument("--ref", required=True, help="命令、测试、文件、截图、日志或平台回读引用")
    command.add_argument("--result", required=True, choices=EVIDENCE_RESULTS)
    command.add_argument("--independent", action="store_true")
    command.add_argument("--notes", default="")
    command.set_defaults(func=cmd_add_evidence)

    command = subparsers.add_parser("add-decision", parents=[root], help="记录架构决策")
    command.add_argument("--id")
    command.add_argument("--title", required=True)
    command.add_argument("--choice", required=True)
    command.add_argument("--rationale", required=True)
    command.add_argument("--alternatives", default="")
    command.set_defaults(func=cmd_add_decision)

    command = subparsers.add_parser("request-approval", parents=[root], help="登记高风险动作审批")
    command.add_argument("--id", required=True)
    command.add_argument("--action", required=True)
    command.add_argument("--scope", required=True)
    command.set_defaults(func=cmd_request_approval)

    command = subparsers.add_parser("resolve-approval", parents=[root], help="记录审批结论")
    command.add_argument("--id", required=True)
    command.add_argument("--status", required=True, choices=("approved", "rejected", "not_required"))
    command.add_argument("--note", default="")
    command.set_defaults(func=cmd_resolve_approval)

    command = subparsers.add_parser("add-blocker", parents=[root], help="登记开放阻塞")
    command.add_argument("--id", required=True)
    command.add_argument("--description", required=True)
    command.set_defaults(func=cmd_add_blocker)

    command = subparsers.add_parser("resolve-blocker", parents=[root], help="解决阻塞")
    command.add_argument("--id", required=True)
    command.add_argument("--resolution", required=True)
    command.set_defaults(func=cmd_resolve_blocker)

    command = subparsers.add_parser("checkpoint", parents=[root], help="保存工作段检查点")
    command.add_argument("--note", required=True)
    command.add_argument("--next", required=True)
    command.set_defaults(func=cmd_checkpoint)

    command = subparsers.add_parser("validate", parents=[root], help="校验结构与完成门")
    command.add_argument("--json", action="store_true")
    command.set_defaults(func=cmd_validate)

    command = subparsers.add_parser("complete", parents=[root], help="通过完成门后标记 done")
    command.set_defaults(func=cmd_complete)

    command = subparsers.add_parser("reopen", parents=[root], help="为已完成项目开启新工作段")
    command.add_argument("--next", required=True)
    command.add_argument("--phase", choices=PHASES, default="implementation")
    command.set_defaults(func=cmd_reopen)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except StateError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"文件操作失败：{exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
