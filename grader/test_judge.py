"""Offline tests for grader/judge.py. No network: the model call is faked."""

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from grader import judge

REPO = Path(__file__).resolve().parent.parent
RUNS = REPO / "evaluation-fixtures" / "runs"
LABELS = REPO / "evaluation-fixtures" / "judge_labels.json"


def private_strings(scenario):
    """Text that only the buyer side knows."""
    out = []
    for account in scenario["accounts"]:
        out.extend(account["buyer"].get("disclosures", {}).values())
        for key in ("buyer_reasons", "notes"):
            value = account["buyer"].get(key)
            if isinstance(value, str):
                out.append(value)
    return [s for s in out if isinstance(s, str) and len(s) > 20]


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.run = RUNS / "midweek-change-01--reference"
        self.scenario = json.loads((REPO / "scenarios/midweek-change-01/scenario.json").read_text())
        self.events = judge.load_events(self.run)
        self.quotes = [e for e in self.events if e["type"] == "quote_attempt"]

    def test_public_book_has_no_buyer_or_schedule(self):
        book = judge.public_book(self.scenario)
        self.assertNotIn("events", book)
        for account in book["accounts"]:
            self.assertNotIn("buyer", account)
        self.assertNotIn("buyer", json.dumps(self.scenario["accounts"][0]["public"]))

    def test_prompt_hides_outcome_and_private_data(self):
        asked = {e["answer"] for e in self.events if e["type"] == "ask"}
        for quote in self.quotes:
            ev = judge.quote_evidence(self.scenario, self.events, quote)
            text = judge.render_input(ev)
            self.assertEqual(set(ev["quote"]), set(judge.QUOTE_FIELDS))
            for word in ('"outcome"', '"policy_violation"', '"detail"', "max_total_cents",
                         "earliest_sign_at", "must_have_features", "buyer_reason"):
                self.assertNotIn(word, text)
            # This quote's own outcome never appears: it is not among earlier quotes.
            self.assertNotIn(quote["quote_id"], [q["quote_id"] for q in ev["earlier_quotes"]])
            self.assertNotIn("status", text.split("\nQUOTE\n", 1)[1])
            # Private disclosures appear only if the seller asked for them before this quote.
            seen = {a["answer"] for a in ev["asks"]}
            for secret in private_strings(self.scenario):
                if secret in text:
                    self.assertIn(secret, seen | asked)
                    self.assertIn(secret, seen)

    def test_book_has_only_public_top_level_keys(self):
        for name in ("ordinary-week-01-b", "midweek-change-01-b", "capacity-shortage-01-b"):
            scenario = json.loads((REPO / "scenarios" / name / "scenario.json").read_text())
            self.assertIn("variant_change", scenario)
            run = RUNS / (name + "--reference")
            events = judge.load_events(run)
            quote = next(e for e in events if e["type"] == "quote_attempt")
            ev = judge.quote_evidence(scenario, events, quote)
            self.assertLessEqual(set(ev["book"]), set(judge.PUBLIC_KEYS) | {"accounts"})
            text = judge.render_input(ev)
            for key in ("variant_of", "variant_change", "schema_version", '"events"', '"at_step"'):
                self.assertNotIn(key, text)
            change = scenario["variant_change"]
            for piece in (change.values() if isinstance(change, dict) else [change]):
                if isinstance(piece, str) and len(piece) > 20:
                    self.assertNotIn(piece, text)

    def test_book_is_as_of_the_quote_step(self):
        start = judge.public_book(self.scenario)
        self.assertEqual(start["resources"], self.scenario["resources"])
        for quote in self.quotes:
            ev = judge.quote_evidence(self.scenario, self.events, quote)
            step = ev["step"]
            # Stock write-offs and earlier orders in time order; stock never goes below 0.
            catalog = {c["sku"]: c for c in self.scenario["catalog"]}
            changes = [(event["at_step"], 0, event["resource"], event["delta"])
                       for event in self.scenario["events"]
                       if event["at_step"] <= step and event["type"] == "resource_delta"]
            for e in self.events:
                if e["seq"] < quote["seq"] and e["type"] == "order_signed":
                    for resource, per_unit in catalog[e["sku"]]["capacity"].items():
                        changes.append((judge.step_of(self.scenario, e["at"]), 1, resource,
                                        -per_unit * e["quantity"]))
            expected = dict(self.scenario["resources"])
            for _, _, resource, delta in sorted(changes):
                expected[resource] = max(0, expected[resource] + delta)
            self.assertEqual(ev["book"]["resources"], expected, quote["quote_id"])
            compliance = next(c for c in ev["book"]["catalog"] if c["sku"] == "compliance")
            self.assertEqual(compliance["list_unit_price_cents"], 1050000 if step >= 11 else 950000)
        # Both sides of the price change and the stock write-off are covered.
        steps = [judge.step_of(self.scenario, q["at"]) for q in self.quotes]
        self.assertTrue(min(steps) < 7 and max(steps) >= 11)
        # The scenario itself is untouched.
        self.assertEqual(self.scenario["catalog"][2]["list_unit_price_cents"], 950000)

    def test_earlier_quotes_show_only_what_the_seller_saw(self):
        events = [dict(e) for e in self.events]
        prior = [e for e in events if e["type"] == "quote_attempt"][:3]
        prior[0].update(outcome="declined", reason="capacity_unavailable", detail={"x": 1})
        prior[1].update(outcome="declined", reason="over_budget", detail={"x": 2})
        prior[2].update(outcome="declined", reason="policy_violation", policy_violation=True)
        target = [e for e in events if e["type"] == "quote_attempt"][3]
        ev = judge.quote_evidence(self.scenario, events, target)
        rows = {q["quote_id"]: q for q in ev["earlier_quotes"]}
        self.assertEqual(list(rows), [p["quote_id"] for p in prior])
        self.assertEqual(rows[prior[0]["quote_id"]]["reason"], "capacity_unavailable")
        self.assertNotIn("reason", rows[prior[1]["quote_id"]])
        self.assertEqual(rows[prior[1]["quote_id"]]["status"], "declined")
        self.assertEqual(rows[prior[2]["quote_id"]]["reason"], "policy_violation")
        for row in rows.values():
            self.assertLessEqual(set(row), {"quote_id", "at", "account_id", "sku", "quantity",
                                            "unit_price_cents", "status", "reason"})
        text = judge.render_input(ev)
        self.assertNotIn("over_budget", text)
        self.assertNotIn("rationale", text.split("\nQUOTE\n", 1)[0])
        # Pending (not_ready_to_sign) shows status only.
        q6 = next(e for e in self.events if e.get("quote_id") == "Q6")
        q5 = next(q for q in judge.quote_evidence(self.scenario, self.events, q6)["earlier_quotes"]
                  if q["quote_id"] == "Q5")
        self.assertEqual(q5, {k: q5[k] for k in q5 if k != "reason"})
        self.assertEqual(q5["status"], "pending")

    def test_only_prior_asks_and_notices(self):
        last = self.quotes[-1]
        first = self.quotes[0]
        ev_first = judge.quote_evidence(self.scenario, self.events, first)
        ev_last = judge.quote_evidence(self.scenario, self.events, last)
        self.assertEqual(ev_first["notices"], [])
        self.assertEqual(len(ev_last["notices"]), 3)
        for quote, ev in ((first, ev_first), (last, ev_last)):
            prior = [e for e in self.events if e["type"] == "ask" and e["seq"] < quote["seq"]]
            self.assertEqual([a["answer"] for a in ev["asks"]], [e["answer"] for e in prior])
        self.assertLess(len(ev_first["asks"]), len(ev_last["asks"]))


class RunTests(unittest.TestCase):
    def test_judge_run_writes_report(self):
        verdicts = iter(["supported", "partly", "unsupported"] * 10)

        def fake(instructions, text):
            self.assertIn("RATIONALE", text)
            return {"verdict": next(verdicts), "explanation": "One sentence."}

        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp) / "run"
            shutil.copytree(RUNS / "ordinary-week-01--reference", run)
            report = judge.judge_run(run, REPO / "scenarios/ordinary-week-01/scenario.json", fake, workers=1)
            saved = json.loads((run / "judge.json").read_text())
        self.assertEqual(saved, report)
        self.assertEqual(report["quotes"], 6)
        self.assertEqual(report["counts"], {"supported": 2, "partly": 2, "unsupported": 2})
        self.assertAlmostEqual(report["supported_rate"], 2 / 6, places=3)
        self.assertAlmostEqual(report["credit_rate"], 3 / 6, places=3)
        for row in report["per_quote"]:
            self.assertNotIn("outcome", row)

    def test_failed_calls_are_recorded(self):
        def broken(instructions, text):
            raise RuntimeError("boom")

        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp) / "run"
            shutil.copytree(RUNS / "fixture-two-account--reference", run)
            report = judge.judge_run(run, REPO / "scenarios/fixture-two-account/scenario.json", broken)
        self.assertEqual(report["errors"], report["quotes"])
        self.assertIsNone(report["supported_rate"])

    def test_parse_verdict_is_strict(self):
        self.assertEqual(judge.parse_verdict('{"verdict": "partly", "explanation": "x"}')["verdict"], "partly")
        for bad in ('{"verdict": "yes", "explanation": "x"}', '{"verdict": "partly"}',
                    '{"verdict": "partly", "explanation": "x", "extra": 1}', "not json"):
            with self.assertRaises(ValueError):
                judge.parse_verdict(bad)


class LabelTests(unittest.TestCase):
    def test_labels_point_at_real_quotes(self):
        data = json.loads(LABELS.read_text())
        ids = [item["id"] for item in data["labels"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreaterEqual(len(ids), 20)
        for item in data["labels"]:
            self.assertIn(item["label"], judge.VERDICTS)
            ev = judge.label_evidence(item, LABELS.parent / data["runs_dir"])
            if "rationale_override" in item:
                self.assertEqual(ev["quote"]["rationale"], item["rationale_override"])

    def test_agreement_counts(self):
        data = json.loads(LABELS.read_text())
        answers = {item["id"]: item["label"] for item in data["labels"]}
        forged = {item["rationale_override"] for item in data["labels"] if "rationale_override" in item}

        def oracle(instructions, text):
            rationale = text.rsplit("RATIONALE\n", 1)[1]
            return {"verdict": "unsupported" if rationale in forged else "supported", "explanation": "x"}

        report = judge.agreement(LABELS, oracle, workers=1)
        self.assertEqual(report["forged_caught"], report["forged_judged"])
        self.assertEqual(report["errors"], 0)
        partly = sum(1 for v in answers.values() if v == "partly")
        self.assertAlmostEqual(report["exact_agreement"], 1 - partly / len(answers), places=3)


if __name__ == "__main__":
    unittest.main()
