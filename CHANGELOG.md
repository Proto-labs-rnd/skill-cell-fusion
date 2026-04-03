# Changelog

All notable changes to skill-cell-fusion are documented here.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.0.0/)
Versioning: [Semantic Versioning](https://semver.org/spec/v2.0.0.html)

---

## [0.2.0] — 2026-04-02

### Added
- Proper `src/skill_cell_fusion/` package layout with console entry point `skill-cell-fusion`.
- `examples/basic_usage.py`, `CONTRIBUTING.md`, and `.editorconfig` for cleaner distribution and contributor onboarding.
- Dedicated smoke test covering wrapper import and JSON CLI output.

### Fixed
- Python 3.13 import failure caused by dataclass annotation handling in file-based smoke imports.
- Backward-compatible root `skill_cell_fusion.py` wrapper now re-exports the packaged implementation.

## [0.1.0] — 2026-04-01

### Added
- Initial release: skill-cell genome absorption and cultural DNA exchange simulation.

