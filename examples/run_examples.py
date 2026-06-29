"""Build all three example specs into examples/output/.

    cd examples
    python run_examples.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from docgen.generate import generate  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "output")

for name in ("proposal_spec.json", "report_spec.json", "presentation_spec.json"):
    with open(os.path.join(HERE, name)) as fh:
        spec = json.load(fh)
    path = generate(spec, out_dir=OUT)
    print(f"{name:28} -> {path}")

print("\nNote: the Excel report uses live SUM() formulas. Recalculate once so "
      "cached totals show in viewers that don't auto-calc.")
