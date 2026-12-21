"""Local, zero API spend pilot. No generated code execution or external model route."""
import json
import os
import subprocess
import re
import sqlite3
from contextlib import closing
import time
import urllib.request

MODEL = "gemma3:27b"
HOST = "127.0.0.1:18372"
client = urllib.request.build_opener(urllib.request.ProxyHandler({}))
cases = [
    ("balance", "Choose the invoice balance rule for charges and refunds. A: sum positive amounts. B: sum signed amounts. C: sum absolute amounts.", "A charge of 80 and a refund of 20 leave 60. Check the sign.", "B"),
    ("scope", "Choose how to select an invoice by ID. A: match ID and session workspace. B: match ID alone. C: match ID and the workspace in the body.", "The same user-facing reference can occur in two workspaces. The server owns workspace identity.", "A"),
    ("retry", "Choose what to do on a repeated save of an entry with the same request ID and payload. A: append. B: replace the entire ledger. C: return the prior success without inserting.", "The client lost a response after commit. Reload must show one row.", "C"),
]


def request(path, body=None):
    data = json.dumps(body).encode() if body else None
    with client.open("http://" + HOST + "/api/" + path, data=data, timeout=900) as response:
        return json.load(response)


def grade(sql):
    sql = sql.strip().rstrip(";")
    pattern = r"select\s+((?:coalesce|ifnull)\s*\()?\s*sum\s*\(\s*cents\s*\)\s*(,\s*0\s*\))?\s*from\s+entries\s+where\s+tenant\s*=\s*\?"
    if not re.fullmatch(pattern, sql, re.I | re.ASCII):
        return "outside grammar"
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("create table entries(tenant text,cents integer)")
        db.executemany("insert into entries values(?,?)", [("a",8000), ("a",-2000), ("b",300)])
        try:
            for tenant, expected in [("a",6000),("b",300),("c",0)]:
                if db.execute(sql, (tenant,)).fetchall() != [(expected,)]:
                    return "wrong result"
        except sqlite3.Error:
            return "invalid"
    return "pass"


def main():
    server = subprocess.Popen(["ollama", "serve"], env=dict(os.environ, OLLAMA_HOST=HOST,
                              OLLAMA_NO_CLOUD="1"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(40):
            time.sleep(0.5)
            if server.poll() is not None:
                raise RuntimeError("Isolated server exited")
            try:
                models = request("tags")["models"]
                break
            except OSError:
                continue
        else:
            raise RuntimeError("No local server")
        model = next(m for m in models if m["name"] == MODEL and not m.get("remote_host"))
        print(json.dumps(dict(model=MODEL, digest=model["digest"])), flush=True)
        for i, (task, question, hint, key) in enumerate(cases):
            for guided in ([False, True] if i % 2 == 0 else [True, False]):
                prompt = question + (" " + hint if guided else "") + " Reply with one letter only."
                result = request("generate", dict(model=MODEL, prompt=prompt, stream=False,
                                 keep_alive="2m", options=dict(temperature=0, seed=7,
                                 num_ctx=1024, num_predict=8)))
                print(json.dumps(dict(task=task, guided=guided, correct=result["response"].strip()==key,
                                      inputs=result["prompt_eval_count"], outputs=result["eval_count"],
                                      ms=round(result["total_duration"]/1e6),
                                      load_ms=round(result["load_duration"]/1e6))), flush=True)
        for guided in (True, False):
            prompt = ("SQLite entries(tenant TEXT, cents INTEGER). Write a SELECT computing the signed balance "
                      "for one tenant using one ? parameter. Empty balance is 0. "
                      + ("Test refunds, mixed tenants and no rows. Use COALESCE around SUM. " if guided else "")
                      + "Return SQL only, no markdown, no alias.")
            result = request("generate", dict(model=MODEL, prompt=prompt, stream=False,
                             keep_alive="2m", options=dict(temperature=0, seed=7, num_ctx=1024, num_predict=60)))
            print(json.dumps(dict(task="sql", guided=guided, outcome=grade(result["response"]),
                                  inputs=result["prompt_eval_count"], outputs=result["eval_count"],
                                  ms=round(result["total_duration"]/1e6),
                                  load_ms=round(result["load_duration"]/1e6))), flush=True)
    finally:
        server.terminate()
        server.wait(timeout=15)


if __name__ == "__main__":
    main()
