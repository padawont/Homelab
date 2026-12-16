"""The issue contract is the shape every issue in `padawont/Homelab` takes.

These tests pin the parts an agent depends on: that each of the nine topics has an
anatomy row and a skeleton, that the skeleton's title prefix and label match the row,
that every skeleton carries the `issue-spec` block with its required keys, that every
heading sits in the canonical slot order, that every example path lands inside this
repo, and that the labels exist in `./AGENTS.md`. The last four pin the gap gate: its
agent, its skill, the gate's place before the filing step, and the one `gh` verb the
hub gained for it.

They are offline: nothing here calls `gh`, reads the network, or spends money.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / ".opencode" / "GITHUB-ISSUES.md"
AGENTS = ROOT / "AGENTS.md"
FIND_GAP_AGENT = ROOT / ".opencode" / "agents" / "find-gap.md"
FIND_GAP_SKILL = ROOT / ".opencode" / "skills" / "find-gap-issue" / "SKILL.md"
BUILD = ROOT / ".opencode" / "agents" / "build.md"

TOPICS = (
    "epic",
    "idea",
    "knowledge",
    "knowledge-audit",
    "research",
    "proposal",
    "adr",
    "implementation",
    "chore",
)

REQUIRED_KEYS = ("topic", "stage", "epic", "labels", "outputs", "sources")

ALLOWED_ROOTS = (
    "01_Ideas",
    "02_Knowledge",
    "03_Research",
    "04_ADRs",
    "05_Implementations",
    "Templates",
)

TOOLING_ROOTS = (".opencode", "tests")
TOOLING_FILES = ("AGENTS.md", "devbox.json", "pyproject.toml")

ANATOMY_ROW = re.compile(r"^\| `([a-z-]+)` \| `([^`]+)` \| `([^`]+)` \|")
FENCE_OPEN = re.compile(r"^(`{3,})")


def read(path: Path) -> str:
    assert path.is_file(), f"missing {path.relative_to(ROOT)}"
    return path.read_text(encoding="utf-8")


def strip_fences(text: str, info: str = "markdown") -> str:
    """Return every fenced block whose info string is ``info`` (e.g. markdown)."""
    out: list[str] = []
    marker: str | None = None
    body: list[str] = []
    for line in text.splitlines():
        opener = FENCE_OPEN.match(line)
        if marker is None:
            if opener and line[opener.end() :].strip() == info:
                marker = opener.group(1)
                body = []
            continue
        if line.strip() == marker:
            out.append("\n".join(body))
            marker = None
            continue
        body.append(line)
    return "\n\n".join(out)


def sections(text: str) -> dict[str, str]:
    """Split a document into its level-3 sections, ignoring headings inside fences."""
    found: dict[str, str] = {}
    marker: str | None = None
    current: str | None = None
    body: list[str] = []
    for line in text.splitlines():
        opener = FENCE_OPEN.match(line)
        if marker is not None:
            if current is not None:
                body.append(line)
            if line.strip() == marker:
                marker = None
            continue
        if opener:
            marker = opener.group(1)
            if current is not None:
                body.append(line)
            continue
        if line.startswith("### "):
            if current is not None:
                found[current] = "\n".join(body)
            current = line[4:].strip()
            body = []
            continue
        if current is not None:
            body.append(line)
    if current is not None:
        found[current] = "\n".join(body)
    return found


def h2_section(text: str, name: str) -> str:
    """Return the body of one level-2 section, ignoring headings inside fences."""
    collected: list[str] = []
    collecting = False
    marker: str | None = None
    for line in text.splitlines():
        if not collecting:
            if line.strip() == f"## {name}":
                collecting = True
            continue
        if marker is not None:
            if line.strip() == marker:
                marker = None
            collected.append(line)
            continue
        opener = FENCE_OPEN.match(line)
        if opener:
            marker = opener.group(1)
            collected.append(line)
            continue
        if line.startswith("## "):
            break
        collected.append(line)
    return "\n".join(collected)


def frontmatter(text: str) -> str:
    """Return the YAML between the leading `---` delimiters."""
    parts = text.split("---", 2)
    assert len(parts) == 3, "file has no frontmatter block"
    return parts[1]


@pytest.fixture(scope="module")
def contract() -> str:
    return read(CONTRACT)


@pytest.fixture(scope="module")
def anatomy(contract: str) -> dict[str, tuple[str, str]]:
    rows: dict[str, tuple[str, str]] = {}
    for line in contract.splitlines():
        match = ANATOMY_ROW.match(line)
        if match:
            rows[match.group(1)] = (match.group(2), match.group(3))
    return rows


@pytest.fixture(scope="module")
def skeletons(contract: str) -> dict[str, str]:
    return {
        name: strip_fences(text)
        for name, text in sections(contract).items()
        if name in TOPICS
    }


@pytest.fixture(scope="module")
def issue_labels() -> set[str]:
    line = next(
        row
        for row in read(AGENTS).splitlines()
        if row.startswith("| Labels (this repo")
    )
    return set(re.findall(r"`([^`]+)`", line))


def slot_order(contract: str) -> list[str]:
    block = strip_fences(contract, info="text")
    return [line.strip() for line in block.splitlines() if line.startswith("## ")]


def test_contract_exists():
    assert CONTRACT.is_file()


def test_anatomy_covers_every_topic_once(anatomy: dict[str, tuple[str, str]]):
    assert set(anatomy) == set(TOPICS)


def test_every_topic_has_a_skeleton(skeletons: dict[str, str]):
    assert set(skeletons) == set(TOPICS)


def test_skeleton_title_matches_anatomy_prefix(skeletons, anatomy):
    for topic in TOPICS:
        prefix = anatomy[topic][0]
        titles = [
            line
            for line in skeletons[topic].splitlines()
            if line.startswith("# ") and not line.startswith("## ")
        ]
        assert len(titles) == 1, f"{topic}: expected one title line, found {titles}"
        assert titles[0].startswith(f"# {prefix} "), (
            f"{topic}: title {titles[0]!r} does not start with {prefix!r}"
        )


def test_skeleton_title_follows_the_block_and_precedes_every_h2(skeletons):
    for topic in TOPICS:
        lines = skeletons[topic].splitlines()
        block_open = next(
            (i for i, line in enumerate(lines) if line.strip() == "```yaml issue-spec"),
            None,
        )
        assert block_open is not None, f"{topic}: missing issue-spec block"
        block_close = next(
            (i for i in range(block_open + 1, len(lines)) if lines[i].strip() == "```"),
            None,
        )
        assert block_close is not None, f"{topic}: unclosed issue-spec block"
        h1 = next(
            (
                i
                for i, line in enumerate(lines)
                if line.startswith("# ") and not line.startswith("## ")
            ),
            None,
        )
        assert h1 is not None, f"{topic}: missing H1"
        assert h1 > block_close, f"{topic}: H1 must follow the issue-spec block"
        h2s = [i for i, line in enumerate(lines) if line.startswith("## ")]
        assert all(h1 < index for index in h2s), f"{topic}: H1 must precede every H2"


def test_skeleton_block_carries_required_keys(skeletons):
    for topic in TOPICS:
        body = skeletons[topic]
        assert f"topic: {topic}" in body, f"{topic}: block topic does not match section"
        for key in REQUIRED_KEYS:
            assert re.search(rf"^{key}:", body, re.MULTILINE), f"{topic}: block lacks {key}"


def test_skeleton_label_matches_anatomy(skeletons, anatomy):
    for topic in TOPICS:
        expected = anatomy[topic][1]
        line = next(
            (row for row in skeletons[topic].splitlines() if row.startswith("labels:")),
            None,
        )
        assert line is not None, f"{topic}: block lacks labels"
        values = [
            value.strip().strip('"')
            for value in line[len("labels:") :].strip().strip("[]").split(",")
        ]
        assert values and values[0] == expected, (
            f"{topic}: label {values[0] if values else None!r} is not {expected!r}"
        )


def test_skeleton_headings_follow_slot_order(contract, skeletons):
    order = slot_order(contract)
    assert order, "slot order block is empty"
    for topic in TOPICS:
        headings = [
            line.strip()
            for line in skeletons[topic].splitlines()
            if line.startswith("## ")
        ]
        assert headings == sorted(headings, key=order.index), (
            f"{topic}: headings out of slot order: {headings}"
        )
        assert len(headings) == len(set(headings)), f"{topic}: duplicate headings"
        assert all(h in order for h in headings), f"{topic}: unknown heading in {headings}"


def block_outputs(body: str) -> list[str]:
    lines = body.splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("outputs:"))
    collected: list[str] = []
    for line in lines[start + 1 :]:
        if not line.startswith("  - "):
            break
        collected.append(line[4:].strip())
    return collected


def block_stage(body: str) -> str:
    line = next((row for row in body.splitlines() if row.startswith("stage:")), "")
    return line[len("stage:") :].strip()


def output_allowed(entry: str, stage: str) -> bool:
    if not entry.startswith("./"):
        return False
    relative = entry[2:]
    if relative in TOOLING_FILES:
        return stage == "tooling"
    root = relative.split("/")[0]
    if root.startswith("{"):
        return True
    if root in ALLOWED_ROOTS:
        return True
    return stage == "tooling" and root in TOOLING_ROOTS


def check_output_stays_inside_repo(label: str, entry: str, stage: str) -> None:
    assert entry.startswith("./"), f"{label}: output {entry!r} is not ./ rooted"
    relative = entry[2:]
    root = relative.split("/")[0]
    if root.startswith("{"):
        return
    assert output_allowed(entry, stage), f"{label}: output {entry!r} outside this repo"
    if relative in TOOLING_FILES:
        assert (ROOT / relative).is_file(), f"{label}: file {relative} does not exist"
    else:
        roots = ALLOWED_ROOTS + (TOOLING_ROOTS if stage == "tooling" else ())
        assert root in roots, f"{label}: output {entry!r} outside this repo"
        assert (ROOT / root).is_dir(), f"{label}: root {root} does not exist"


def test_every_output_stays_inside_this_repo(skeletons):
    for topic in TOPICS:
        stage = block_stage(skeletons[topic])
        for entry in block_outputs(skeletons[topic]):
            check_output_stays_inside_repo(topic, entry, stage)


def test_tooling_stage_outputs_under_tooling_roots_stay_inside_repo():
    skeleton = "\n".join(
        [
            "stage: tooling",
            "outputs:",
            "  - ./.opencode/agents/build.md",
            "  - ./tests/test_issue_contract.py",
        ]
    )
    stage = block_stage(skeleton)
    assert stage == "tooling"
    outputs = block_outputs(skeleton)
    assert outputs, "stage: tooling fixture has no outputs"
    for entry in outputs:
        check_output_stays_inside_repo("tooling", entry, stage)


def test_tooling_stage_and_outputs_follow_the_contract_extension(contract: str):
    stage_row = next(
        line for line in contract.splitlines() if line.startswith("| `stage` |")
    )
    stages = set(re.findall(r"`([a-z-]+)`", stage_row))
    assert "tooling" in stages, "contract must accept `tooling` as a legal stage value"

    outputs_row = next(
        line for line in contract.splitlines() if line.startswith("| `outputs` |")
    )
    for root in TOOLING_ROOTS:
        assert f"`{root}/`" in outputs_row, f"contract outputs row lacks tooling root {root}/"
    for filename in TOOLING_FILES:
        assert f"`{filename}`" in outputs_row, f"contract outputs row lacks tooling file {filename}"

    valid_tooling_outputs = (
        "./.opencode/agents/build.md",
        "./tests/test_issue_contract.py",
        "./AGENTS.md",
        "./devbox.json",
        "./pyproject.toml",
        "./02_Knowledge/technologies/example/overview.md",
    )
    for entry in valid_tooling_outputs:
        assert output_allowed(entry, "tooling"), f"valid tooling output rejected: {entry}"

    for entry in (
        "./.opencode/agents/build.md",
        "./tests/test_issue_contract.py",
        "./AGENTS.md",
        "./devbox.json",
        "./pyproject.toml",
    ):
        assert not output_allowed(entry, "knowledge"), (
            f"tooling output {entry} allowed outside stage: tooling"
        )
    assert not output_allowed("./06_Archive/retired.md", "tooling")


def test_skeleton_labels_exist_in_agents_md(skeletons, issue_labels):
    for topic in TOPICS:
        line = next(row for row in skeletons[topic].splitlines() if row.startswith("labels:"))
        values = [value.strip().strip('"') for value in line[len("labels:") :].strip(" []").split(",")]
        for value in values:
            assert value in issue_labels, f"{topic}: label {value!r} not in ./AGENTS.md"


def test_anatomy_labels_exist_in_agents_md(anatomy, issue_labels):
    for topic, (_, label) in anatomy.items():
        assert label in issue_labels, f"{topic}: label {label!r} not in ./AGENTS.md"


def test_issue_template_is_retired():
    assert not (ROOT / "Templates" / "tasks" / "issue.md").exists()
    offenders = [
        path.relative_to(ROOT)
        for path in ROOT.rglob("*.md")
        if ".git" not in path.parts
        and "Templates/tasks/issue.md" in path.read_text(encoding="utf-8", errors="ignore")
    ]
    assert offenders == [], f"stale references to the retired template: {offenders}"


def test_find_gap_agent_is_a_read_only_subagent():
    agent = read(FIND_GAP_AGENT)
    head = frontmatter(agent)
    assert "mode: subagent" in head
    assert "model: deepseek/deepseek-flash" in head
    for verb in ("read", "glob", "grep"):
        assert re.search(rf"action: {verb},\s+resource: '\*',\s+effect: allow", head), (
            f"find-gap.md does not allow {verb}"
        )
    for verb in (
        "external_directory",
        "edit",
        "webfetch",
        "websearch",
        "question",
        "shell",
        "subagent",
    ):
        assert re.search(rf"action: {verb},\s+resource: '\*',\s+effect: deny", head), (
            f"find-gap.md does not deny {verb}"
        )
    assert "## Output Contract" in agent
    assert '"verdict": "clean | gaps"' in agent
    assert '"proposal"' in agent and '"blocking"' in agent


def test_find_gap_skill_exists_and_defers_launching_to_the_hub():
    skill = read(FIND_GAP_SKILL)
    head = frontmatter(skill)
    assert re.search(r"^name: find-gap-issue$", head, re.MULTILINE)
    assert "effect: allow" not in head, "the skill must not grant itself a launch"
    assert "build" in skill, "the skill must name the hub as the launcher"
    assert "before an issue is filed" in skill


def test_write_protocol_runs_the_gap_gate_before_filing(contract: str):
    steps: list[str] = []
    for line in h2_section(contract, "Write protocol").splitlines():
        if re.match(r"^\d+\. ", line.strip()):
            steps.append(line.strip())
        elif steps and line.startswith("  ") and line.strip():
            steps[-1] += " " + line.strip()
    assert len(steps) >= 5, f"write protocol should chain draft → gate → file → comment: {steps}"

    def index_of(fragment: str, where: str) -> int:
        for index, step in enumerate(steps):
            if fragment in step:
                return index
        raise AssertionError(f"§ Write protocol has no {where} step: {steps}")

    gate = index_of("find-gap", "gap gate")
    filing = index_of("create-github-issues", "filing")
    comment = index_of("omment the gaps", "accepted-gap comment")
    assert gate < filing, "the gap gate must run before the filing step"
    assert filing < comment, "the accepted-gap comment must follow the filing step"
    assert "find-gap-issue" in steps[gate]


def test_build_may_comment_but_not_edit_or_close_an_issue():
    head = frontmatter(read(BUILD))
    assert re.search(
        r"action: shell,\s+resource: 'gh issue comment \*',\s+effect: allow", head
    ), "build.md does not grant `gh issue comment *`"
    assert "gh issue edit" not in head
    assert "gh issue close" not in head
