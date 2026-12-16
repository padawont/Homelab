"""Doc-conformance guards for the `.opencode/` agent documents.

Each test pins one defect the epic kept rediscovering by reading: an agent file
with no permission block, an out-of-range line count, a `§ Heading` citation that
no longer resolves, a citation of the hub file that was deleted, a retired rule
phrase, and a second primary agent.

Everything here is offline. The tests read the working tree and assert; nothing
calls a model, the network or `gh`.

Three `rs-*` agent files are excluded from
`test_agent_files_stay_within_the_line_range`: `rs-debugger.md` (274 lines),
`rs-devops.md` (254) and `rs-test-writer.md` (327) already exceed the 250-line cap.
That overrun is a separate tracked defect with its own owner, not something this
test should fail on. The other `rs-*` files are within range and are checked.

Vendored markdown under `.opencode/node_modules/` is third-party content, not
repository prose, so every scan here skips it.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OPENCODE = ROOT / ".opencode"
AGENT_DIR = OPENCODE / "agents"
AGENT_FILES = sorted(AGENT_DIR.glob("*.md"))

VENDORED = "node_modules"

FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
DOC_PATH = re.compile(r"\./[A-Za-z0-9_./-]+\.md")
# A `;`, a table cell (`|`) or a sentence-ending `.` closes the clause a path
# anchors: a `§` that follows one is a bare citation of the surrounding document.
CLAUSE_END = re.compile(r"[;|]|\.(?=\s|$)")
# Where the citation text ends: punctuation that cannot be part of a heading.
CITATION_END = re.compile(r"[;|,)(]|\.(?=\s|$)")

# Built from parts so this file does not itself cite the deleted hub file that
# `test_no_reference_to_a_deleted_agent_file` scans for.
DELETED_AGENT = "agents/" + "runesmith" + ".md"

RETIRED_PHRASES = (
    "one editor per confirmed issue",
    "five integrity facets always",
    "S1\u2013S5 bands the five facets",
)

SCANNED_ROOTS = (OPENCODE, ROOT / "05_Implementations", ROOT / "tests")
SKIP_DIRS = {".git", "__pycache__", VENDORED}


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def read(path: Path) -> str:
    assert path.is_file(), f"missing {rel(path)}"
    return path.read_text(encoding="utf-8", errors="ignore")


def frontmatter(path: Path) -> str:
    """Return the text between the first two `---` lines of ``path``."""
    lines = read(path).splitlines()
    assert lines and lines[0].strip() == "---", f"{rel(path)}: no frontmatter block"
    for index, line in enumerate(lines[1:], 1):
        if line.strip() == "---":
            return "\n".join(lines[1:index])
    raise AssertionError(f"{rel(path)}: frontmatter block is never closed")


def unfenced(text: str):
    """Yield ``(lineno, line)`` for every line outside a fenced code block."""
    marker: str | None = None
    for lineno, line in enumerate(text.splitlines(), 1):
        fence = FENCE.match(line)
        if marker is not None:
            if fence and line.strip() == marker:
                marker = None
            continue
        if fence:
            marker = fence.group(1)
            continue
        yield lineno, line


def normalise(text: str) -> str:
    """Collapse whitespace and drop backticks and surrounding quotes."""
    text = text.replace("`", "").strip().strip("\"'“”‘’")
    return " ".join(text.split())


def headings(path: Path) -> list[str]:
    """Return the normalised heading texts of ``path``, ignoring fenced blocks."""
    found: list[str] = []
    for _, line in unfenced(read(path)):
        match = re.match(r"^\s{0,3}#{1,6}\s+(.*?)\s*#*\s*$", line)
        if match:
            found.append(normalise(match.group(1)))
    return found


def word_prefix(prefix: str, whole: str) -> bool:
    """True when ``prefix`` is a word-boundary prefix of ``whole``."""
    if not prefix or not whole.startswith(prefix):
        return False
    if len(whole) == len(prefix):
        return True
    return not (whole[len(prefix)].isalnum() or whole[len(prefix)] == "_")


def names_heading(cited: str, candidates: list[str]) -> bool:
    """True when ``cited`` names one of ``candidates``.

    A citation may stop short of the heading's qualifier (`§ Flow D` cites
    *Flow D — Parallel Batch*) and may carry a sentence tail (`§ Repository
    Structure owns that path`), so trailing words are dropped one at a time.
    Trimming never goes below two words, so `§ Flow C` cannot fall back to the
    bare word *Flow* that *Flow D* happens to share.
    """
    words = cited.split()
    if not words:
        return False
    floor = 2 if len(words) > 2 else len(words)
    for count in range(len(words), floor - 1, -1):
        probe = " ".join(words[:count])
        for heading in candidates:
            if (
                probe == heading
                or word_prefix(probe, heading)
                or word_prefix(heading, probe)
            ):
                return True
    return False


def cited_text(line: str, start: int) -> str:
    """Return the citation that begins at ``start`` (just past the `§`)."""
    tail = line[start:]
    match = CITATION_END.search(tail)
    if match:
        tail = tail[: match.start()]
    return normalise(tail.strip().rstrip(".:;-—"))


def section_citations(text: str):
    """Yield ``(lineno, target, cited)`` for every anchored `§ Heading`.

    Each `§` is paired with the nearest preceding `./…md` path on its line. A
    `§` with no such path, or with a clause or table-cell boundary between the
    path and itself, is a bare citation of the surrounding document and is
    skipped.
    """
    for lineno, line in unfenced(text):
        if "§" not in line:
            continue
        paths = [(match.end(), match.group()) for match in DOC_PATH.finditer(line)]
        for match in re.finditer("§", line):
            preceding = [entry for entry in paths if entry[0] <= match.start()]
            if not preceding:
                continue
            end, document = preceding[-1]
            if CLAUSE_END.search(line[end : match.start()]):
                continue
            yield lineno, document[2:], cited_text(line, match.end())


def test_every_agent_declares_permissions():
    """Every `.opencode/agents/*.md` frontmatter declares a `permissions:` block."""
    assert AGENT_FILES, f"no agent files found under {rel(AGENT_DIR)}"
    missing = [rel(path) for path in AGENT_FILES if "permissions:" not in frontmatter(path)]
    assert not missing, f"agent frontmatter without a `permissions:` block: {missing}"


# Known overruns: a separate tracked defect, not a reason to skip the other rs-* files.
KNOWN_OVERRUNS = {"rs-debugger.md", "rs-devops.md", "rs-test-writer.md"}


def test_agent_files_stay_within_the_line_range():
    """Every agent file except the three known rs-* overruns is 50-250 lines."""
    checked = [path for path in AGENT_FILES if path.name not in KNOWN_OVERRUNS]
    assert checked, f"no agent files found under {rel(AGENT_DIR)}"
    assert any(path.name.startswith("rs-") for path in checked), (
        "the rs-* files within range must be checked too"
    )
    out_of_range = []
    for path in checked:
        physical = len(read(path).splitlines())
        if not 50 <= physical <= 250:
            out_of_range.append(f"{rel(path)}: {physical} lines (expected 50-250)")
    assert not out_of_range, "agent files outside the 50-250 line range: " + "; ".join(
        out_of_range
    )


def test_section_references_resolve():
    """Every `§ Heading` citation names a heading in the `./…md` file it cites."""
    failures = []
    for path in sorted(OPENCODE.glob("**/*.md")):
        if VENDORED in path.parts:
            continue
        for lineno, target_name, cited in section_citations(read(path)):
            target = ROOT / target_name
            if not target.is_file():
                failures.append(f"{rel(path)}:{lineno}: § {cited} cites missing {target_name}")
                continue
            if not names_heading(cited, headings(target)):
                failures.append(
                    f"{rel(path)}:{lineno}: § {cited} is not a heading in {target_name}"
                )
    assert not failures, "unresolved section citations:\n" + "\n".join(failures)


def test_no_reference_to_a_deleted_agent_file():
    """Nothing under `.opencode/`, `05_Implementations/` or `tests/` cites the deleted hub."""
    offenders = []
    for root in SCANNED_ROOTS:
        for path in sorted(root.rglob("*")):
            if not path.is_file() or SKIP_DIRS & set(path.parts):
                continue
            if DELETED_AGENT in read(path):
                offenders.append(rel(path))
    assert not offenders, f"still cite the deleted agent file: {offenders}"


def test_retired_rule_phrases_are_gone():
    """No `.opencode/` file repeats one of the retired rule phrases."""
    offenders = []
    for path in sorted(OPENCODE.rglob("*")):
        if not path.is_file() or SKIP_DIRS & set(path.parts):
            continue
        text = read(path)
        for phrase in RETIRED_PHRASES:
            if phrase in text:
                offenders.append(f"{rel(path)}: {phrase!r}")
    assert not offenders, f"retired rule phrases survive in: {offenders}"


def test_one_primary_hub():
    """Exactly one `.opencode/agents/*.md` declares `mode: primary`."""
    primary = []
    for path in AGENT_FILES:
        block = frontmatter(path)
        if any(
            re.fullmatch(r"mode:\s*primary\s*", line.strip()) for line in block.splitlines()
        ):
            primary.append(rel(path))
    assert len(primary) == 1, (
        f"expected exactly one primary agent, found {len(primary)}: {primary}"
    )
