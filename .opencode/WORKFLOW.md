---
title: "Workflow — hub-and-spoke agent model"
status: accepted
author: "padawont"
date: 2026-11-03
tags: []
sources: []
last_audit_date: 2026-11-18
related_docs: []
---

# Workflow — hub-and-spoke agent model

How the roster agents compose. Defines the runbook, the topology, the two flows,
the handoff contract, and how a run ends. It describes the interaction model the
primary agent (`build`) executes — not the agents themselves (see
`./.opencode/agents/`).

## Runbook

The executable sequence. `build` follows these steps in order, launching the spoke
each step names and waiting for its report. Criteria, report shapes and merge rules
live in `./.opencode/REVIEW.md` and each spoke's own file; this section owns order
only.

| # | Step | Launch | Input → output |
|---|---|---|---|
| 0 | Read the plan | — | PKM target(s) → step 1; `pipeline-config.yaml` → code lane, `./.opencode/skills/rs-implementation-pipeline/SKILL.md` § Stage Dispatch Loop; a committed ops plan → § Flow B |
| 1 | Brief the work | `worker`, one brief per group of ≤3 files | text brief → `handoff` |
| 2 | Collect targets | — | `handoff.done` paths; every newly written file joins the panel |
| 3 | Review | panel by preset: `core` = source, accuracy, structure (`01`/`02` and delta passes); `full` = all nine (`03`/`04`/`05` and new files) | target (+ siblings) → one-issue envelopes |
| 4 | Merge | — | envelopes → merged report + `settled`/`deferred` ledger |
| 5 | Fix | one `editor` per file, up to five ordered issues, serial on that file | filtered report → `changes`/`questions` |
| 6 | Converge | delta panel on changed hunks | new issues → step 4; zero → step 7; cap 3 |
| 7 | Report | — | merged report + fix chain; an ops run ends with the `cluster-worker` payload |

Aliases: Flow D is this table's steps 2–6; Flow B is step 7. The labels stay for
existing references. `cluster-worker` chaining rules are in § Flow B.

## Coordination Rule

**No spoke spawns another spoke.** Only the primary agent holds the spawn grant —
`build` (canonical), with `runesmith` kept as its legacy alias; every
handoff goes through it, and it is the only agent that speaks to the human.
Two lanes run under it: the PKM pipeline (the spokes `worker`, `editor`,
`cluster-worker`, `spec-writer`, the hub-launched `find-gap` gate, and the review
panel of five integrity facets plus four WAF pillars) and the code pipeline (the
`rs-*` specialists).

Fan-out and merge are primary-only, and this section is their canonical home:
no reviewer, worker, editor, `spec-writer` or `cluster-worker` launches another
reviewer or merges reviewer reports. Other files link to § Coordination Rule for
that rule rather than restating it; the reviewer roster itself is owned by
`./.opencode/REVIEW.md` (§ The Review Plane).

`find-gap` joins that fan-out: a batch of drafted issue bodies runs as one lane
per draft, and the gate's order and rules are owned by
`./.opencode/skills/find-gap-issue/SKILL.md`. It reads, reports and stops — it
never edits, never files and never comments.

**Code lane.** The `rs-*` roster and its per-stage dispatch are owned by
`./.opencode/skills/rs-implementation-pipeline/SKILL.md` § Stage Dispatch Loop.
This file does not enumerate them, and the topology below shows the PKM spokes
only.

**Permission caveat.** The `permissions:` blocks are applied when an agent is
launched as a subagent — the path `build` uses — but that path has not been
measured. `./tests/README.md` finding 3 records that the blocks are not applied on
the `opencode run` CLI path, and that whether a real `subagent` launch applies them
is still open. Treat a block as the intended limit, not a measured one, and do not
treat a stated `deny` as enforced outside the subagent path.

## Issue Contract

Every issue read or filed follows `./.opencode/GITHUB-ISSUES.md`. The `gh`
commands live in `./.opencode/skills/create-github-issues/SKILL.md`.

## Topology

```
                            +----------+
                            |  worker  |
                            +-----+----+
                                  |
     +-----------+                |                +----------+
     | reviewer-*+----------------+----------------+  editor  |
     +-----------+                |                +----------+
                                  |
                          +-------+---------+
                          |      build      |
                          |    (primary)    |
                          +-------+---------+
                                  |
     +-------------+              |              +-------------+
     | spec-writer +--------------+--------------+ cluster-    |
     +-------------+              |              |  worker     |
                                  |              +-------------+
     +-------------+              |
     |  find-gap   +--------------+
     +-------------+
                                  |
                                  v
                             [  HUMAN  ]
```

Every arrow is `build -> spoke -> build`. No `spoke -> spoke` arrow exists anywhere:
a lane never calls its own reviewer, an editor is never launched by a reviewer,
and a `cluster-worker` never launches its successor. `[ HUMAN ]` hangs off
`build` only: a `cluster-worker` that needs a decision escalates upward.

## Flow D — Parallel Batch (alias for Runbook steps 2–6)

```
                          build
                             |
        +---------+---------+-----------+---------+
        v         v         v           v         v
     worker    worker    worker      worker    worker        one lane per document
        |         |         |           |         |
        +---------+---------+-----------+---------+
                            |
                            v
                  review pass (one panel per lane)
        integrity: source accuracy scope structure overlap
        pillars:   reliability security operations performance
                            |
                            v
                  build <- merge; ledger: settled[]
                            |
                     one editor per file, serial
                            v
                        editor #1 -> issues A, B
                        editor #2 -> issues C, D
                            |
                            v
                  delta pass on changed hunks only
                            |
                  0 new issues -> report
                 >0 new issues -> fix chain (cap 3 passes)
```

Each lane is isolated — one document, one panel, one merged report, one fix
chain. Lanes do not wait for each other; the only barrier is the `overlap`
comparison, which `build` supplies as sibling drafts — or, for a `dry-audit`
run, as the explicit cross-reference list. `N = 1` is a single-document review.
Each column boundary is a handoff through `build` — the vertical arrows show
data flow, not agent-to-agent calls.

The fix chain is serial per file: same-file writes race otherwise. One editor takes
one file and up to five ordered issues in a single launch. The first pass
runs the full panel; later passes are delta-only and cannot re-file a settled
issue (`./.opencode/REVIEW.md` § Review Passes).

Flow D and Flow B are aliases for Runbook steps 2–6 and step 7 — the labels stay
because external documents reference them; no Flow A or Flow C is documented.

## Flow B — Operational Chain (alias for Runbook step 7)

```
   build      --plan JSON: step_range 1-6--> cluster-worker #1
   build      <--handoff payload------------  cluster-worker #1
   build      --plan JSON: step_range 7-12-> cluster-worker #2
        ... strictly sequential; stop on refused or failed
```

`build` chains workers one handoff payload at a time. The whitelist it
executes is the contract in `./.opencode/contracts/cluster-worker.md`. Every
`cluster-worker` run ends in exactly one of three payloads, discriminated by
`status`
(`./.opencode/agents/cluster-worker.md` § Output Contract): `completed` carries
`chain_complete` and `next_worker_input`; `refused` and `failed` carry neither, because
neither can be chained. `next_worker_input` is
`{ plan_id, step_section, step_range }`; on `chain_complete: true` it is `{}`.
`build` launches the next worker only on a `completed` payload whose
`chain_complete` is `false`, passing that `next_worker_input` as the launch input.
When `chain_complete` is `true` the slice ended the plan and no further worker is
launched. A `refused` or `failed`
payload always stops the chain. No worker ever spawns its successor.

## Handoff Contract

Every spoke owns its own return schema; nothing is restated here.

| Spoke | Contract | Owner |
|---|---|---|
| `worker` | `handoff:` block (`done` / `next` / `blocked`) | `./.opencode/agents/worker.md` |
| `find-gap` | gap report JSON — `gaps` with a literal `proposal`, `unresolved`, `verdict` | `./.opencode/agents/find-gap.md` § Output Contract |
| `reviewer-*` | `./.opencode/agents/reviewer-*.md` (the one key each populates — one issue per pass); envelope shape per `./.opencode/REVIEW.md` § Reviewer Report | `./.opencode/agents/reviewer-*.md` for the criterion; `./.opencode/REVIEW.md` § Reviewer Report for the shape |
| merged review report | `./.opencode/REVIEW.md` § Merged Report, plus the `settled` / `deferred` ledger | `./.opencode/REVIEW.md` |
| `editor` | `changes:` report | `./.opencode/agents/editor.md` |
| `spec-writer` | spec report | `./.opencode/agents/spec-writer.md` |
| `cluster-worker` | plan JSON in; `completed` / `refused` / `failed` JSON out | `./.opencode/agents/cluster-worker.md` (§ Output Contract, § Refusal, § Failed) |

## Termination

| Condition | Action |
|---|---|
| A pass adds zero new issues | Stop the lane; report the merged report and the fix chain |
| 3 passes reached (PKM) / `review.max_cycles` (code) | Stop, report what's still open as `needs_recheck` |
| A `needs-human` finding or a blocking `unresolved` item | Escalate immediately; never retry hoping it clears |
| A lane blocked | Other lanes continue; batch reports partial |
| `cluster-worker` `status: "refused"` | Stop the chain; report the refusal payload — shape owned by `./.opencode/agents/cluster-worker.md` § Refusal. No step inside `step_range` was dispatched. |
| `cluster-worker` `status: "failed"` | Stop the chain; report the failed payload — shape owned by `./.opencode/agents/cluster-worker.md` § Failed. Part of the slice ran; `state_after` is the report, and no worker resumes automatically. |
| `status: "completed"` + `chain_complete: true` | Chain ends successfully — no next worker is launched; report the final `state_after` |
| `status: "completed"` + `chain_complete: false` | Launch the next worker with `next_worker_input` |

The code lane's cycle cap, recurrence count and escalation triggers are owned by
`./.opencode/skills/rs-implementation-pipeline/SKILL.md` § Escalation Triggers and
§ Review Cycle Loop — this table covers the PKM and ops runs only.

## Escalation

No spoke asks the human. A spoke that needs a decision returns it in its own
report — the decision channels are:

- **PKM lane** — `blocked:`, `questions:`, `status: "refused"`, or a
  `verdict: needs_recheck` report, with `escalate_to: "runesmith"` where the contract
  carries it. `needs_recheck` is the review lane's channel: a reviewer returns that
  verdict, or the merge does, when a finding has nothing on hand to settle it
  (`./.opencode/REVIEW.md` § Verdict Precedence). The editor's `questions:` and the
  worker's `blocked:` are this channel under their own contracts' names, not
  alternatives to it.
- **rs-* lane** — a `needs_input` payload: `recipient: runesmith`, `source`
  (the specialist to relaunch), and `questions[]` carrying `id`, `question`,
  `context`, and `blocking`; emitted per `./.opencode/skills/rs-ask-human/SKILL.md`,
  relayed per `./.opencode/skills/rs-human-responds/SKILL.md`.

`build` puts the question to the human and relaunches. This section is
canonical for the rule: the per-section Agent Behaviour rows
(§ Agent Behaviour in `./02_Knowledge/AGENTS.md` and `./04_ADRs/AGENTS.md`) link
here rather than define the channel themselves, and the same applies to any other
file that still restates it.

## Ownership Matrix

| From | To | Trigger |
|---|---|---|
| `build` | `worker` | a new text brief |
| `worker` | `build` | work done + handoff, including any briefed deletion it refused |
| `build` | `reviewer-<criterion>` | one criterion to judge for a document (+ siblings, or the dry-audit cross-reference list, for `overlap`); the pillar suite only on `03`/`04`/`05` |
| `reviewer-<criterion>` | `build` | one-issue envelope |
| `build` | `editor` | one file per launch, up to five ordered confirmed issues, serial on that file |
| `build` | `editor` | hub-named corrections with no review behind them — a typo, a broken link, a stale path, a value to change |
| `build` | `editor` | a briefed deletion: the source path a worker reported as an archive-move deletion, or any path a brief names for removal |
| `editor` | `build` | change report |
| `build` | `cluster-worker` | a committed plan under `./05_Implementations/` — **Mode B only**: verify, rollback, restart |
| `cluster-worker` | `build` | `completed`, `refused` or `failed` JSON payload |
| `build` | `spec-writer` | a spec or diagram request |
| `build` | `spec-writer` | one confirmed issue on an existing `spec-*.md`, re-issued as a replacement-block request |
| `spec-writer` | `build` | spec report / diagram appended |

Notes — normative, and owned here because each one is a routing consequence of the
table rather than a property of any single spoke:

- **`runesmith` in payloads.** `escalate_to` and `recipient` still carry the string
  `"runesmith"`; read it as the primary agent (`build`).
- **Create vs change.** The human runs the committed plan's create/mutate verbs —
  `kubectl apply`, `helm install`, `helm upgrade` — per `./.opencode/skills/deploy-service/SKILL.md`
  § Guardrails (non-negotiable), Mode A; `build` does not hold them.
  `cluster-worker` runs Mode B only, per the whitelist in
  `./.opencode/agents/cluster-worker.md` § Command Whitelist. The matrix
  is where this split is stated.
- **Deletion has exactly one executor: `editor`.** `worker` never deletes
  (`./.opencode/agents/worker.md` § Negative Constraints), `build` never deletes,
  `spec-writer` never deletes. A deletion reaches `editor` only as an explicit path in
  its brief, under `./01*`–`./05*` and outside `./06_Archive/`
  (`./.opencode/agents/editor.md` § Negative Constraints).
- **Spec issues skip `editor`.** `editor` refuses `./05_Implementations/**/spec-*.md`
  (`./.opencode/agents/editor.md` § Role); the replacement-block row above is the route.
- **Status line.** `build` decides the value; `spec-writer` is the only agent that
  writes the `status:` frontmatter line of a `./05_Implementations/**/spec-*.md`, on that
  directive. The body is `spec-writer`'s append-only replacement blocks
  (`./05_Implementations/AGENTS.md` § Spec files).
- **`source_or_rule`.** Required on every `changes` entry whose trigger is a review
  report; a hub-named correction carries `"hub brief"`. `./.opencode/agents/editor.md`
  § Output Contract links here for this rule rather than restating the trigger.
- **Two spec writers.** `spec-writer` writes the append-only, observed-state
  `./05_Implementations/**/spec-*.md`; `rs-spec-writer` belongs to the code lane
  and turns requirements into implementation specs. A spec request names which
  one it means.
