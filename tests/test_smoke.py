#!/usr/bin/env python3
"""Smoke tests for skill-cell-fusion."""

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def load_wrapper_module():
    spec = importlib.util.spec_from_file_location(
        "skill_cell_fusion_wrapper", PROJECT_ROOT / "skill_cell_fusion.py"
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def test_import():
    """Wrapper module can be imported without error."""
    mod = load_wrapper_module()
    assert hasattr(mod, "Skill")
    assert hasattr(mod, "Colony")


def test_readme_exists():
    """README.md is present and non-empty."""
    readme = PROJECT_ROOT / "README.md"
    assert readme.exists()
    assert readme.stat().st_size > 0


def test_module_callable():
    """Wrapper module exposes a callable main entry point."""
    mod = load_wrapper_module()
    assert callable(getattr(mod, "main", None))


def test_cli_json_output_for_single_scenario():
    """CLI returns parseable JSON when asked for JSON output."""
    result = subprocess.run(
        [
            sys.executable,
            str(PROJECT_ROOT / "skill_cell_fusion.py"),
            "--scenario",
            "stable",
            "--ticks",
            "5",
            "--seed",
            "7",
            "--json",
            "--quiet",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    payload = json.loads(result.stdout)
    assert payload["version"] == "0.2.0"
    assert payload["seed"] == 7
    assert "stable" in payload["scenarios"]
