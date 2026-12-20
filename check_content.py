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


def check_collections():
    folder = ROOT / "SKILLS/community-skills/collections"
    manifest = json.loads(read(folder / "index.json"))
    require(manifest["purpose"] == "archive-only", "Expected archive-only collections")
    items = manifest["collections"]
    ids = {p.stem for p in folder.glob("*.zip")}
    require(len(ids) == len(items) and ids == {item["id"] for item in items},
            "Collection ZIP inventory differs")
    members = {}
    for item in items:
        key = item["id"]
        require(item["approved"] is False and item["archive"] == f"{key}.zip",
                f"Invalid collection record: {key}")
        path = folder / item["archive"]
        require(hashlib.sha256(path.read_bytes()).hexdigest() == item["sha256"],
                f"Collection SHA-256 mismatch: {key}")
        with ZipFile(path) as archive:
            names = archive.namelist()
            require(len(names) == len(set(names)) == item["files"] and
                    item["license_path"] in names and archive.testzip() is None,
                    f"Invalid collection contents: {key}")
            require(all(n.startswith(item["prefix"]) and not n.startswith("/") and
                        ".." not in n.split("/") and "\\" not in n and ":" not in n for n in names),
                    f"Unexpected collection path: {key}")
            entries = [n for n in names if n.endswith("/SKILL.md")]
            notes = read(folder / f"{key}.md")
            upstream = f"{item['source']}/blob/{item['commit']}/"
            require(len(entries) == item["skill_entries"] and
                    all(notes.count(f"]({upstream}{entry})") == 1 for entry in entries),
                    f"Incomplete collection index: {key}")
            for entry in entries:
                url = upstream + entry
                require(url not in members, f"Duplicate collection entry: {entry}")
                prefix = entry.removesuffix("SKILL.md")
                members[url] = (key, sum(n.startswith(prefix) and not n.endswith("/") for n in names))
    return len(items), members


def check_catalog(members):
    routes = read("FIND.md")
    require("](FIND.md)" in read("README.md"), "Missing search entry")
    for section in ("Prompt", "SKILLS", "SKILLS/community-skills", "Agents", "Tools"):
        require(f"]({section}/README.md)" in routes, f"Missing route: {section}")
    custom = read("SKILLS/README.md")
    for skill in (ROOT / "SKILLS/custom-skills").glob("*/SKILL.md"):
        link = skill.relative_to(ROOT / "SKILLS").as_posix()
        require(f"]({link})" in custom, f"Unlisted custom skill: {link}")

    community = ROOT / "SKILLS/community-skills"
    require(not any(community.rglob("SKILL.md")), "Unpacked community skill")
    index = read(community / "README.md")
    topics = list(community.glob("*类.md"))
    for topic in topics:
        require(f"]({topic.name})" in index, f"Unlisted topic: {topic.name}")
    topics.extend(community.glob("视频精选-*.md"))
    notes = "\n".join(read(topic) for topic in topics)
    folder = community / "snapshots"
    manifest = json.loads(read(folder / "index.json"))
    require(manifest["purpose"] == "archive-only", "Expected archive-only manifest")
    ids = [item["id"] for item in manifest["skills"]]
    require(len(ids) == len(set(ids)), "Duplicate snapshot ID")
    standalone = {item["id"] for item in manifest["skills"] if "collection" not in item}
    require({p.stem for p in folder.glob("*.zip")} == standalone, "ZIP inventory differs")
    for item in manifest["skills"]:
        key = item["id"]
        require(item["approved"] is False, f"Approval in archive: {key}")
        require(item["archive"] == f"{key}.zip", f"Archive name: {key}")
        require(index.count(f"`{key}`") == 1, f"Missing or ambiguous catalog entry: {key}")
        entry = item["entry"]
        upstream = f"{item['source']}/blob/{item['commit']}/{entry}"
        require(f"]({upstream})" in notes, f"Missing pinned source: {key}")
        if "collection" in item:
            require(members.get(upstream) == (item["collection"], item["skill_files"]),
                    f"Collection member mismatch: {key}")
            ref = item["archive_ref"]
            require(re.fullmatch(r"[0-9a-f]{40}", ref) and
                    re.fullmatch(r"[0-9a-f]{64}", item["sha256"]) and
                    f"/{ref}/SKILLS/community-skills/snapshots/{key}.zip)" in notes,
                    f"Missing historical download: {key}")
            continue
        require(upstream not in members, f"Already archived in collection: {key}")
        require(f"](snapshots/{key}.zip)" in notes, f"Missing snapshot link: {key}")
        path = folder / item["archive"]
        require(hashlib.sha256(path.read_bytes()).hexdigest() == item["sha256"],
                f"Snapshot SHA-256 mismatch: {key}")
        with ZipFile(path) as archive:
            names = archive.namelist()
            require(len(names) == len(set(names)) and "LICENSE" in names,
                    f"Duplicate member or missing license: {key}")
            require(all(not n.startswith("/") and ".." not in n.split("/")
                        and "\\" not in n and ":" not in n for n in names),
                    f"Unsafe member path: {key}")
            require([n for n in names if n.split("/")[-1] == "SKILL.md"] == [entry],
                    f"Skill entry mismatch: {key}")
            prefix = entry.removesuffix("SKILL.md")
            count = sum(n.startswith(prefix) and not n.endswith("/") for n in names)
            require(count == item["skill_files"], f"File count mismatch: {key}")
            require(archive.testzip() is None, f"Damaged snapshot: {key}")
    return len(standalone), len(ids) - len(standalone)


def check_documents():
    documents = [ROOT / name for name in ("README.md", "FIND.md", "COLLECT.md")]
    for directory in ("Prompt", "SKILLS", "Agents", "Tools", ".archive"):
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
    collections, members = check_collections()
    snapshots, references = check_catalog(members)
    documents = check_documents()
    print(f"PASS: FlowUs: 3 source hashes, {archives} export ZIP comparisons, "
          f"4 agent sections, 7 original skill entries, 28 prompts / 10 categories; "
          f"catalog: {snapshots} single ZIPs, {references} references into "
          f"{collections} collections (archive-only); "
          f"{documents} Markdown documents")


if __name__ == "__main__":
    main()
