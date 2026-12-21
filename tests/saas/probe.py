"""Replay the app's balance function against Harness2's selected outputs in isolation."""
from pathlib import Path
import inspect
import sys

import ledger

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "template/factory"))
import harness2_runner as runner

if __name__ == "__main__":
    runner.PROBE += "\n" + inspect.getsource(ledger.balance) + """
import csv
from decimal import Decimal
for task in ("ledger-1", "ledger-2"):
    with (root / "sources" / task / "ledger.csv").open() as stream:
        total = balance(int(Decimal(r["amount"])*100) for r in csv.DictReader(stream))
    path = root / "runs" / f"demo-oc-agg{k}" / task / "summary.json"
    selected = json.loads(path.read_text())["selections"]
    for mode in ("agg", "seq"):
        answer = Path(selected[mode]["chosen_run_dir"]) / "answer.txt"
        if answer.read_text().strip() != f"Total: {total / 100:.2f}":
            raise SystemExit("Application balance disagrees with selected harness")
print("Pilot matched all four selected outputs")
"""
    runner.main()
