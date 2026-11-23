import hashlib
import json
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parent
AGENT_FILES = (
    ("智能体拆分决策树", "architecture/智能体拆分决策树.md"),
    ("AI智能体架构设计的系统性知识体系", "architecture/AI智能体架构设计的系统性知识体系.md"),
    ("Codex 系统提示词（自定义指令）", "codex/Codex 系统提示词（自定义指令）.md"),
    ("Codex使用Subagent", "codex/Codex使用Subagent.md"),
)
PROMPT_FILES = (
    "01｜通用回答规则.md",
    "02｜深度思考与提示词优化.md",
    "03｜生图 · 角色动作与表情.md",
    "04｜生图 · 漫画分镜.md",
    "05｜生图 · 节日主题.md",
    "06｜生图 · 视觉风格转换.md",
    "07｜生图 · 头像设计.md",
    "08｜生图 · 人像摄影与自拍.md",
    "09｜Agent 协作与代码审查.md",
    "10｜输出风格 · 极简直答.md",
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(relative):
    return (ROOT / relative).read_text(encoding="utf-8")


def check_sources():
    manifest = json.loads(read(".archive/flowus/manifest.json"))
    require(len(manifest["sources"]) == 3, "Expected three source articles")
    checked_archives = 0
    for source in manifest["sources"]:
        content = (ROOT / source["path"]).read_bytes()
        require(len(content) == source["bytes"], f"Byte count: {source['path']}")
        require(hashlib.sha256(content).hexdigest() == source["sha256"],
                f"SHA-256 mismatch: {source['path']}")
        archive_path = ROOT / source["archive"]
        if archive_path.exists():
            with ZipFile(archive_path) as archive:
                require(archive.testzip() is None, f"Corrupt ZIP: {archive_path.name}")
                require(archive.read(source["member"]) == content,
                        f"Export differs: {source['path']}")
            checked_archives += 1
    return checked_archives


def check_agents():
    source = read(".archive/flowus/AI智能体.md")
    starts = [source.index("### " + title + "\n") for title, filename in AGENT_FILES]
    require(starts == sorted(starts), "Agent section order changed")
    for index, (title, filename) in enumerate(AGENT_FILES):
        end = starts[index + 1] if index + 1 < len(starts) else len(source)
        section = source[starts[index]:end].strip()
        opening = section.index("\n```")
        body_start = section.index("\n", opening + 1) + 1
        body_end = section.rindex("\n```")
        body = section[body_start:body_end].strip()
        if title == "智能体拆分决策树":
            body = "```text\n" + body + "\n```"
        if not re.search(r"^# ", body, re.MULTILINE):
            body = "# " + title + "\n\n" + body
        rendered = read("Agents/" + filename)
        require(rendered.endswith(body + "\n"), f"Agent text differs: {filename}")


def check_prompts():
    source = read(".archive/flowus/提示词.md")
    sections = re.split(r"(?=^## \d{2}｜)", source, flags=re.MULTILINE)[1:]
    require(len(sections) == len(PROMPT_FILES), "Expected ten prompt categories")
    expected_numbers = []
    for section, filename in zip(sections, PROMPT_FILES):
        rendered = read("Prompt/" + filename)
        expected = re.sub(r"^## ", "# ", section.strip()) + "\n"
        if filename == "10｜输出风格 · 极简直答.md":
            require("### 10.1 AI 简洁直接输出\n" in rendered,
                    "Maintained prompt heading missing")
            require("先确认当天日期" in rendered, "Current-date rule missing")
            require("关键事实交叉验证" in rendered, "Cross-check rule missing")
            require("不得为缩短回复而减少调查步骤" in rendered,
                    "Research-depth rule missing")
        else:
            require(rendered.endswith(expected), f"Prompt text differs: {filename}")
        expected_numbers.extend(re.findall(r"^### (\d+\.\d+) ", section, re.MULTILINE))
    require(len(expected_numbers) == 28, "Expected 28 prompts")
    require(len(set(expected_numbers)) == 28, "Duplicate prompt numbers")


def check_skills():
    source = read(".archive/flowus/skills.md")
    groups = re.split(r"(?=^## )", source, flags=re.MULTILINE)[1:]
    require(len(groups) == 5, "Expected five skill categories")
    total = 0
    for group in groups:
        category = group.splitlines()[0].removeprefix("## ")
        document = read(f"SKILLS/community-skills/{category}.md")
        for name, description, url in re.findall(
            r"^### (.+)\n\n> (.+)\n\n\[github\.com\]\(([^)]+)\)", group, re.MULTILINE
        ):
            name = name.strip("*")
            if name == "concise-direct":
                skill = read("SKILLS/custom-skills/concise-direct/SKILL.md")
                require("name: concise-direct\n" in skill, "Custom skill entry missing")
            else:
                require(f"## [{name}]({url})\n\n{description}" in document,
                        f"Skill entry differs: {name}")
            total += 1
    require(total == 7, "Expected six community skills and one custom skill")


def check_documents():
    documents = [ROOT / "README.md"]
    for directory in ("Prompt", "SKILLS", "Agents", ".archive"):
        documents.extend((ROOT / directory).rglob("*.md"))
    for path in documents:
        content = path.read_text(encoding="utf-8")
        require("\ufffd" not in content, f"Replacement character: {path}")
        for target in re.findall(r"\]\(([^)]+)\)", content):
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            destination = (path.parent / unquote(parsed.path)).resolve()
            require(destination.is_relative_to(ROOT), f"Link outside repository: {target}")
            require(destination.is_dir() if parsed.path.endswith("/") else destination.is_file(), f"Broken link in {path.name}: {target}")
        if ".archive" in path.relative_to(ROOT).parts:
            continue
        fence_length = 0
        for line in content.splitlines():
            match = re.match(r"^(`{3,})(.*)$", line)
            if match and not fence_length:
                fence_length = len(match[1])
            elif match and len(match[1]) >= fence_length and not match[2].strip():
                fence_length = 0
        require(not fence_length, f"Unclosed code fence: {path}")
    return len(documents)


def main():
    archives = check_sources()
    check_agents()
    check_prompts()
    check_skills()
    documents = check_documents()
    print(f"PASS: 3 source hashes; {archives} ZIP comparisons; 4 agent sections; "
          f"7 skill entries; 28 prompts / 10 categories; {documents} Markdown documents")


if __name__ == "__main__":
    main()
