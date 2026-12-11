"""Reproduce the full pipeline: panel -> tables -> figures.

    python run_all.py            # uses the raw extract shipped in data/raw
    python run_all.py --fetch    # re-downloads the raw data from UN Comtrade first
"""
import os
import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent / "src"
steps = ["build_panel.py", "analysis.py", "make_figures.py"]
if "--fetch" in sys.argv:
    steps.insert(0, "fetch_comtrade.py")

env = {**os.environ, "PYTHONPATH": str(SRC)}
for s in steps:
    print(f"\n=== {s} ===")
    subprocess.run([sys.executable, str(SRC / s)], check=True, cwd=SRC, env=env)
