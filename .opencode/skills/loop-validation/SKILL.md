---
name: loop-validation
description: >
  Validates and fixes Homelab PKM content with a converging review loop — the
  five integrity facets (source, accuracy, scope, structure, overlap) plus the
  four WAF pillars (reliability, security, operations, performance), hub-merged,
  then one editor per file per pass carrying up to five ordered issues
  (`./.opencode/REVIEW.md` § Review Passes), then delta passes until a pass adds
  no new issue (cap 3). For VALIDATION ONLY: fixing issues in existing
  files/issues, never creating new notes or content from scratch.
---

# loop-validation

> Agent handoff model: this loop is Flow D (parallel batch) — see
> `./.opencode/WORKFLOW.md`; the review contract is `./.opencode/REVIEW.md`.
> Each lane is `review panel -> merge -> one editor per file`, hub-owned; no
> spoke ever calls another spoke.

## When to use

- A user asks to validate/fix an existing PKM file or a set of files.
- A PKM issue needs fact-checking against online sources and repo notes.
- Content needs a section-fit and homelab-fit review before acceptance.

## When NOT to use

- Capturing a new idea, writing a new note, or drafting research from scratch
  (use the normal capture pipeline).
- Non-PKM content (application code, infra configs) — PKM content only.

## Loop model

One lane per file, fixed order:

```
review pass (target's preset) -> merge + ledger -> fix chain -> delta pass
        ^                                                    |
        +---------------- 0 new issues? stop ----------------+
```

| Step | Subagent | Focus |
|---|---|---|
| Producer | `worker` | **Skipped in validation** — the file already exists; `N = 1` review |
| Reviewers | `reviewer-*` | The target's preset: `core` = source, accuracy, structure on `01`/`02`; `full` = all nine on `03`–`05`. Each returns **one issue** |
| Merge | `build` (hub) | Concatenates the reports, dedupes, keeps the `settled` / `deferred` ledger |
| Fix | `editor` | **One editor per file per pass**, up to five ordered issues, serial on the same file |
| Delta | `reviewer-*` | Changed hunks plus files the editor created; cannot re-file a settled issue |

The reviewer roster, panel composition, one-issue rule, envelope and convergence
rules are owned by `./.opencode/REVIEW.md` — this skill does not restate them.
The hub (main agent / `build`) owns the loop, launches the panel, merges,
keeps the ledger, and posts each pass and the final report. No spoke launches
another spoke.

## Reviewer panel

- Launch the whole panel for the target in parallel — the target's preset, not a
  fixed width: `core` = source, accuracy and structure on
  `01_Ideas`/`02_Knowledge`; `full` = all nine on `03_Research`, `04_ADRs` and
  `05_Implementations` (`./.opencode/REVIEW.md` § Panel composition).
- Every delta pass uses `core` regardless of folder, and a file created by the fix
  chain (`split`, `extract`, `move`) gets `full`
  (`./.opencode/REVIEW.md` § Panel composition).
- The hub supplies the target plus sibling drafts for `overlap` only. A pillar
  reviewer on a `01`/`02` target returns a non-blocking coverage item — carry it,
  do not treat it as a defect.
- `reviewer-source` and `reviewer-accuracy` may fetch a cited artifact to read it
  — the web is the gate, never the evidence
  (`./.opencode/agents/reviewer-accuracy.md` § Evidence Order); the other
  reviewers cannot reach the web.
- All nine keys are **always present** in the merged report, even when empty.
  Each finding carries `severity`, `issue`, `evidence`, `fix_hint`.
- `verdict` is read, never recomputed: `./.opencode/REVIEW.md` § Verdict Precedence
  owns it. Do not paraphrase the order.
- `research` and `dry-audit` runs are audits, not review passes: their `source`
  and `overlap` reports may carry every finding they hold.
- Read-only (`edit: deny`); never edits, never delegates, never asks the human.
- Ambiguous or conflicting sources → `needs_recheck`; never guess.

## Editor

- The only agent in the loop that edits files (`edit: allow`).
- **One editor per file per pass, up to five ordered issues**
  (`./.opencode/REVIEW.md` § Review Passes). The hub filters the merged report to
  that file's ordered issues (maximum five); the editor applies them in order and
  returns one `changes` entry per issue. A sixth confirmed issue waits for the
  next pass.
- Apply fixes for **confirmed** issues only, plus any correction the hub names
  directly — see `./.opencode/agents/editor.md` for both sources.
- Every change cites its justification: a **source** (URL or `./` repo-relative
  path) or a **rule** from the relevant AGENTS.md — never silently.
- Output status: `applied`, `deferred`, `unresolved`.
- A finding without evidence is not confirmed: report it in `questions:`, never
  apply it.
- No `webfetch` — verification is the reviewers' job.
- **Ambiguity is reported, never resolved by guessing.** `question` is denied
  for the editor; escalation is the hub's call, not the editor's.

## Workflow

### 1. Gather targets

- Take target file path(s) from the user: a **single** file or a **batch**
  (list or glob).
- If no targets are given or the paths don't exist, stop and ask the user —
  do not invent targets.
- Batch mode: run one lane per file **in parallel** for speed.

### 2. Pass 1 — target's preset

- Launch the panel in parallel, merge, post the merged report.
- Launch **one editor per file per pass, up to five ordered issues**, serial on
  that file (`./.opencode/REVIEW.md` § Review Passes).
- Record each issue in the ledger as `settled` (applied, kept, or answered) or
  `deferred` (blocked, carried forward).

### 3. Delta passes

- Re-run the panel against the diff: changed hunks plus files the editor created.
  Every delta pass uses the `core` preset regardless of the target's folder, except
  a file created by the fix chain (`split`, `extract`, `move`), which gets `full`
  (`./.opencode/REVIEW.md` § Panel composition). Supply the previous merged report
  and the ledger.
- A reviewer that re-files a settled issue is logged as `already-settled` and
  dropped by the hub.
- **Stop** when a pass adds zero new issues.
- **Cap** at 3 passes per file; at the cap, report what is still open as
  `needs_recheck`.

### 4. Ambiguity handling

When the merged report returns `needs_recheck`, or the editor cannot cite a
finding (wrong URL, unclear claim, conflict):

1. The editor reports it as `unresolved` (or `deferred`) — never a silent edit.
2. The hub decides: re-run the reviewer that raised it with a tighter brief, or
   escalate.
3. A `needs-human` finding or blocking `unresolved` item escalates **immediately**
   — the loop does not keep running hoping it clears.
4. Still unresolved → the hub asks the user via the `question` tool. Never
   guess. (The editor cannot ask — `question: deny`.)

## Edge cases

| Case | Behavior |
|---|---|
| Empty / invalid target list | Stop and ask the user — never invent targets |
| URL returns 404 / DNS failure | Dead: `reviewer-source` files `source` P1 |
| URL returns 403 / 5xx / times out | Indeterminate, not dead: `fix_hint: "needs-human"`, verdict `needs_recheck` — escalate immediately |
| Editor can't cite a fix | Report `unresolved`/`deferred` → hub decides → hub asks the user |
| Clean pass 1 | Stop — zero new issues is the stop condition; the old 7-clean-round question is retired |
| Editor creates a file (`split`/`extract`) | It joins the lane and gets `full` in the next delta round |
| Reviewer re-files a settled issue | Hub logs `already-settled` and drops it |

## Report

After the final pass, print a consolidated report per file:

- applied changes with their sources/rules
- remaining issues (incl. any deferred as ambiguous / answered by the user)
- pillar coverage (which pillars were judged, and any coverage note)
- per-pass progress (what changed in each pass, and why the loop stopped)

## Guardrails

- **Validation only** — fix issues in existing files; never author a new note.
  A `split` or `extract` fix may create the one file the merged report names,
  and nothing else.
- Never guess (ambiguous → `unresolved` → hub escalates) or fabricate results.
- **The editor never asks the human** — `question` is denied; the hub escalates.
- **One issue per reviewer; up to five per editor, per file, per pass.** A pass
  cannot fix what it did not file.
- Keep the 3-pass cap and the zero-new-issues stop; do not reintroduce clean-round
  counts.
