# Contributing

Thanks for contributing to The Research Lab.

## Development philosophy
- keep the system lightweight
- prefer clarity over abstraction
- keep scripts standalone when possible
- preserve inspectable state and explicit decisions

## Local setup
```bash
git clone https://github.com/doravidan/the-research-lab.git
cd the-research-lab
cp research-lab/queue.example.json research-lab/queue.json
```

## Suggested test flow
```bash
make add TITLE="Smoke test" SURFACE="test" HYPOTHESIS="The queue can accept a new item" EVAL="The item is written correctly"
make run
make council
make decide ID=exp-001 DECISION=keep NOTE="Smoke test completed"
```

## Good contributions
- documentation improvements
- better error handling
- stronger eval/report formats
- storage adapters
- dashboard/API guides
- integration examples

## Discuss first
- queue schema rewrites
- automatic promotion systems
- database migration changes
- major lifecycle changes

## License
By contributing, you agree that contributions are released under the MIT License.
