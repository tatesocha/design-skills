"""Run repository-native allocation tests through the normal suite."""
from pathlib import Path
import runpy
import unittest

ROOT = Path(__file__).resolve().parents[1]
Structure = runpy.run_path(str(ROOT / "benchmarks/design/test_make_plan.py"))["Structure"]
