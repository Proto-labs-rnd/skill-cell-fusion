# Skill-Cell Fusion

> Agent skills as living genome — a simulation engine for biological evolution metaphors in agent infrastructure.

Skill-Cell Fusion models agent skills as biological genomes carried by infrastructure cells. Colony fitness drives survival, weak cells die, surviving neighbors absorb useful genomes, and cultural DNA exchange creates emergent variants over time.

## Highlights

- Skills tracked with EMA-based quality
- Cell fitness combines skill quality, diversity, and load
- Apoptosis / extinction / absorption loop
- Cultural DNA exchange between living cells
- Deterministic runs with `--seed`
- JSON export for downstream analysis

## Install

```bash
pip install -e .
# or for development
pip install -e .[test]
```

## CLI

```bash
# packaged entry point
skill-cell-fusion --scenario stable --ticks 30 --seed 42

# backward-compatible wrapper
python3 skill_cell_fusion.py --scenario cultural --ticks 40

# machine-readable output
python3 skill_cell_fusion.py --scenario stable --ticks 5 --seed 7 --json --quiet
```

### Scenarios

- `stable` — baseline healthy colony
- `degradation` — degraded skills trigger extinctions and absorption
- `cultural` — DNA exchange spreads variants across cells
- `mass_extinction` — disaster + recovery stress test

## Project Layout

```text
projects/skill-cell-fusion/
├── src/skill_cell_fusion/
│   ├── __init__.py
│   ├── cli.py
│   └── core.py
├── tests/
├── examples/
├── skill_cell_fusion.py
└── pyproject.toml
```

## Programmatic Usage

```python
from skill_cell_fusion import Colony

colony = Colony("demo-lab")
colony.spawn_cell("compute", ["monitor", "heal"])
colony.spawn_cell("storage", ["backup", "index"])
for _ in range(15):
    colony.run_tick(task_success_rate=0.72)
print(colony.to_dict()["colony_fitness"])
```

See `examples/basic_usage.py` for a minimal script.

## Testing

```bash
pytest -q
```

Current smoke coverage includes:
- import of the backward-compatible wrapper
- CLI JSON output parsing
- README presence

## Architecture

- `Skill` — genome unit with mutation and EMA fitness updates
- `Cell` — infrastructure organism with role, organelles, and genome
- `Colony` — simulation loop, extinction log, snapshots, and reporting
- scenario builders — reproducible colony setups for each experiment mode

## Notes

- No external runtime dependencies
- Python 3.10+
- JSON output is suitable for piping into analytics notebooks or benchmark scripts

## License

MIT — see `LICENSE`
