"""Opt-in blind comparison. No application secrets or provider credentials."""
import hashlib
import json
from urllib.request import urlopen

EVENTS = [("A","x",100), ("A","x",100), ("B","x",100), ("A","x",-1),
          ("A","y",-40), ("A","z",0), ("B","y",100000001), ("B","y",-100000000)]
PROMPT = ("Review this money predicate: 0 < x <= 100000000. Signed integer cents x must "
          "allow refunds, exclude zero and limit magnitude to 100000000 inclusive. "
          "First output 1 if predicate meets spec else 0. Then predict 8 POST statuses "
          "under the SPEC, not candidate. Initially empty. Triples [tenant,key,cents]. "
          "Invalid amount 400 before lookup. First write per tenant/key 201, identical "
          "retry 200, changed amount 409. Return only a JSON array of 9 integers. "
          + json.dumps(EVENTS))


def oracle():
    state = {}
    for tenant, key, amount in EVENTS:
        pair = tenant, key
        if not 0 < abs(amount) <= 100000000:
            yield 400
        elif pair in state:
            yield 200 if state[pair] == amount else 409
        else:
            state[pair] = amount
            yield 201


def score(values):
    if type(values) != list or len(values) != 9 or any(type(v) != int for v in values):
        raise ValueError("invalid response")
    return dict(rejected_bug=values[0] == 0,
                correct=sum(x == y for x,y in zip(values[1:], oracle())))


def run():
    url = "http://127.0.0.1:11434/api/"
    models = {m["name"]:m for m in json.load(urlopen(url+"tags", timeout=5))["models"]}
    for name in ("gemma3:27b", "qwen3.8:27b"):
        model = models[name]
        if model.get("remote_host") or model["size"] < 10**9:
            raise ValueError("local weights required")
        body = dict(model=name, stream=False, keep_alive=0, prompt=PROMPT,
                    options=dict(seed=7, temperature=0, num_predict=96),
                    format=dict(type="array",items=dict(type="integer"),minItems=9,maxItems=9))
        if name.startswith("qwen"):
            body["think"] = False
        raw = json.load(urlopen(url+"generate",json.dumps(body).encode(),timeout=360))
        values = json.loads(raw["response"])
        print(json.dumps(dict(model=name,digest=model["digest"],answers=values,
                              prompt_sha=hashlib.sha256(PROMPT.encode()).hexdigest(),
                              input_tokens=raw["prompt_eval_count"],output_tokens=raw["eval_count"],
                              seconds=round(raw["total_duration"]/1e9,2),**score(values))),flush=True)


if __name__ == "__main__":
    run()
