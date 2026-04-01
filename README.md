# Skill-Cell Fusion

> Agent Skills as Living Genome — A simulation engine for biological evolution metaphors in agent infrastructure.

## What Is This?

Skill-Cell Fusion models agent skills as biological genomes within infrastructure "cells." Each cell carries a genome of skills, colony-level fitness drives survival, and cultural DNA exchange produces emergent evolution patterns.

**Key insight:** Absorbing a dead cell's genome mutates the absorber's role — a compute cell that absorbs a security genome becomes `compute+security`.

## Core Mechanics

| Concept | Mapping |
|---------|---------|
| **Skill = Gene** | Fitness tracked via EMA on success/failure |
| **Cell = Organism** | Genome = skill set, fitness = mean skill fitness + diversity - load |
| **Apoptosis** | Cell fitness < 0.35 → dying, < 0.30 → dead |
| **Absorption** | Healthiest neighbor absorbs best skill variants from dead cells |
| **DNA Exchange** | Living cells swap mutated copies of their best skills |
| **Extinction** | Lost skill variants don't come back — permanent |

## Install & Run

No external dependencies — Python 3.10+ only.

```bash
# Clone
git clone https://github.com/Proto-labs-rnd/skill-cell-fusion.git
cd skill-cell-fusion

# Run all scenarios
python3 skill_cell_fusion.py

# Run specific scenario
python3 skill_cell_fusion.py --scenario cultural

# Reproducible run
python3 skill_cell_fusion.py --seed 42 --ticks 100

# JSON output
python3 skill_cell_fusion.py --json > results.json

# Run tests
python3 test_skill_cell_fusion.py
```

## Scenarios

### 1. Stable Colony (`--scenario stable`)
5 cells, normal conditions. Watch natural skill evolution and DNA exchange. All cells survive.

### 2. Skill Degradation (`--scenario degradation`)
Pre-degraded cells join the colony. Expect extinctions and genome absorption by surviving cells.

### 3. Cultural Evolution (`--scenario cultural`)
3 cells with 2 skills each. DNA exchange spreads skill variants across the colony. Produces the highest colony fitness (0.958 in testing).

### 4. Mass Extinction + Recovery (`--scenario mass_extinction`)
Normal → 90% failure rate → recovery. Tests colony resilience under extreme stress.

## Architecture

```
skill_cell_fusion.py
├── Skill          — Single skill (genome unit), EMA fitness, mutation
├── Organelle      — Physical resource (CPU, memory, network)
├── Cell           — Infrastructure cell with skill genome
├── Colony         — Simulation engine (ticks, exchange, absorption)
└── Scenarios      — 4 pre-built simulation configs
```

## Results (50-60 ticks, seed 42)

| Scenario | Alive | Fitness | Extinctions | Max Gen |
|----------|-------|---------|-------------|---------|
| Stable | 5 | 0.870 | 0 | 2 |
| Degradation | 3 | 0.635 | 2 | 1 |
| Cultural | 3 | 0.958 | 0 | 2 |
| Mass Extinction | 5 | 0.840 | 0 | 1 |

## Research Context

This simulation unifies four concepts not found together elsewhere:

1. **Skills-as-genome** — SKILL.md files treated as DNA
2. **Colony fitness** — group selection for infrastructure
3. **Infrastructure-as-organism** — cells = services, organelles = resources
4. **Skill extinction** — permanent loss of capability variants

**Novelty: 4/5** — EMAS exists (optimization), Colony exists (blockchain), CycleQD evolves skills separately. Nobody unifies all four.

## Extending

```python
from skill_cell_fusion import Colony, SKILL_TEMPLATES

colony = Colony("my-lab")
colony.spawn_cell("worker", ["monitor", "heal"])
colony.spawn_cell("db", ["backup", "index"])

for _ in range(100):
    colony.run_tick(task_success_rate=0.7)

print(f"Fitness: {colony.colony_fitness:.3f}")
print(json.dumps(colony.to_dict(), indent=2))
```

### Custom Skills

Add to `SKILL_TEMPLATES`:

```python
SKILL_TEMPLATES["deploy"] = {
    "actions": ["build_image", "push_registry", "rollout"],
    "domains": ["ci_cd", "containers", "registry"],
}
```

## License

MIT — See [LICENSE](LICENSE)

## Author

[Proto Labs R&D](https://github.com/Proto-labs-rnd)
