# OPERATIONS.md — Skill-Cell Fusion

## Installation

```bash
cd projects/skill-cell-fusion
# No package install required for basic use
python3 skill_cell_fusion.py --help
```

If you want editable install behavior, use the project locally as a script-first tool.

## Configuration

No env vars. Control runs with CLI flags.

| Flag | Default | Description |
|------|---------|-------------|
| `--scenario` | all | `stable`, `degradation`, `cultural`, `mass_extinction` |
| `--ticks` | scenario default | Simulation length |
| `--seed` | random | Reproducibility seed |
| `--json` | off | Machine-readable output |

## Usage

```bash
python3 skill_cell_fusion.py --scenario cultural --seed 42 --ticks 100
python3 skill_cell_fusion.py --json > results.json
python3 test_skill_cell_fusion.py
```

## Health Check

```bash
python3 skill_cell_fusion.py --scenario stable --seed 1
```

Expected result: colony summary prints without traceback; cultural/degradation scenarios should show genome exchange or extinction/absorption behavior.

## Troubleshooting

- **Wrong scenario name**: Use one of `stable`, `degradation`, `cultural`, `mass_extinction`.
- **Need machine-readable output**: Add `--json` and redirect to a file for later analysis.
