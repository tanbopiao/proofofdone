# proofofdone · Trustworthy Delivery Kit for AI Agents

> **Set the yardstick before you start; grade the artifact, not the words; log every failure so it never repeats.**
> Pure Python standard library, zero third-party dependencies, no private infrastructure required.
>
> [中文](README.md)

## The problem

Three classic ways AI agents lose trust:

1. **Misunderstood scope** — nobody defined "done" before work started;
2. **Fake completion** — the agent reports success, but the artifact is missing or substandard;
3. **Repeat failures** — nothing was recorded last time, so the same mistake happens again.

proofofdone turns these into one machine-checkable loop:

| Component | When | What it does |
|---|---|---|
| `criteria` (criteria-first) | before work | Write "done" as an executable criteria set (JSON, shippable with the task) |
| `acceptance` | at delivery | Grade the on-disk artifact against criteria; explainable report, fail-closed |
| `rework` | after failure | Classify failure modes, append-only rework log, distill negative truths into new criteria |

## Quick start

```bash
pip install proofofdone   # or run from source, zero deps
```

```python
from proofofdone import CriteriaSet, Criterion, ArtifactRef, accept

# 1) Criteria-first: define "done" before starting
cs = CriteriaSet(task="Produce quarterly summary")
cs.add(Criterion("C1", "file_exists", "summary file on disk", {"path": "summary.md"}))
cs.add(Criterion("C2", "file_contains", "has conclusion", {"path": "summary.md", "text": "结论"}))

# 2) Acceptance: machine-grade the artifact, explainable report
report = accept(cs, ArtifactRef("file", "summary.md", "quarterly summary"))
print(report.to_markdown())   # per-criterion result × evidence × rationale
print(report.passed)          # fail-closed: any miss => REJECT

# 3) Rework: log the failure
from proofofdone import ReworkLog, ReworkRecord
ReworkLog("REWORK_LOG.md").append(ReworkRecord(
    "", "missing conclusion", "C2 FAIL", "logic", "add conclusion, re-accept"))
```

CLI (minimal verdict interface):

```bash
proofofdone criteria "Produce quarterly summary" -o criteria.json
proofofdone accept criteria.json --file summary.md     # exit code 0/1
```

## Criterion kinds (v0.1)

| kind | params | verdict |
|---|---|---|
| `file_exists` | `path` | artifact file really exists |
| `file_contains` | `path`, `text` | file contains given text |
| `file_regex` | `path`, `pattern` | file matches regex |
| `text_contains` | `text`, `needle` | artifact text contains snippet |
| `cmd_ok` | `command` | acceptance command exits 0 |

## Design principles

1. **Criteria-first**: the yardstick precedes the work; serializable, re-runnable, shippable;
2. **Artifact speaks**: acceptance only trusts on-disk artifacts and re-runnable commands;
3. **Fail-closed**: missing artifacts or criterion errors are REJECT, never faked success;
4. **Rework log**: append-only; wrong criteria get logged too (criteria are audited as well);
5. **Zero deps**: stdlib only; `python3 verify.py` for one-shot self-verification.

## Roadmap

- v0.1: three components + CLI verdict interface (this version)
- v0.2: MCP server wrapper; richer criteria DSL (URL, directory-structure criteria)
- v0.3: controlled A/B task suite and benchmark report

## License

Apache-2.0. A community practice tool; not any official certification.
