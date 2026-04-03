#!/usr/bin/env python3
"""Backward-compatible single-file entrypoint for the packaged project."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

_SRC_CORE = Path(__file__).resolve().parent / "src" / "skill_cell_fusion" / "core.py"
_SPEC = importlib.util.spec_from_file_location("skill_cell_fusion_core", _SRC_CORE)
if _SPEC is None or _SPEC.loader is None:
    raise RuntimeError(f"Unable to load core module from {_SRC_CORE}")
_MODULE = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = _MODULE
_SPEC.loader.exec_module(_MODULE)

for _name in [name for name in dir(_MODULE) if not name.startswith("__")]:
    globals()[_name] = getattr(_MODULE, _name)

main = _MODULE.main

if __name__ == "__main__":
    main()
