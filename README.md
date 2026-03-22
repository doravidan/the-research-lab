# The Research Lab

The Research Lab is an open-source operating system for **bounded research experiments**.

It helps teams turn messy idea flow into a repeatable loop:
- queue hypotheses
- run small experiments
- record evidence
- synthesize results
- make explicit keep/discard decisions
- prevent research entropy

It is intentionally simple:
- file-backed state
- standalone scripts
- scheduler-friendly jobs
- human-supervised decisions

## Core model

The lab runs as a recurring cycle:

1. **Queue** — store active hypotheses in a machine-readable queue.
2. **Loop** — advance one bounded experiment at a time.
3. **Evidence** — emit a report for every loop iteration.
4. **Council** — periodically summarize active work and decision pressure.
5. **Decision** — keep, discard, or archive experiments.
6. **Cleanup** — reduce context/session bloat over time.

## Quick start

```bash
git clone https://github.com/doravidan/the-research-lab.git
cd the-research-lab
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp research-lab/queue.example.json research-lab/queue.json
make seed
make serve
```

Then open:

```text
http://127.0.0.1:8000
```

The local dashboard lets you:
- inspect the queue
- run the loop
- run the council
- add hypotheses
- keep / discard / archive experiments

### CLI flow

```bash
# Add a hypothesis
python3 scripts/research_lab_add.py \
  --title "Test a smaller retrieval context" \
  --surface "retrieval" \
  --hypothesis "A smaller context window improves synthesis quality by reducing distraction." \
  --eval "Human review should prefer the smaller-context output in 3/5 samples."

# Run one loop iteration
python3 scripts/research_lab_loop.py

# Synthesize current state
python3 scripts/research_lab_council.py

# Resolve an experiment
python3 scripts/research_lab_decide.py --id exp-001 --decision keep --note "Promote the smaller retrieval context as the new default."
```

## Project structure

```text
the-research-lab/
├── README.md
├── SPEC.md
├── ARCHITECTURE.md
├── CONTRIBUTING.md
├── LICENSE
├── Makefile
├── research-lab/
│   ├── README.md
│   ├── lab-config.json
│   ├── queue.example.json
│   └── templates/
│       ├── hypothesis.md
│       └── council-report.md
├── scripts/
│   ├── research_lab_add.py
│   ├── research_lab_loop.py
│   ├── research_lab_council.py
│   ├── research_lab_decide.py
│   └── research_lab_cleanup.sh
└── examples/
    ├── example-queue.json
    └── example-report.md
```

## Design principles

### 1. Bounded experiments
Every experiment should touch one narrow surface at a time.

### 2. Evidence before promotion
No experiment should be promoted without leaving inspectable evidence.

### 3. Keep/discard discipline
Research systems rot when they accumulate unresolved work forever.

### 4. File-first transparency
State should be easy to inspect, diff, and version-control.

### 5. Scheduler-friendly automation
Every step should run cleanly from cron, launchd, CI, or other job runners.

## Typical use cases

- prompt or policy refinement
- memory improvement loops
- skill improvement loops
- routing/scoring heuristics
- literature review workflows
- evaluation pipelines
- repo / artifact research systems
- reporting and synthesis loops

## Built-in auto-research project

The repo ships with a seedable `autoresearch` project in:
- `research-lab/projects/autoresearch.json`

It includes starter hypotheses for:
- ranking improvements
- prompt iteration discipline
- memory usefulness over memory size

Seed it with:

```bash
make seed
```

## What this is not

- a fully autonomous general agent
- a database-heavy experiment platform
- a replacement for product architecture review
- an unbounded self-modifying system

## Common commands

```bash
make add TITLE="Tighten ranking heuristic" SURFACE="ranking" HYPOTHESIS="Cross-query breadth improves selection quality" EVAL="Manual review rejects fewer outputs"
make run
make council
make decide ID=exp-001 DECISION=keep NOTE="Promote heuristic into default ranking path"
make clean
```

## Next extensions

You can extend the lab with:
- dashboard/UI
- API layer
- LLM-backed council roles
- alternative storage backends
- promotion workflows
- metrics/benchmark integrations

See `SPEC.md` and `ARCHITECTURE.md` for the fuller model.

## License

MIT
