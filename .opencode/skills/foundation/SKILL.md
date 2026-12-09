---
name: foundation
description: >
  Entry-point skill for ONE GitHub issue and ONE pipeline stage. Lays
  groundwork only: audits the current stage, checks its GitHub sub-issue,
  assembles the plan inline in the main chat with a big-chunk section,
  emits the full plan to RuneSmith, then STOPS. Never writes stage content,
  never auto-chains, never plans downstream stages. Use when starting (or
  re-entering) a single issue's next stage before any content exists.
---

# foundation

Read-only groundwork layer executed by RuneSmith. Sets up ONE stage of ONE
issue so `research` can consume the plan passed in chat.

> Agent handoff model: RuneSmith dispatches this skill as the hub — see
> `./.opencode/WORKFLOW.md`.

## When to use

- Starting or re-entering a single GitHub issue's next stage.
- No plan exists yet for this issue + stage in the session.
- The user asks "set up groundwork for issue #N, stage Sx".

## When NOT to use

- Writing/verifying stage content (research, implement, dry-audit,
  loop-validation).
- More than one issue or more than one stage in scope — stop and ask.
- A plan for this stage already exists in the session (mid-pipeline
  re-entry goes straight to research).
- rs-* software tasks — foundation is PKM-only.

## Workflow

1. Confirm scope — ONE issue + ONE stage (user-specified, or auto-detect
   the first unstarted stage for the issue). If scope includes multiple
   issues or stages, stop and ask the user via `question` — never fan out.
2. Stage audit — for THIS stage only, list existing artifacts
   (repo-relative paths) and gaps in a status table. Downstream stages get
   a single `follow-up` line each — no TODOs, no plan sections.
3. Missing sub-issue check — if this stage lacks its GitHub issue, WAIT-ONLY:
   print ready-to-paste sub-issue info (title, body, parent epic — draft from
   `./.opencode/GITHUB-ISSUES.md` § Skeletons; dependency order from
   `./AGENTS.md` § Dependency Rules; never run gh), then pause until the user
   confirms filing in another session. Filing that body must pass the
   `find-gap` gate first (`./.opencode/skills/find-gap-issue/SKILL.md`) — say so
   in the printed info.
4. Candidate source — list ONE official docs or GitHub URL per planned
   file. Do NOT webfetch — verification is research's job.
5. Broad TODO — one main todo for this stage.
6. Assemble the plan inline in the main chat (no file is written):
   - one big-chunk section for THIS stage: deliverable, file list, concept
     per file, dependencies, candidate sources.
   - inline `Skills:` line — `research → implement → loop-validation`, with
     `dry-audit` optional between implement and loop-validation (modular: each
     can run alone; Idea/S1: `implement → loop-validation`; user declines
     implementation: stop after foundation).
   - batch note: the planned file set is written as a Flow D batch —
     `worker` fan-out (one per file) — executed by `implement`. The same files
     are then reviewed and fixed as a second Flow D pass — the reviewer panel
     (five integrity facets, plus four WAF pillars on `03`/`04`/`05`) → hub
     merge → one `editor` per issue — executed by `loop-validation` (or by
     `dry-audit` first, for duplication). `implement` does not review;
     foundation itself stays read-only and never fans out.
   - one row in the top-of-file execution table (Sx | topic | skills chain).
   - downstream stages as `follow-up` lines only.
7. Emit the FULL plan to RuneSmith in the main chat and STOP. Report as
   structured YAML (stage, file list, candidate sources, next skill to
   load) — since nothing persists it, RuneSmith must relay the plan
   verbatim to research and implement. Do NOT load research or implement
   yourself — RuneSmith decides and drives.

> [!IMPORTANT]
> Never create GitHub issues yourself. If the stage lacks one, the pipeline
> pauses until the user files it in another session — no skip path.

> [!NOTE]
> The plan in the main chat is the hand-off contract: foundation assembles
> the big chunk, `research` verifies sources per file and `implement` writes
> the files. All chaining is done by RuneSmith, never by this skill.

## Guardrails

- Do NOT load or chain research or implement — RuneSmith drives.
- Do NOT load rs-* skills.
- Do NOT edit or write ANY file. Allowed: read, glob, grep, todowrite,
  question.
- Do NOT create GitHub issues — wait for the user.
- Do NOT create stage content — that is implement's job.
- Do NOT webfetch — source verification moved to research.
- Downstream stages are follow-up lines only; re-run foundation later for
  the next stage.
