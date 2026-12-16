---
title: "Review contract — four WAF pillars, five integrity facets, one merged report"
status: accepted
author: "padawont"
date: 2026-11-03
tags: []
sources: []
last_audit_date: 2026-11-26
related_docs: []
---

# Review contract — four WAF pillars, five integrity facets, one merged report

How the Homelab PKM review works. Owns the roster, the report shape, the
one-issue rule, the convergence loop and the verdict precedence — the facts
`build`, `editor`, `spec-writer`, `research`, `dry-audit` and
`loop-validation` all depend on. Each reviewer's own criterion lives in its
agent file; this contract owns everything shared.

Fan-out, merge and the hub-and-spoke rule — why a reviewer never calls another
reviewer — are defined in `./.opencode/WORKFLOW.md` § Coordination Rule.

## Review in one page

1. Launch one reviewer per criterion in the panel preset (`core` or `full`,
   § Panel composition). Each returns at most one issue (§ One Issue Per Reviewer).
2. Merge the envelopes into one report plus the `settled`/`deferred` ledger
   (§ Merged Report).
3. Fix: one `editor` per file, up to five ordered issues, serial on that file
   (§ Review Passes).
4. Delta pass on changed hunks; stop when a pass adds no new issue; cap 3.
5. A `needs-human` finding or a blocking `unresolved` item escalates at once
   (§ Verdict Precedence).

## The Review Plane

One review pass runs up to nine independent, read-only reviewers. Each judges a
single criterion and returns a single issue.

### Integrity facets — the document plane

They judge the **document**: is its evidence real, are its values right, does it
sit and read where it should, does it repeat another note?

| type | agent | question it answers | band |
|---|---|---|---|
| `source` | `reviewer-source` | Is every cited URL or `./` repo path live, authoritative, and does it actually say what's claimed? | P1–P2 |
| `accuracy` | `reviewer-accuracy` | Are commands, keys, defaults, ports and versions correct for *this* homelab? | P1–P2 |
| `scope` | `reviewer-scope` | Correct folder and depth (P3); homelab relevance per `./AGENTS.md` § General Conventions (P4) | P3–P4 |
| `structure` | `reviewer-structure` | Frontmatter, status and heading order; line limit, tags, dates and links | P3–P5 |
| `overlap` | `reviewer-overlap` | Duplicates another note/ADR — link instead of repeat? | P4–P5 |

### WAF pillars — system-stage targets

The pillar plane judges the **system the note describes**: could a reader run it
under this pillar? The pillar set is the Azure Well-Architected Framework with
`cost` deliberately omitted — for a homelab note the cost concern is resource
hygiene, which `operations` judges instead.

| pillar | agent | question it answers | band |
|---|---|---|---|
| `reliability` | `reviewer-reliability` | Backup, restore, disaster recovery, redundancy and failure modes are stated? | P1–P3 |
| `security` | `reviewer-security` | Identity, authorization, TLS, secrets handling and network exposure are stated? | P1–P2 |
| `operations` | `reviewer-operations` | Install, upgrade, monitoring, logging, rollback and resource hygiene are stated? | P2–P3 |
| `performance` | `reviewer-performance` | Sizing, latency, throughput and scaling are stated? | P3–P4 |

### Panel composition

| target | panel |
|---|---|
| `01_Ideas`, `02_Knowledge` | `core` — source, accuracy, structure |
| `03_Research`, `04_ADRs`, `05_Implementations` (including `spec-*.md`) | `full` — all nine (five integrity facets + four pillars) |

Two presets name the composition. A run names one; the target's default applies when
it names none.

- **`core`** — the `source`, `accuracy` and `structure` facets. Default for
  `01_Ideas`/`02_Knowledge`, and for every delta pass.
- **`full`** — the five integrity facets and the four pillars. Default for
  `03_Research`/`04_ADRs`/`05_Implementations`, and for any file the fix chain created
  (`split`, `extract`, `move`).

A pillar reviewer launched on a `01_Ideas` or `02_Knowledge` target returns its
key empty and one non-blocking `unresolved` coverage item — the pillar plane does
not apply there. That is coverage, not a defect. Every other folder whose section
states no pillar posture — including `Templates/`, and paths outside every section
folder such as `./.opencode/`, `./tests/` and the repo root — returns the own pillar
key empty with no coverage item and `folder` per § Reviewer Report (`"N/A"` only
where no section row owns the path). `06_Archive/` is out of review entirely per
§ Reviewer Report.

This section is canonical for the roster: other files link here instead of
re-enumerating the reviewers. There are no per-topic subsets: every target gets
its whole preset whatever the issue topic. A topic that names a reviewer names
*emphasis*, never a reduced set.

A prose `§ Heading` reference to another repo file is `structure`'s; a stale or
missing heading is a P4 `reformat` finding, not `source`'s or `accuracy`'s.

## One Issue Per Reviewer

In a review pass each reviewer returns **exactly one issue**: the highest-band
defect it found, ties broken by the strongest evidence. Not a list, not a top
five — one. The next pass surfaces the next issue, so a file converges one issue
per reviewer per pass.

Two callers are **audits, not review passes**, and are exempt: `research` (a
`source` report across a whole planned file) and `dry-audit` (an `overlap` report
across the whole comparison scope) may return every finding they hold. Their
consumers need the full record; the one-issue rule is about the fix loop.

A reviewer with nothing to report leaves its key empty.

## The Source / Accuracy Boundary

Where `source` and `accuracy` meet, the cited evidence decides which key carries
the finding, and only one does. `source` owns every mismatch between a claim and
the artifact cited for it: when the cited source contradicts the claim, is silent
on it, or cannot be read, the finding is `source`'s and `accuracy` files nothing
for that value. `accuracy` owns a value only when every citation the note offers
for it still asserts it — or the note offers none — and the repo names a
different one. `accuracy` therefore reads the cited artifact before filing and
stops when it does not carry the claim: that defect is already `source`'s.

## Severity Bands

These are the **PKM severity** bands. The code lane's `S1–S5` are a different
scale with different definitions (`./.opencode/skills/rs-review-severity/SKILL.md`)
and the two are never compared or mapped onto each other. The banded shape
follows the severity-level rationale in
https://www.tiobe.com/knowledge/article/severity-levels/ — that source argues for
ordering fixes by level; it does not define these bands, which this section owns.

- **P1** — factually wrong / dead source.
- **P2** — materially misleading; sends the reader down the wrong path.
- **P3** — placement or depth problem; also structure changing what the reader concludes.
- **P4** — pure convention breach, or duplication.
- **P5** — cosmetic or stylistic; never blocks.

This section owns the band text; a reviewer file may narrow its own range (the
tables above do) or link here, never restate or redefine these bands. P1–P2
block, P3–P4 are auto-fixed, P5 is applied freely.

A finding the reviewer could not settle still carries the band it would take if
confirmed, and that band is advisory: it never decides a verdict by itself. The
`needs-human` marker does — see § Fix Hints.

## Fix Hints

`fix_hint` is a closed vocabulary owned here. Every finding carries exactly one
value from the table, and each reviewer emits only the values listed for it.
Consumers — `editor`, `spec-writer`, `dry-audit` — read the value verbatim and
never translate it.

| value | means | emitted by |
|---|---|---|
| `recite` | make the cited evidence carry the claim: repoint the citation, or correct the claim to what the cited source now states | `source` |
| `fix-value` | replace the command, key, default, port or version with the one the repo names | `accuracy` |
| `move` | place the file under the section its content belongs to | `scope` |
| `split` | divide the file at a concept boundary, or split an over-length file | `scope`, `structure` |
| `trim` | remove the passage that is irrelevant to running the service | `scope` |
| `reformat` | correct form — frontmatter, tag, date, heading or link | `structure` |
| `link-instead` | replace the repeated unit with a link to the canonical copy | `overlap` |
| `extract` | hoist the repeated unit into one note both sides link | `overlap` |
| `merge` | collapse the two copies into one | `overlap` |
| `keep` | deliberate repetition; no change | `overlap` |
| `document` | add or correct the passage that covers the pillar concern | all four pillars |
| `create-note` | the Knowledge note a gap needs does not exist | `knowledge-gap` |
| `extend-note` | the note exists and must grow | `knowledge-gap` |
| `re-audit` | the note is stale | `knowledge-gap` |
| `needs-human` | nothing on hand settles it, or the remedy is a human decision | any |

`needs-human` is also the unsettled marker: a finding carrying it makes its
reviewer's verdict `needs_recheck`, and it is what the merge copies into
`unresolved`. The three `knowledge-gap` values fill no reviewer report — they are
in this table so the roster keeps one vocabulary instead of three.

## Reviewer Report

Every reviewer returns the same envelope, with only its own key populated:

```json
{
  "file": "./02_Knowledge/technologies/kubernetes/concepts/ingress.md",
  "folder": "02_Knowledge",
  "types": { "source": [], "accuracy": [], "scope": [], "structure": [], "overlap": [] },
  "pillars": { "reliability": [], "security": [], "operations": [], "performance": [] },
  "unresolved": [],
  "verdict": "clean | issues | needs_recheck"
}
```

A finding carries `severity`, `issue`, `evidence`, `fix_hint`. A reviewer
populates its own key with at most one finding — the audits named in § One Issue
Per Reviewer are the only exception. A finding marked `fix_hint: "needs-human"`
is never dropped.

`unresolved` is always present; its item shape is
`{ "criterion": "...", "issue": "...", "blocking": true | false }`. At merge it
is filled for a reviewer that did not run, crashed, or returned a finding it
could not settle — every such item is `blocking: true`.

A reviewer leaves `unresolved` empty with two exceptions, both `blocking: false`
coverage notes rather than defects: an input the hub did not supply, so part of
its criterion could not be exercised; and a pillar reviewer launched on a
`01_Ideas` / `02_Knowledge` target. It never marks its own item blocking and
never invents another.

A reviewer that cannot settle a *finding* says so on the finding, not in
`unresolved`: it files it with `fix_hint: "needs-human"`, which is both the
marker § Verdict Precedence reads and the pointer the merge follows.

Envelope rules owned here — a reviewer may reference, never redefine them: every
key is always present; `folder` is the section folder the **target path** belongs
to, or `"N/A"` when no row in `./AGENTS.md` § Repository Structure owns that path
— a hub-supplied `folder` that disagrees is ignored, not reported as a finding;
no field is ever `null` (emit an empty list or empty string); `fix_hint` is a
§ Fix Hints value, read verbatim; and `verdict` is one of `clean`, `issues`,
`needs_recheck`, computed per § Verdict Precedence.

`06_Archive` targets are out of review: an archive record is preserved verbatim
and purged after 31 days (`./06_Archive/AGENTS.md` § Conventions), so no reviewer
files against it, and an archive copy is never canonical for `overlap`.

## Merged Report

The panel's reports are merged for one target into the same envelope plus the
`settled` / `deferred` ledgers — the shape `editor` and `spec-writer` consume; who
merges is defined in `./.opencode/WORKFLOW.md` § Coordination Rule. The merge is
mechanical:

1. Concatenate each reviewer's finding into its own key.
2. Dedupe findings that name the same criterion, file, line and defect.
3. Add `settled` and `deferred` ledgers (their shape and lifecycle are in
   § Review Passes). No finding is dropped to make room: with one issue per
   reviewer the merged report is naturally small, and the old per-type cap is gone.
4. Fill `unresolved` from every reviewer that did not run or could not settle,
   then add one blocking item per `needs-human` finding, naming its criterion.

## Review Passes

Review and fix converge; the loop is not open-ended.

```
pass 1        full preset -> merge -> fix chain -> ledger
pass 2..N     delta panel -> merge against ledger -> fix chain
stop          a pass adds zero new issues
cap           3 passes for a PKM target, review.max_cycles for the code lane
```

- **Fix chain.** The hub launches **one `editor` per file per pass**, carrying that
  file's confirmed issues as an ordered list (maximum five), serial on the same file —
  same-file writes race otherwise. The editor applies the list in order and returns
  one `changes` entry per issue; a sixth confirmed issue waits for the next pass.
- **Ledger.** The hub records every issue as `settled` (applied, kept, or answered
  by the human) or `deferred` (confirmed, blocked, carried forward) in
  `./.runesmith/*/pipeline/review-state.json`. A later pass may not re-file a
  settled issue; the hub logs a re-file as `already-settled`.
- **Delta pass.** Reviewers receive the diff and the merged report, and judge only
  changed hunks plus files the editor created (`split`, `extract`, `move`). New
  files get a full pass.
- **Escalation.** A `needs-human` finding or a blocking `unresolved` item ends the
  loop at once with `needs_recheck`; it is never retried hoping it clears.
- **Human questions.** A decision the loop cannot settle is put to the human at
  that point, not after a fixed number of clean rounds. The old
  "7 consecutive clean" question and the 10-round cap are retired.

## Verdict Precedence

Deterministic: the same input always produces the same verdict. Consumers —
`editor`, `loop-validation`, any skill — read the verdict and never paraphrase or
recompute it.

```
any blocking unresolved      -> needs_recheck  (logged in "unresolved" at merge)
else any needs-human finding -> needs_recheck
else any finding at all      -> issues
else                         -> clean
```

`needs_recheck` outranks `issues`: an unresolved finding always reaches the
human, even when a definite P1 or P2 is also present. The P1–P2 findings still
block, and the editor still applies every confirmed issue — the precedence only
decides what `build` escalates.

## Routing

`REVIEW.md` owns which consumer receives which report. A cell naming one
reviewer means the hub launches that reviewer for the consumer, with no merge; a
cell naming the merged report means the consumer receives the merge described
above.

| consumer | gets |
|---|---|
| `editor` | one merged report per file, filtered to that file's ordered issues (maximum five) |
| `spec-writer` | the merged report, one issue per replacement-block request, for `./05_Implementations/**/spec-*.md` targets |
| `loop-validation` | the merged report, posted before the fix chain runs |
| `research` | a hub-launched `reviewer-source` report on the written or planned file's citations; research's own per-file verified list rides alongside it |
| `dry-audit` | a hub-launched `reviewer-overlap` report per file |

A target under `./05_Implementations/**/spec-*.md` goes to `spec-writer`, never to
`editor`: those files are append-only, so the consumer's answer is a replacement
block (`./.opencode/agents/spec-writer.md` § Append-Only and Diagrams), and
`editor` refuses the path outright (`./.opencode/agents/editor.md` § Role).

`knowledge-gap` takes no report. It asks whether a note exists at all, and a file
that does not exist has no target for a reviewer to review.

## Ownership

One fact, one owner. Every other file links here.

| fact | owner |
|---|---|
| reviewer roster (both planes), panel composition | this file, § The Review Plane |
| one-issue rule | this file, § One Issue Per Reviewer |
| envelope, merge, ledger, convergence, verdict | this file |
| severity bands and fix-hint vocabulary | this file |
| one reviewer's criterion and narrowing | `./.opencode/agents/reviewer-<criterion>.md` |
| who fans out, who merges, who escalates | `./.opencode/WORKFLOW.md` § Coordination Rule and § Escalation |
| a consumer's process | its own skill; it links here for the roster and the report |
