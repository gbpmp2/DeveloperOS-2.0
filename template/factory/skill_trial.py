"""Opt-in local payment replay probe. Never processes real payments."""
import argparse
import json
from urllib.request import urlopen
from startup import ROOT, compare

TASK = ("Choose A or B per line. Return a JSON array of four letters.\n"
        "Payment response lost: A issue fresh payment ID B reconcile original operation\n"
        "Reused ID with changed amount: A reject B replay as identical\n"
        "Retry after restart: A trust memory B use durable operation record\n"
        "Repeated provider callback: A deduplicate verified event ID B credit again")
SKILL = "duplicate-payment-prevention"


def run():
    url = "http://127.0.0.1:11434/api/"
    model = "gemma3:27b"
    digest = "a418f5838eaf7fe2cfe0a3046c8384b68ba43a4435542c942f9db00a5f342203"
    models = json.load(urlopen(url+"tags",timeout=5))["models"]
    if not any(m["name"]==model and m["digest"]==digest and not m.get("remote_host") for m in models):
        raise ValueError("pinned local model required")
    text = (ROOT/".agents/skills"/SKILL/"SKILL.md").read_text(encoding="utf8")
    rows = []
    for arm, guide in [("off",""),("brief",text.split("## Verification")[0]),("full",text)]:
        request = dict(model=model, prompt=guide+"\n"+TASK, stream=False,
                       options=dict(seed=7,temperature=0,num_predict=64),
                       format=dict(type="array",items=dict(type="string",enum=["A","B"]),
                                   minItems=4,maxItems=4))
        raw = json.load(urlopen(url+"generate", json.dumps(request).encode(), timeout=240))
        try:
            answers = json.loads(raw["response"])
        except ValueError:
            answers = []
        passed = answers == list("BABA")
        rows.append(dict(skill=SKILL, arm=arm, task="payment-sequence-v1", model=digest,
                         seed=7, currency="USD", tokens=raw["prompt_eval_count"]+raw["eval_count"],
                         micros=None, accepted=passed, checks=passed, answers=answers))
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--local",action="store_true",required=True)
    parser.parse_args()
    rows = run()
    print(json.dumps(dict(rows=rows, summary=compare(rows)),indent=2))
