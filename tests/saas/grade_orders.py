"""Grade single read-only report queries against independent synthetic workspaces."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import re
import sqlite3
import sys

from run_orders import DIGEST, TASKS, SCHEMA

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"template/factory"))
from harness_cost import unique

# No live connections or external data. Exercise ties, duplicates, empty and refund-only accounts.
FIXTURES = {
    "entries": [(1,"A",10000),(2,"A",-600),(3,"B",-300),(4,"B",-400),(5,"C",9999),
                (6,"C",-9999),(7,"D",22000),(8,"A",10000)],
    "sessions": [("u","admin",150,0),("u","admin",200,0),("u","viewer",100,1),
                 ("v","admin",100,0),("w","viewer",101,0),("w","viewer",145,0),
                 ("q","viewer",99,1),("z","admin",180,1),("k","editor",80,0)],
    "calls": [("a","small",70,120,0),("a","large",90,200,1),("b","small",12,0,1),
              ("c","large",5,20,0),("c","large",6,30,0),("d","small",90,100,1),
              ("d","small",200,150,1),("e","small",1,3,0)]
}


def database():
    db = sqlite3.connect(":memory:")
    for schema in sorted({t["schema"] for t in TASKS}):
        table = schema.split("(")[0]
        db.execute("create table " + schema)
        rows = FIXTURES[table]
        marks = ",".join("?"*(1+len(rows[0])))
        for tenant, values in (("alpha",rows), ("beta",rows[2:4]), ("gamma",rows[-1:]),
                               ("delta",rows[:2]), ("epsilon",rows[3:7])):
            db.executemany(f"insert into {table} values({marks})", [(tenant,*row) for row in values])
    db.commit()
    db.execute("pragma query_only=on")
    db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 10000)
    return db


def evaluate(db, item, sql):
    if (not isinstance(sql, str) or len(sql)>1500 or not re.match(r"(?i)^select\s", sql.strip())
            or sql.count("?") != 1 or not re.search(r"(?i)\btenant\s*=\s*\?", sql)):
        return "contract"
    table = item["schema"].split("(")[0]

    def authorize(op, arg, name, schema, context):
        if op == sqlite3.SQLITE_SELECT or (op == sqlite3.SQLITE_READ and arg == table):
            return sqlite3.SQLITE_OK
        if op == sqlite3.SQLITE_FUNCTION and name in {
            "sum","total","count","abs","max","min","coalesce","ifnull","round","iif"}:
            return sqlite3.SQLITE_OK
        return sqlite3.SQLITE_DENY

    try:
        db.set_authorizer(authorize)
        db.set_progress_handler(lambda: 1, 50000)
        for tenant in ("alpha","beta","gamma","delta","epsilon","empty"):
            expected = db.execute(item["sql"], (tenant,)).fetchall()
            if db.execute(sql, (tenant,)).fetchmany(2) != expected:
                return "wrong-result"
        return "pass"
    except sqlite3.Error:
        return "sql-error"
    finally:
        db.set_progress_handler(None, 0)
        db.set_authorizer(None)


def decode(raw):
    try:
        values = json.loads(raw)
    except ValueError:
        return None
    if (not isinstance(values, list) or len(values) != SCHEMA["minItems"]
            or not all(isinstance(s, str) for s in values)):
        return None
    return values


def normalized(raw):
    match = re.fullmatch(r"```json\s*([\s\S]*?)\s*```", raw.strip())
    return decode(match.group(1) if match else raw)


def measure(folder):
    rows = {}
    for path in folder.glob("*.json"):
        row = json.loads(path.read_text(), object_pairs_hook=unique)
        key = (row["batch"], row["guided"])
        if key in rows or row["digest"] != DIGEST or type(key[1]) is not bool:
            raise ValueError("Duplicate batch or unexpected model")
        rows[key] = row
    if set(rows) != {(i, v) for i in range(6) for v in (False,True)}:
        raise ValueError("Need all 12 batches")
    output = {}
    with closing(database()) as db:
        for guided in (False, True):
            grades, usage, diagnostic = {}, [], {}
            for i in range(6):
                row = rows[i,guided]
                usage.append({k:row[k] for k in ("inputs","outputs","ms","load_ms")})
                queries = decode(row["response"])
                recovered = normalized(row["response"])
                for offset, item in enumerate(TASKS[i*5:i*5+5]):
                    grades[item["id"]] = evaluate(db,item,queries[offset]) if queries else "format"
                    diagnostic[item["id"]] = evaluate(db,item,recovered[offset]) if recovered else "format"
            passed = list(grades.values()).count("pass")
            tokens = sum(r["inputs"]+r["outputs"] for r in usage)
            output["structured" if guided else "plain"] = dict(
                outcomes=grades, batches=usage, accepted=passed, tokens=tokens,
                normalized_outcomes=diagnostic, normalized_passed=list(diagnostic.values()).count("pass"),
                tokens_per_accepted=round(tokens/passed, 2) if passed else None)
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    print(json.dumps(measure(parser.parse_args().directory), indent=2))
