# The Research Lab — Specification

## 1. Definition
The Research Lab is a bounded experimentation system that converts candidate ideas into evidence, evidence into synthesis, and synthesis into explicit decisions.

## 2. Main components
1. Queue
2. Loop runner
3. Evidence store
4. Council / synthesis layer
5. Decision layer
6. Cleanup layer
7. Optional dashboard/API layer

## 3. Queue schema
Each experiment record should include:
- `id`
- `title`
- `status`
- `surface`
- `hypothesis`
- `eval`
- `next_action`
- `iterations`
- `last_updated`
- `decision`
- optional metadata fields

### Suggested statuses
- `queued`
- `running`
- `completed`
- `reviewed`
- `done`
- `archived`

### Suggested decisions
- `pending`
- `keep`
- `discard`
- `archive`

## 4. Experiment lifecycle
```text
queued -> running -> completed -> reviewed -> done
queued -> running -> completed -> reviewed -> archived
```

The exact state machine can be simplified, but every implementation should preserve:
- explicit execution
- explicit review
- explicit decision

## 5. Loop runner requirements
The loop runner should:
- pick one eligible experiment
- advance only one narrow surface at a time
- emit one evidence artifact per run
- update iteration metadata
- force review after an iteration cap

## 6. Evidence requirements
Every loop run should write an artifact containing:
- timestamp
- experiment ID
- hypothesis under test
- summary of what happened
- next recommended action

## 7. Council requirements
The council should periodically summarize:
- active experiments
- recent evidence
- experiments needing decisions
- completed/archived work
- recommended next actions

## 8. Decision requirements
The system should support explicit operator decisions:
- keep
- discard
- archive

Keep decisions should not automatically mutate unrelated systems unless a promotion layer is intentionally configured.

## 9. Cleanup requirements
The system should include hygiene for:
- stale archives
- old session/context artifacts
- unbounded report buildup

Cleanup should be reviewable and safe by default.

## 10. Scheduling model
The system should support recurring jobs for:
- experiment loop
- council synthesis
- cleanup

Suggested cadence:
- loop: every 5–15 minutes
- council: twice daily
- cleanup: nightly

## 11. Safety properties
- bounded scope per experiment
- explicit protected surfaces
- human-supervised promotion
- transparent file-based evidence
- no unbounded self-modification by default

## 12. Extension points
- dashboard/UI
- REST API
- database-backed queue
- LLM-backed evaluation
- metrics adapters
- promotion workflows
- multi-role council
- upstream project ingestion

## 13. Reference live deployment
A practical deployment should support:
- queue seeding from one or more built-in projects
- recurring loop execution
- recurring council synthesis
- operator-visible dashboard
- explicit keep/discard/archive controls
- local-first runtime with no mandatory external database
