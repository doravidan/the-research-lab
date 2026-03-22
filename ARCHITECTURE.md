# Architecture

## Architectural style
The Research Lab uses a **file-backed orchestration architecture**.

State is stored in simple files.
Execution is performed by standalone scripts.
Scheduling is externalized to cron/launchd/CI.
The system favors inspectability over hidden automation.

## Core flow

```text
queue -> loop -> evidence -> council -> decision -> cleanup
```

### Queue
A machine-readable queue stores experiment state.

### Loop
A loop runner advances one bounded experiment and writes evidence.

### Evidence
Every iteration leaves an inspectable artifact.

### Council
A synthesis process compresses multiple evidence files into a short report.

### Decision
An operator or policy layer resolves experiments into keep/discard/archive.

### Cleanup
A hygiene layer prevents the lab from accumulating stale context forever.

## Why file-backed?
Advantages:
- easy to inspect
- easy to version-control
- zero infrastructure requirement
- easy to fork and customize

Tradeoffs:
- weak concurrency model
- requires scheduling discipline
- not ideal for multi-writer/high-scale systems

## Extension boundaries
### Safe to extend
- experiment executors
- evaluation logic
- council format
- API/UI layer
- storage backend
- ingestion from upstream project pipelines

### Should remain constrained
- experiment scope
- explicit decisions
- protected surfaces
- promotion rules

## Reference directories
- `research-lab/` -> state/config/templates
- `scripts/` -> automation primitives
- `examples/` -> sample files
- runtime-generated `reports/`, `archive/`, and similar directories as needed
