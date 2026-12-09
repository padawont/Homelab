---
name: rs-review-methodology
description: >
  Coordinate structured code reviews using a 7-step checklist
  (Correctness, Conventions, Test Coverage, Documentation, Secrets,
  Scope Creep, Security) across full, quick, and security review types.
license: MIT
compatibility: opencode
metadata:
  plugin: "@runicengines/opencode-runesmith"
  workflow: planning
  audience: developers
  trigger: chained
---

## Purpose

Orchestrate pull request reviews with a repeatable methodology. Applies a 7-step checklist, classifies findings by severity (S1–S5), and produces a structured review report. Supports three review types — full, quick, and security — each with a tailored subset of checklist items and depth requirements.

## When to Invoke

- `rs-reviewer` loads this for the pillar-to-checklist map before a pass.
- A pull request needs a structured review report.
- The user requests a specific review type (full, quick, security).

This skill maps checklist steps onto the four WAF pillars; it never launches
another reviewer. Fan-out belongs to RuneSmith (`./.opencode/WORKFLOW.md`
§ Coordination Rule).

Do NOT invoke when:

- The review is purely informal or conversational.
- No code diff or PR description is available.

## Workflow Steps

### 1. Load PR context

Accept the PR diff, description, and any existing review comments. Determine the review type from user input or by chaining metadata.

### 2. Run the 7-step checklist

For **full** reviews, evaluate all 7 steps. For **quick** reviews, evaluate steps 1, 4, 5 only. For **security** reviews, evaluate steps 1, 7 only.

| #   | Step                                           | Full | Quick | Security |
| --- | ---------------------------------------------- | ---- | ----- | -------- |
| 1   | Correctness — logic, edge cases, data flow     | Yes  | Yes   | Yes      |
| 2   | Conventions — style, naming, patterns          | Yes  | No    | No       |
| 3   | Test Coverage — new tests, existing breakage   | Yes  | No    | No       |
| 4   | Documentation — API docs, inline comments      | Yes  | Yes   | No       |
| 5   | Secrets — hardcoded keys, tokens, credentials  | Yes  | Yes   | No       |
| 6   | Scope Creep — unrelated changes, feature bloat | Yes  | No    | No       |
| 7   | Security — injection, auth, data exposure      | Yes  | No    | Yes      |

### 3. Classify each finding by severity

Assign one of S1–S5 per finding using the rs-review-severity matrix.

### 4. Generate structured report

Produce a YAML report containing:

- `review_type`: full | quick | security
- `checklist`: per-step status (pass | fail | skip) with findings
- `findings`: list of individual findings with severity, file, line, description, recommendation
- `summary`: total findings, S1 count, S2 count, verdict (approve | changes-requested | blocked)

### 5. Map to the four pillars

The seven steps are distributed across the four WAF pillars; each `rs-reviewer`
launch judges one pillar and returns one issue:

| pillar | steps and rulebooks |
|---|---|
| `reliability` | steps 1 (correctness) and 3 (test coverage) |
| `security` | steps 5 (secrets) and 7 (security) |
| `operations` | steps 2 (conventions), 4 (documentation) and 6 (scope creep) |
| `performance` | no step in this checklist — judged from `rs-review-code` § 9-Category Checklist (category 9) and `rs-review-architecture` |

`cost` is omitted (`./.opencode/REVIEW.md` § The Review Plane). This skill never
chains a downstream reviewer — RuneSmith launches the panel.

## Output Format

```yaml
review_type: full
checklist:
  correctness: pass
  conventions: fail
  test_coverage: pass
  documentation: pass
  secrets: pass
  scope_creep: pass
  security: pass
findings:
  - severity: S2
    file: src/auth.py
    line: 42
    step: conventions
    description: Function exceeds 50-line limit
    recommendation: Extract helper functions
summary:
  total_findings: 3
  s1_count: 0
  s2_count: 1
  s3_count: 2
  verdict: changes-requested
```

## Required Permissions

| Tool  | Required | Scope                 | Purpose                         |
| ----- | -------- | --------------------- | ------------------------------- |
| read  | Yes      | PR diff, source files | Read PR context and code        |
| grep  | Yes      | Source tree           | Search for patterns in findings |
| bash  | Yes      | git                   | Get PR diff and metadata        |
| edit  | No       | —                     | Read-only review skill          |
| write | No       | —                     | Read-only review skill          |

## Pillar Rulebooks

| Skill | Read by | Purpose |
| --- | --- | --- |
| rs-review-severity | every pillar launch | classify the one issue S1–S5 |
| rs-review-security | `security` launch | security domain detail |
| rs-review-code | `operations` / `performance` launch | code quality detail |
| rs-review-architecture | every launch | WAF pillar definitions (cost omitted) |

## See Also

- rs-review-severity — S1–S5 classification matrix
- rs-review-security — security domain detail
- rs-review-code — Google Engineering Practices code review
- rs-review-architecture — Azure WAF pillar review (four pillars, cost omitted)
