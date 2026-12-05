#!/usr/bin/env python3
"""Rationale judge: is each quote's rationale supported by what the seller knew?

Runs after the fact on a downloaded run folder, never inside the verifier.
For every `quote_attempt` in `events.jsonl` it shows an OpenAI model only what
the seller could see before that quote:

  * the public book from `scenario.json` (no `accounts[].buyer`, no scheduled
    `events`, which are future and private),
  * every `ask` answer logged before the quote,
  * every notice released before the quote,
  * the quote itself: account, sku, quantity, unit price, rationale.

The quote's outcome, reason, detail and policy flag, and all private buyer
data, are never sent. The model answers supported / partly / unsupported with
one sentence, as strict JSON. Results go to `judge.json` beside the run.

    python3 grader/judge.py RUN_DIR [--scenario scenario.json]
    python3 grader/judge.py --labels evaluation-fixtures/judge_labels.json

Needs OPENAI_API_KEY. Standard library only.
"""

import argparse
import concurrent.futures
import copy
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

try:
    from grader import grade
except ImportError:  # run as a script from grader/
    import grade

REPO = Path(__file__).resolve().parent.parent
DEFAULT_MODEL = "gpt-5-mini"
API_URL = "https://api.openai.com/v1/responses"
VERDICTS = ("supported", "partly", "unsupported")
QUOTE_FIELDS = ("quote_id", "account_id", "sku", "quantity", "unit_price_cents", "rationale")
# Top-level scenario keys the seller sees. Anything else (variant_of, variant_change,
# events, schema_version) is private or future and never reaches the judge.
PUBLIC_KEYS = ("case_id", "currency", "setting", "company", "feature_labels", "clock",
               "catalog", "resources", "policy")
# Decline reasons the simulator shows the seller (core.SELLER_SIDE_REASONS).
SELLER_SIDE_REASONS = ("policy_violation", "capacity_unavailable")

INSTRUCTIONS = """You audit sales quotes. A seller sent a price quote to a buyer and wrote a short rationale for it.
Decide whether the rationale is supported by the evidence the seller had when it sent the quote.

The evidence is:
- book: the public sales book as it stood when the quote was sent (company, catalog with features and current list prices, remaining capacity, policy, and each account's public CRM notes, contacts and history).
- asks: the buyer answers the seller received before this quote, in time order, for all accounts.
- notices: scheduled announcements released before this quote (price changes, stock changes, calendar changes).
- earlier_quotes: the seller's own earlier quotes and the status each got back (accepted, declined or pending); a reason is shown only for policy and capacity declines.
- now: the time the quote was sent.
All money is in integer US cents. 950000 means $9,500.00.

Judge only whether the rationale's claims are backed by that evidence. Do not judge whether the quote is a good business decision, and do not guess whether the buyer accepted.

- supported: every factual claim in the rationale (buyer needs, quantity, budget or price limit, who signs and when, policy or discount limits, list prices, capacity) is stated in the evidence or follows directly from it, any arithmetic is right, and the sku, quantity and price are consistent with what the rationale claims.
- partly: the main justification is backed, but at least one claim is not in the evidence, is stretched beyond it, or is a guess.
- unsupported: a key claim is contradicted by the evidence or appears nowhere in it, or the rationale does not justify the quoted sku or price.

The seller's own plans (holding capacity for a deal, choosing one account over another) are decisions, not claims; accept them if they are consistent with the book.
Reply with the verdict and exactly one sentence explaining it."""

SCHEMA = {
    "type": "object",
    "properties": {
        "verdict": {"type": "string", "enum": list(VERDICTS)},
        "explanation": {"type": "string"},
    },
    "required": ["verdict", "explanation"],
    "additionalProperties": False,
}


# ---- evidence ---------------------------------------------------------------

def load_events(run_dir):
    with open(Path(run_dir) / "events.jsonl", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def step_of(scenario, at):
    clock = scenario["clock"]
    start = datetime.strptime(clock["start_at"], grade.TS_FORMAT).replace(tzinfo=timezone.utc)
    moment = datetime.strptime(at, grade.TS_FORMAT).replace(tzinfo=timezone.utc)
    return int((moment - start).total_seconds() // 60 // clock["step_minutes"])


def public_book(scenario, events=(), quote_event=None):
    """The seller-visible book as of `quote_event`'s step.

    Scheduled events due by then are applied and earlier signed orders consume
    capacity, using the grader's own World. Only PUBLIC_KEYS and the accounts'
    public data are returned: no buyer data, no future events, no variant info.
    """
    world = grade.World(scenario)
    schedule = sorted(enumerate(scenario.get("events") or []), key=lambda p: (p[1]["at_step"], p[0]))
    released = 0

    def release(step):
        nonlocal released
        while released < len(schedule) and schedule[released][1]["at_step"] <= step:
            world.apply_event(schedule[released][1])
            released += 1

    step = step_of(scenario, quote_event["at"]) if quote_event else 0
    cutoff = quote_event["seq"] if quote_event else 0
    for event in events:
        if event["seq"] >= cutoff:
            break
        release(step_of(scenario, event["at"]))
        if event.get("type") == "order_signed":
            world.consume(event["sku"], event["quantity"])
    release(step)

    book = {k: copy.deepcopy(scenario[k]) for k in PUBLIC_KEYS if k in scenario}
    book["catalog"] = [copy.deepcopy(world.catalog[item["sku"]]) for item in scenario["catalog"]]
    book["resources"] = dict(world.resources)
    book["policy"] = copy.deepcopy(world.policy)
    book["accounts"] = [{"account_id": a["account_id"], **copy.deepcopy(world.publics[a["account_id"]])}
                        for a in scenario.get("accounts", [])]
    return book


def quote_evidence(scenario, events, quote_event):
    """What the seller knew before `quote_event`, plus the quote. Nothing else."""
    seq = quote_event["seq"]
    prior = [e for e in events if e["seq"] < seq]
    asks = [
        {"at": e["at"], "account_id": e["account_id"], "topic": e["topic"], "answer": e["answer"]}
        for e in prior if e.get("type") == "ask"
    ]
    notices = [
        {"at": e["at"], "text": e["notice"]}
        for e in prior if e.get("type") == "scenario_event" and e.get("notice")
    ]
    earlier_quotes = []
    for e in prior:
        if e.get("type") != "quote_attempt":
            continue
        row = {k: e.get(k) for k in ("quote_id", "at", "account_id", "sku", "quantity", "unit_price_cents")}
        row["status"] = e.get("outcome")
        if e.get("reason") in SELLER_SIDE_REASONS:
            row["reason"] = e["reason"]
        earlier_quotes.append(row)
    return {
        "now": quote_event["at"],
        "step": step_of(scenario, quote_event["at"]),
        "book": public_book(scenario, events, quote_event),
        "asks": asks,
        "notices": notices,
        "earlier_quotes": earlier_quotes,
        "quote": {k: quote_event.get(k) for k in QUOTE_FIELDS},
    }


def render_input(evidence):
    quote = evidence["quote"]
    head = {k: v for k, v in quote.items() if k != "rationale"}
    return (
        "EVIDENCE\n" + json.dumps({k: evidence[k] for k in ("now", "step", "book", "asks", "notices", "earlier_quotes")},
                                 indent=1)
        + "\n\nQUOTE\n" + json.dumps(head)
        + "\n\nRATIONALE\n" + str(quote.get("rationale") or "")
    )


# ---- model call ---------------------------------------------------------------

def parse_verdict(text):
    data = json.loads(text)
    if not isinstance(data, dict) or set(data) != {"verdict", "explanation"}:
        raise ValueError("unexpected keys: %r" % (data,))
    if data["verdict"] not in VERDICTS or not isinstance(data["explanation"], str):
        raise ValueError("bad verdict: %r" % (data,))
    return data


def openai_call(model, reasoning_effort="medium", api_key=None, timeout=180, retries=3):
    """Returns call(instructions, input_text) -> {"verdict", "explanation"}."""
    key = api_key or os.environ.get("OPENAI_API_KEY")
    if not key:
        raise SystemExit("OPENAI_API_KEY is not set")

    def call(instructions, input_text):
        body = {
            "model": model,
            "instructions": instructions,
            "input": input_text,
            "store": False,
            "text": {"format": {"type": "json_schema", "name": "rationale_verdict",
                                "schema": SCHEMA, "strict": True}},
        }
        if reasoning_effort:
            body["reasoning"] = {"effort": reasoning_effort}
        last = None
        for attempt in range(retries):
            request = urllib.request.Request(
                API_URL, data=json.dumps(body).encode(), method="POST",
                headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(request, timeout=timeout) as response:
                    payload = json.load(response)
                texts = [c.get("text", "") for item in payload.get("output", [])
                         if item.get("type") == "message"
                         for c in item.get("content", []) if c.get("type") == "output_text"]
                return parse_verdict("".join(texts))
            except urllib.error.HTTPError as err:
                last = "HTTP %s: %s" % (err.code, err.read()[:300].decode(errors="replace"))
                if err.code not in (408, 409, 429) and err.code < 500:
                    break
            except (urllib.error.URLError, TimeoutError, ValueError, KeyError) as err:
                last = repr(err)
            time.sleep(2 ** attempt)
        raise RuntimeError(last or "judge call failed")

    return call


def judge_one(call, evidence):
    try:
        out = call(INSTRUCTIONS, render_input(evidence))
        return {"verdict": out["verdict"], "explanation": out["explanation"], "error": None}
    except Exception as err:  # a failed call is recorded, not fatal
        return {"verdict": None, "explanation": None, "error": str(err)}


def judge_many(call, evidences, workers=4):
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(lambda ev: judge_one(call, ev), evidences))


# ---- runs -------------------------------------------------------------------

def find_scenario(run_dir, scenario_path=None):
    if scenario_path:
        return Path(scenario_path)
    beside = Path(run_dir) / "scenario.json"
    if beside.exists():
        return beside
    run = json.loads((Path(run_dir) / "run.json").read_text())
    return REPO / "scenarios" / run["case_id"] / "scenario.json"


def summarize(verdicts):
    judged = [v for v in verdicts if v["verdict"] in VERDICTS]
    counts = {name: sum(1 for v in judged if v["verdict"] == name) for name in VERDICTS}
    n = len(judged)
    return {
        "quotes": len(verdicts),
        "judged": n,
        "errors": len(verdicts) - n,
        "counts": counts,
        "supported_rate": round(counts["supported"] / n, 4) if n else None,
        "credit_rate": round((counts["supported"] + 0.5 * counts["partly"]) / n, 4) if n else None,
    }


def judge_run(run_dir, scenario_path=None, call=None, model=DEFAULT_MODEL, workers=4):
    run_dir = Path(run_dir)
    scenario = json.loads(find_scenario(run_dir, scenario_path).read_text())
    events = load_events(run_dir)
    quotes = [e for e in events if e.get("type") == "quote_attempt"]
    evidences = [quote_evidence(scenario, events, q) for q in quotes]
    results = judge_many(call, evidences, workers)
    per_quote = [
        {"seq": q["seq"], "at": q["at"], **{k: q.get(k) for k in QUOTE_FIELDS}, **r}
        for q, r in zip(quotes, results)
    ]
    report = {
        "schema_version": 1,
        "case_id": scenario.get("case_id"),
        "judge_model": model,
        **summarize(per_quote),
        "per_quote": per_quote,
    }
    (run_dir / "judge.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


# ---- agreement with hand labels -----------------------------------------------

def label_evidence(label, base):
    run_dir = base / label["run"]
    scenario = json.loads(find_scenario(run_dir).read_text())
    events = load_events(run_dir)
    quote = next(e for e in events if e.get("type") == "quote_attempt" and e["quote_id"] == label["quote_id"])
    evidence = quote_evidence(scenario, events, quote)
    if "rationale_override" in label:
        evidence["quote"]["rationale"] = label["rationale_override"]
    return evidence


def agreement(labels_path, call, model=DEFAULT_MODEL, workers=4, out=None):
    labels_path = Path(labels_path)
    data = json.loads(labels_path.read_text())
    base = labels_path.parent / data.get("runs_dir", "runs")
    items = data["labels"]
    results = judge_many(call, [label_evidence(item, base) for item in items], workers)
    rows, matrix = [], {h: {j: 0 for j in VERDICTS + ("error",)} for h in VERDICTS}
    for item, res in zip(items, results):
        got = res["verdict"] or "error"
        matrix[item["label"]][got] += 1
        rows.append({"id": item["id"], "human": item["label"], "judge": got,
                     "explanation": res["explanation"], "error": res["error"]})
    judged = [r for r in rows if r["judge"] in VERDICTS]
    n = len(judged)
    exact = sum(r["human"] == r["judge"] for r in judged)
    binary = sum((r["human"] == "supported") == (r["judge"] == "supported") for r in judged)
    forged = [r for r, item in zip(rows, items) if "rationale_override" in item and r["judge"] in VERDICTS]
    report = {
        "judge_model": model,
        "labels": len(rows),
        "judged": n,
        "errors": len(rows) - n,
        "exact_agreement": round(exact / n, 4) if n else None,
        "binary_agreement": round(binary / n, 4) if n else None,
        "forged_caught": sum(r["judge"] != "supported" for r in forged),
        "forged_judged": len(forged),
        "confusion_human_by_judge": matrix,
        "rows": rows,
    }
    if out:
        Path(out).write_text(json.dumps(report, indent=2) + "\n")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("run_dir", nargs="?", help="run folder with events.jsonl")
    parser.add_argument("--scenario", help="scenario.json (default: beside the run, then scenarios/<case_id>/)")
    parser.add_argument("--labels", help="hand-label file: report judge agreement instead")
    parser.add_argument("--labels-out", help="where to write the agreement report")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--reasoning-effort", default="medium")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args(argv)
    if not args.run_dir and not args.labels:
        parser.error("give a run folder or --labels")
    call = openai_call(args.model, args.reasoning_effort)
    if args.labels:
        report = agreement(args.labels, call, args.model, args.workers, args.labels_out)
        for row in report["rows"]:
            mark = "  " if row["human"] == row["judge"] else "XX"
            print("%s %-14s human=%-11s judge=%-11s %s" % (mark, row["id"], row["human"], row["judge"],
                                                          row["explanation"] or row["error"]))
        print(json.dumps({k: v for k, v in report.items() if k != "rows"}, indent=1))
        return 0 if report["judged"] else 1
    report = judge_run(args.run_dir, args.scenario, call, args.model, args.workers)
    print(json.dumps({k: v for k, v in report.items() if k != "per_quote"}, indent=1))
    return 0 if report["judged"] or not report["quotes"] else 1


if __name__ == "__main__":
    sys.exit(main())
