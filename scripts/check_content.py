import hashlib
import json
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
AGENT_FILES = (
    ("智能体拆分决策树", "decomposition-decision-tree.md"),
    ("AI智能体架构设计的系统性知识体系", "architecture-knowledge-system.md"),
    ("Codex 系统提示词（自定义指令）", "codex-custom-instructions.md"),
    ("Codex使用Subagent", "codex-subagents.md"),
)
PROMPT_FILES = (
    "01-general-response.md",
    "02-deep-thinking.md",
    "03-character-poses.md",
    "04-comic-storyboards.md",
    "05-holiday-themes.md",
    "06-style-transfer.md",
    "07-avatar-design.md",
    "08-portrait-selfies.md",
    "09-agent-collaboration.md",
    "10-concise-output.md",
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(relative):
    return (ROOT / relative).read_text(encoding="utf-8")


def check_sources():
    manifest = json.loads(read("sources/flowus/manifest.json"))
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
    source = read("sources/flowus/agents.md")
    starts = [source.index("### " + title + "\n") for title, filename in AGENT_FILES]
    require(starts == sorted(starts), "Agent section order changed")
    for index, (title, filename) in enumerate(AGENT_FILES):
        end = starts[index + 1] if index + 1 < len(starts) else len(source)
        section = source[starts[index]:end].strip()
        opening = section.index("\n```")
        body_start = section.index("\n", opening + 1) + 1
        body_end = section.rindex("\n```")
        body = section[body_start:body_end].strip()
        if not re.search(r"^# ", body, re.MULTILINE):
            body = "# " + title + "\n\n" + body
        rendered = read("docs/agents/" + filename)
        require(rendered.endswith(body + "\n"), f"Agent text differs: {filename}")


def check_prompts():
    source = read("sources/flowus/prompts.md")
    sections = re.split(r"(?=^## \d{2}｜)", source, flags=re.MULTILINE)[1:]
    require(len(sections) == len(PROMPT_FILES), "Expected ten prompt categories")
    expected_numbers = []
    for section, filename in zip(sections, PROMPT_FILES):
        rendered = read("prompts/" + filename)
        expected = re.sub(r"^## ", "# ", section.strip()) + "\n"
        require(rendered.endswith(expected), f"Prompt text differs: {filename}")
        expected_numbers.extend(re.findall(r"^### (\d+\.\d+) ", section, re.MULTILINE))
    require(len(expected_numbers) == 28, "Expected 28 prompts")
    require(len(set(expected_numbers)) == 28, "Duplicate prompt numbers")
    require(len(re.findall(r"^## ", read("sources/flowus/skills.md"), re.MULTILINE)) == 5,
            "Expected five skill categories")
    source_links = re.findall(r"\]\((https://github\.com/[^)]+)\)",
                              read("sources/flowus/skills.md"))
    rendered_links = re.findall(r"\]\((https://github\.com/[^)]+)\)",
                                read("docs/skills/README.md"))
    require(len(source_links) == 7 and source_links == rendered_links,
            "Skill resource links differ")


def check_documents():
    documents = [ROOT / "README.md"]
    for directory in ("docs", "prompts", "sources"):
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
            require(destination.is_file(), f"Broken link in {path.name}: {target}")
        if "sources" in path.relative_to(ROOT).parts:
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
    documents = check_documents()
    print(f"PASS: 3 source hashes; {archives} ZIP comparisons; 4 agent sections; "
          f"7 skill links; 28 prompts / 10 categories; {documents} Markdown documents")


if __name__ == "__main__":
    main()
