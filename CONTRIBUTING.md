# Contributing

## Dev setup
```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -e .[test]
```

## Run checks
```bash
pytest -q
python3 skill_cell_fusion.py --scenario stable --ticks 10 --quiet
```

## Guidelines
- Keep scenarios deterministic when a seed is provided.
- Add tests for new mutation or absorption behavior.
- Update README and CHANGELOG for user-visible changes.
