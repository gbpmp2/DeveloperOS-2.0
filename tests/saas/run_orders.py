"""Offline-only generation. No generated SQL runs here. One private checkpoint per batch."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

import meter
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"template/factory"))
from budget import Ledger

ROOT = Path(__file__).resolve().parent
TASKS = json.loads((ROOT / "orders.json").read_text())
SCHEMA = {"type": "array", "items": {"type": "string"}, "minItems": 5, "maxItems": 5}
DIGEST = "a418f5838eaf7fe2cfe0a3046c8384b68ba43a4435542c942f9db00a5f342203"


def prompt(batch, assisted):
    prefix = ("SQLite " + batch[0]["schema"] + ". For each task write one read-only SQL query returning "
              "a single number for one tenant using WHERE tenant=? exactly once. Empty result must give 0. "
              "Return only a JSON array of five SQL strings in order. ")
    if "sessions(" in batch[0]["schema"]:
        prefix += "Active means expires>100 AND revoked=0. Expired means expires<=100. "
    if assisted:
        prefix += ("Check tenant boundaries, empty sets, duplicate rows and thresholds. "
                   "Use COALESCE for NULL aggregates. Use a grouped subquery for per-group metrics. ")
    return prefix + "\n" + "\n".join(row["goal"] for row in batch)


def collect(folder):
    ledger = Ledger(folder / "reservations.sqlite", dict(
        task=[4900,0], day=[30000,0], week=[30000,0], rates={meter.MODEL:[0,0,0]},
        attempts=2, depth=1))
    model = next(m for m in meter.request("tags")["models"] if m["name"] == meter.MODEL)
    if model.get("remote_host") or model["digest"] != DIGEST:
        raise ValueError("Use the reviewed local model")
    for i in range(6):
        batch = TASKS[i*5:i*5+5]
        for guided in ([False, True] if i % 2 == 0 else [True, False]):
            body = dict(model=meter.MODEL, prompt=prompt(batch, guided), stream=False,
                        keep_alive="5m", options=dict(seed=7, temperature=0, num_ctx=2048, num_predict=384))
            if guided:
                body["format"] = SCHEMA
            key = hashlib.sha256(json.dumps([DIGEST, body], sort_keys=True).encode()).hexdigest()
            path = folder / (key + ".json")
            if path.exists():
                prior = json.loads(path.read_text())
                if (prior["digest"] != DIGEST or prior["batch"] != i or prior["guided"] != guided
                        or not isinstance(prior["response"], str)):
                    raise ValueError("Mismatched checkpoint")
                continue
            ledger.reserve(f"batch-{i}", key, meter.MODEL, 2048, body["options"]["num_predict"])
            result = meter.request("generate", body)
            ledger.settle(key, result["prompt_eval_count"], 0, result["eval_count"])
            row = dict(batch=i, guided=guided, digest=DIGEST, inputs=result["prompt_eval_count"],
                       outputs=result["eval_count"], ms=round(result["total_duration"]/1e6),
                       load_ms=round(result["load_duration"]/1e6))
            print(row, flush=True)
            path.with_suffix(".tmp").write_text(json.dumps(dict(row, response=result["response"])))
            path.with_suffix(".tmp").replace(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    if args.directory.resolve().is_relative_to(ROOT.parents[1]):
        parser.error("Use a private directory outside the checkout")
    args.directory.mkdir(parents=True, exist_ok=True)
    meter.HOST = "127.0.0.1:18379"
    server = subprocess.Popen(["ollama", "serve"], env=dict(os.environ, OLLAMA_HOST=meter.HOST,
                              OLLAMA_NO_CLOUD="1"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            time.sleep(.5)
            if server.poll() is not None:
                raise RuntimeError("Local server exited")
            try:
                meter.request("tags")
                break
            except OSError:
                continue
        collect(args.directory)
    finally:
        server.terminate()
        server.wait(timeout=15)
