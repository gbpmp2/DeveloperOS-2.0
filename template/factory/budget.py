"""Shared local SQLite reservation journal. Rates are integer nanos per token."""
from contextlib import closing
from datetime import datetime, timezone
import sqlite3


def units(*values):
    if any(type(n) is not int or not 0 <= n < 2**62 for n in values):
        raise ValueError("Expected bounded integer units")


class Ledger:
    def __init__(self, path, rules):
        self.path, self.rules = path, rules
        with closing(self.connect()) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS usage(
                id TEXT PRIMARY KEY, task TEXT, model TEXT, day TEXT, week TEXT,
                tokens INTEGER, nanos INTEGER, max_input INTEGER, max_output INTEGER,
                input_rate INTEGER, cached_rate INTEGER, output_rate INTEGER,
                state TEXT, uncached INTEGER, cached INTEGER, generated INTEGER)""")

    def connect(self):
        return sqlite3.connect(self.path, timeout=10)

    def reserve(self, task, key, model, inputs, outputs, depth=1):
        rates = self.rules["rates"].get(model)
        if not rates or not all(isinstance(v, str) and v.strip() for v in (task, key, model)):
            raise ValueError("Missing request identity or rate")
        a, b, c = rates
        units(inputs, outputs, a, b, c)
        nanos = max(a, b)*inputs + c*outputs
        units(depth, nanos, inputs+outputs,
              self.rules["attempts"], self.rules["depth"])
        if not outputs or not 1 <= depth <= self.rules["depth"]:
            raise ValueError("Invalid output or recursion budget")
        now = datetime.now(timezone.utc)
        day, week = now.date().isoformat(), now.strftime("%G-W%V")
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT 1 FROM usage WHERE id=? OR state='overrun'", (key,)).fetchone():
                raise ValueError("Duplicate call or unresolved overrun")
            for scope, value in (("task", task), ("day", day), ("week", week)):
                limit, price = self.rules[scope]
                units(limit, price)
                used, paid, count = db.execute(
                    f"SELECT coalesce(sum(tokens),0),coalesce(sum(nanos),0),count(*) FROM usage WHERE {scope}=?",
                    (value,)).fetchone()
                if (used+inputs+outputs > limit or paid+nanos > price or
                        (scope == "task" and count >= self.rules["attempts"])):
                    raise ValueError(f"Hold at {scope} limit")
            db.execute("INSERT INTO usage VALUES(?,?,?,?,?,?,?,?,?,?,?,?,'pending',NULL,NULL,NULL)",
                       (key, task, model, day, week, inputs+outputs, nanos, inputs, outputs, a, b, c))

    def settle(self, key, uncached, cached, output):
        units(uncached, cached, output)
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("""SELECT max_input,max_output,input_rate,cached_rate,output_rate
                                FROM usage WHERE id=? AND state='pending'""", (key,)).fetchone()
            if not row:
                raise ValueError("Unknown or settled call")
            x, y, a, b, c = row
            actual = a*uncached + b*cached + c*output
            units(actual, uncached+cached+output)
            over = uncached+cached > x or output > y
            db.execute("UPDATE usage SET tokens=?,nanos=?,state=?,uncached=?,cached=?,generated=? WHERE id=?",
                       (uncached+cached+output, actual, "overrun" if over else "done",
                        uncached, cached, output, key))
        if over:
            raise ValueError("Usage exceeded reservation. Stop and reconcile.")

    def pending(self):
        with closing(self.connect()) as db:
            return [r[0] for r in db.execute("SELECT id FROM usage WHERE state='pending' ORDER BY id")]

    def summary(self):
        with closing(self.connect()) as db:
            return dict(zip(("tokens","nanos","calls"), db.execute(
                "SELECT coalesce(sum(tokens),0),coalesce(sum(nanos),0),count(*) FROM usage").fetchone()))

if __name__ == "__main__":
    import argparse
    import json
    from pathlib import Path
    from harness_cost import unique

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("journal", type=Path)
    cli.add_argument("rules", type=Path)
    commands = cli.add_subparsers(dest="command", required=True)
    pre = commands.add_parser("reserve")
    for field in ("task", "key", "model"):
        pre.add_argument(field)
    for field in ("inputs", "outputs", "depth"):
        pre.add_argument(field, type=int)
    post = commands.add_parser("settle")
    post.add_argument("key")
    for field in ("uncached", "cached", "output"):
        post.add_argument(field, type=int)
    commands.add_parser("status")
    args = cli.parse_args()
    try:
        ledger = Ledger(args.journal, json.loads(args.rules.read_text(), object_pairs_hook=unique))
        if args.command == "reserve":
            ledger.reserve(args.task, args.key, args.model, args.inputs, args.outputs, args.depth)
        if args.command == "settle":
            ledger.settle(args.key, args.uncached, args.cached, args.output)
        print(json.dumps(dict(ledger.summary(), pending=ledger.pending())))
    except (ValueError, KeyError, TypeError, sqlite3.Error, OSError) as error:
        cli.error(f"HOLD: {error}")
