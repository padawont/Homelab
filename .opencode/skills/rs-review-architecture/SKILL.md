---
name: rs-review-architecture
description: >
  Review architecture changes against four WAF pillars (reliability, security,
  operations, performance) with C4 model level detection and per-pillar scoring
  (0-100). Cost is deliberately omitted; resource hygiene sits under operations.
license: MIT
compatibility: opencode
metadata:
  plugin: "@runicengines/opencode-runesmith"
  workflow: planning
  audience: architects
  trigger: chained
---

## Purpose

Provide the pillar definitions and the architecture lens for a code review.
Evaluates PR changes across **four** Well-Architected Framework pillars, assigns
per-pillar scores (0–100), determines the C4 model level of each change, and
produces an overall grade (A–F). It is a rulebook, not an orchestrator: it never
launches or chains another reviewer.

`cost` is deliberately omitted (`./.opencode/REVIEW.md` § The Review Plane). The
dropped cost concern — resource sizing, waste, over-provisioning — is judged under
the `operations` pillar.

## When to Invoke

- `rs-reviewer` loads this for the pillar definitions and C4 level.
- A PR affects system architecture, infrastructure, or cross-cutting concerns.
- The user explicitly requests an architecture lens.

Do NOT invoke when:

- The PR contains only application-level code changes with no architectural impact.
- Architecture review has already been performed in the current session.

## 4-Pillar Checklist (WAF)

| #   | Pillar                 | Focus Areas                                                             |
| --- | ---------------------- | ----------------------------------------------------------------------- |
| 1   | Reliability            | Fault tolerance, disaster recovery, backup strategy, redundancy, SLAs   |
| 2   | Security               | Zero-trust, network security, identity, encryption, secrets management  |
| 3   | Operational Excellence | Monitoring, logging, alerting, deployment automation, runbooks          |
| 4   | Performance Efficiency | Scaling strategy, caching, CDN, data partitioning, latency optimisation |

## C4 Model Levels

| Level | Name           | Scope                                                          |
| ----- | -------------- | -------------------------------------------------------------- |
| L1    | System Context | System boundaries, external actors, system dependencies        |
| L2    | Container      | High-level technology choices, service boundaries, data stores |
| L3    | Component      | Internal module structure, interfaces, design patterns         |
| L4    | Code           | Specific classes, functions, data structures                   |

## Scoring and Grading

Per-pillar score: 0–100 based on completeness and correctness of the pillar's concerns.

Overall grade is the mean of the four pillar scores:

| Grade | Score Range |
| ----- | ----------- |
| A     | 90–100      |
| B     | 75–89       |
| C     | 60–74       |
| D     | 40–59       |
| F     | 0–39        |

## Workflow Steps

### 1. Determine C4 level

Identify the C4 abstraction level of the change: System Context, Container, Component, or Code.

### 2. Evaluate Reliability pillar

Assess fault tolerance, redundancy, backup, disaster recovery coverage.

### 3. Evaluate Security pillar

Review zero-trust compliance, network segmentation, identity, encryption.

### 4. Evaluate Operations pillar

Check monitoring, logging, alerting, deployment automation, runbooks, and
resource hygiene (the omitted cost concern).

### 5. Evaluate Performance pillar

Review scaling strategy, caching, CDN, data partitioning, latency.

### 6. Return the one issue

The reviewer files **one issue per launch** — its highest-band defect under the
launched pillar (`./.opencode/agents/rs-reviewer.md` § One Issue Only). A pillar
with no issue scores 100 for that pass.

## Output Format

```yaml
architecture_review:
  c4_level: L3
  pillar_scores:
    reliability: 85
    security: 92
    operations: 88
    performance: 80
  overall_grade: B
  summary:
    total_findings: 1
    s1_count: 0
    s2_count: 0
    s3_count: 1
    s4_count: 0
```

## Required Permissions

| Tool  | Required | Scope                          | Purpose                          |
| ----- | -------- | ------------------------------ | -------------------------------- |
| read  | Yes      | Source, infrastructure, config | Read architecture-relevant files |
| grep  | Yes      | Source tree                    | Search for architecture patterns |
| bash  | Yes      | git                            | Get PR diff                      |
| edit  | No       | —                              | Read-only review skill           |
| write | No       | —                              | Read-only review skill           |

## Read By

| Skill | Purpose |
| --- | --- |
| rs-reviewer | pillar definitions and C4 detection |
| rs-review-methodology | pillar-to-checklist map |
| rs-review-severity | classify the one issue S1–S5 |

## See Also

- rs-review-methodology — pillar-to-checklist map
- rs-review-severity — severity classification
- Azure WAF — https://learn.microsoft.com/en-us/azure/well-architected/
- C4 Model — https://c4model.com/
