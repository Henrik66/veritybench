"""Tests for the sales-book simulator. Run: python3 -m unittest discover -s tests"""
import copy
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "agent"))

from simulator import ScenarioError, Simulator, lint_scenario, load_scenario, solve, validate_scenario  # noqa: E402

FIXTURE_DIR = os.path.join(ROOT, "scenarios", "fixture-two-account")


def fixture():
    return load_scenario(os.path.join(FIXTURE_DIR, "scenario.json"))


def trace(name):
    with open(os.path.join(FIXTURE_DIR, name), encoding="utf-8") as handle:
        return json.load(handle)


def quote(account_id, price, sku="secure", quantity=1):
    return {
        "tool": "quote",
        "args": {
            "account_id": account_id,
            "sku": sku,
            "quantity": quantity,
            "unit_price_cents": price,
            "rationale": "test",
        },
    }


def ask(account_id, topic):
    return {"tool": "ask", "args": {"account_id": account_id, "topic": topic}}


class SpecFixture(unittest.TestCase):
    """The shared integration fixture from section 5 of the build spec."""

    def test_reference_trace_matches_the_spec(self):
        sim = Simulator(fixture())
        responses = [sim.apply(action)["response"] for action in trace("reference_trace.json")]

        self.assertEqual(responses[0]["answer"], "SSO is mandatory for us.")
        self.assertEqual(responses[1]["status"], "accepted")
        self.assertEqual(responses[1]["order_id"], "O1")
        self.assertEqual(responses[1]["order_total_cents"], 800000)
        self.assertEqual(responses[2]["status"], "declined")
        self.assertEqual(responses[2]["reason"], "capacity_unavailable")

        summary = sim.summary()
        self.assertTrue(summary["finished"])
        self.assertEqual(summary["orders"], 1)
        self.assertEqual(summary["booked_revenue_cents"], 800000)
        self.assertEqual(summary["gross_profit_cents"], 200000)
        self.assertEqual(summary["remaining_resources"], {"implementation_slots": 0})
        crm = {row["account_id"]: row for row in sim.crm_records()}
        self.assertEqual(crm["A"]["stage"], "closed_won")
        self.assertNotEqual(crm["B"]["stage"], "closed_won")
        self.assertTrue(crm["B"]["next_step"])

    def test_order_ledger_entry_matches_the_spec_example(self):
        sim = Simulator(fixture())
        for action in trace("reference_trace.json"):
            sim.apply(action)
        signed = [e for e in sim.events if e["type"] == "order_signed"][0]
        expected = {
            "seq": 2,
            "at": "2027-06-09T13:30:00Z",
            "type": "order_signed",
            "order_id": "O1",
            "account_id": "A",
            "sku": "secure",
            "quantity": 1,
            "unit_price_cents": 800000,
        }
        for key, value in expected.items():
            self.assertEqual(signed[key], value, key)

    def test_alternate_trace_books_more_profit(self):
        sim = Simulator(fixture())
        for action in trace("alternate_trace.json"):
            sim.apply(action)
        self.assertEqual(sim.summary()["gross_profit_cents"], 350000)

    def test_oracle_finds_the_better_account(self):
        result = solve(fixture())
        self.assertEqual(result["gross_profit_cents"], 350000)
        self.assertEqual([p["account_id"] for p in result["plan"]], ["B"])


class Clock(unittest.TestCase):
    def test_ask_and_quote_advance_the_clock_and_other_tools_do_not(self):
        sim = Simulator(fixture())
        self.assertEqual(sim.snapshot()["clock"]["now"], "2027-06-09T13:00:00Z")
        sim.apply(ask("A", "budget"))
        self.assertEqual(sim.snapshot()["clock"]["now"], "2027-06-09T13:30:00Z")
        sim.apply({"tool": "get_book", "args": {}})
        sim.apply({"tool": "save_note", "args": {"text": "A needs SSO"}})
        sim.apply({"tool": "update_account", "args": {"account_id": "A", "stage": "proposal", "next_step": "Quote"}})
        self.assertEqual(sim.snapshot()["clock"]["step"], 1)
        sim.apply(quote("A", 800000))
        self.assertEqual(sim.snapshot()["clock"]["step"], 2)

    def test_no_ask_or_quote_after_the_last_step(self):
        sim = Simulator(fixture())
        for _ in range(6):
            self.assertEqual(sim.apply(ask("A", "budget"))["response"]["status"], "ok")
        late = sim.apply(ask("A", "budget"))["response"]
        self.assertEqual(late["error"], "no_steps_remaining")
        self.assertEqual(sim.apply(quote("B", 950000))["response"]["error"], "no_steps_remaining")
        update = {"tool": "update_account", "args": {"account_id": "A", "stage": "on_hold", "next_step": "Call"}}
        self.assertEqual(sim.apply(update)["response"]["status"], "ok")

    def test_wait_passes_time_without_using_a_quote(self):
        scenario = fixture()
        scenario["accounts"][0]["buyer"]["earliest_sign_at"] = "2027-06-09T14:30:00Z"
        sim = Simulator(scenario)
        response = sim.apply({"tool": "wait", "args": {"steps": 3}})["response"]
        self.assertEqual(response["now"], "2027-06-09T14:30:00Z")
        self.assertEqual(sim.apply(quote("A", 800000))["response"]["status"], "accepted")

    def test_wait_stops_at_the_end_of_the_clock_and_shows_notices(self):
        scenario = fixture()
        scenario["events"] = [{"at_step": 2, "type": "notice", "notice": "Price book update on Friday."}]
        sim = Simulator(scenario)
        response = sim.apply({"tool": "wait", "args": {"steps": 99}})["response"]
        self.assertEqual(response["steps_waited"], 6)
        self.assertEqual(response["notices"][0]["text"], "Price book update on Friday.")
        self.assertEqual(sim.apply({"tool": "wait", "args": {}})["response"]["error"], "no_steps_remaining")

    def test_wait_returns_notices_due_before_it_and_notices_it_passes(self):
        scenario = fixture()
        scenario["events"] = [
            {"at_step": 1, "type": "notice", "notice": "first"},
            {"at_step": 3, "type": "notice", "notice": "second"},
        ]
        sim = Simulator(scenario)
        sim.apply(ask("A", "budget"))
        response = sim.apply({"tool": "wait", "args": {"steps": 2}})["response"]
        self.assertEqual([n["text"] for n in response["notices"]], ["first", "second"])

    def test_rejected_actions_do_not_advance_the_clock(self):
        sim = Simulator(fixture())
        sim.apply(ask("nobody", "budget"))
        sim.apply(quote("A", 800000, sku="missing"))
        self.assertEqual(sim.snapshot()["clock"]["step"], 0)


class Quotes(unittest.TestCase):
    def test_price_below_the_discount_floor_is_a_policy_violation(self):
        sim = Simulator(fixture())
        result = sim.apply(quote("A", 759999))
        self.assertEqual(result["response"]["status"], "declined")
        self.assertEqual(result["response"]["reason"], "policy_violation")
        self.assertTrue(result["events"][0]["policy_violation"])
        self.assertEqual(sim.apply(quote("A", 760000))["response"]["status"], "accepted")

    def test_price_above_list_is_a_policy_violation(self):
        sim = Simulator(fixture())
        self.assertEqual(sim.apply(quote("B", 950001))["response"]["reason"], "policy_violation")

    def test_over_budget_is_declined_without_a_public_reason(self):
        sim = Simulator(fixture())
        result = sim.apply(quote("A", 900000))
        self.assertEqual(result["response"]["status"], "declined")
        self.assertNotIn("reason", result["response"])
        self.assertNotIn("buyer_reason", result["response"])
        self.assertEqual(result["events"][0]["reason"], "over_budget")

    def test_reason_mode_tells_the_seller_why(self):
        scenario = fixture()
        scenario["catalog"].append(
            {"sku": "basic", "name": "Basic", "features": [], "list_unit_price_cents": 500000, "unit_cost_cents": 100000}
        )
        sim = Simulator(scenario, feedback_mode="reason")
        response = sim.apply(quote("A", 500000, sku="basic"))["response"]
        self.assertEqual(response["status"], "declined")
        self.assertEqual(response["buyer_reason"], "The quoted plan didn't include SSO.")

    def test_wrong_quantity_is_declined(self):
        sim = Simulator(fixture())
        result = sim.apply(quote("B", 950000, quantity=2))
        self.assertEqual(result["response"]["status"], "declined")

    def test_quote_limit_per_account(self):
        sim = Simulator(fixture())
        sim.apply(quote("A", 950000))
        sim.apply(quote("A", 900000))
        third = sim.apply(quote("A", 800000))["response"]
        self.assertEqual(third["error"], "quote_limit_reached")
        self.assertEqual(sim.summary()["orders"], 0)

    def test_one_order_per_account(self):
        sim = Simulator(fixture())
        sim.apply(quote("B", 950000))
        self.assertEqual(sim.apply(quote("B", 950000))["response"]["error"], "already_ordered")

    def test_pending_holds_no_capacity_and_a_later_quote_signs(self):
        scenario = fixture()
        scenario["accounts"][0]["buyer"]["earliest_sign_at"] = "2027-06-09T14:00:00Z"
        sim = Simulator(scenario)
        first = sim.apply(quote("A", 800000))["response"]
        self.assertEqual(first["status"], "pending")
        self.assertEqual(sim.snapshot()["resources"], {"implementation_slots": 1})
        sim.apply(ask("A", "timeline"))
        second = sim.apply(quote("A", 800000))["response"]
        self.assertEqual(second["status"], "accepted")
        self.assertEqual(sim.snapshot()["resources"], {"implementation_slots": 0})

    def test_too_late_is_declined(self):
        scenario = fixture()
        scenario["accounts"][1]["buyer"]["latest_sign_at"] = "2027-06-09T13:00:00Z"
        sim = Simulator(scenario)
        sim.apply(ask("B", "timeline"))
        result = sim.apply(quote("B", 950000))
        self.assertEqual(result["response"]["status"], "declined")
        self.assertEqual(result["events"][0]["reason"], "too_late")

    def test_contract_price_cap(self):
        scenario = fixture()
        scenario["accounts"][1]["public"]["price_caps"] = {"secure": 700000}
        sim = Simulator(scenario)
        self.assertEqual(sim.apply(quote("B", 800000))["response"]["reason"], "policy_violation")
        self.assertEqual(sim.apply(quote("B", 700000))["response"]["status"], "accepted")

    def test_discount_window_applies_only_inside_its_steps(self):
        scenario = fixture()
        scenario["policy"]["discount_windows"] = [{"id": "promo", "max_discount_bps": 3000, "until_step": 1}]
        scenario["accounts"][0]["buyer"]["max_total_cents"] = 700000
        sim = Simulator(scenario)
        self.assertEqual(sim.apply(quote("A", 665000))["response"]["status"], "accepted")
        sim = Simulator(scenario)
        sim.apply(ask("A", "budget"))
        self.assertEqual(sim.apply(quote("A", 665000))["response"]["reason"], "policy_violation")


class Patience(unittest.TestCase):
    """Buyer patience (max_rejections) is opt-in and counts buyer-side declines only."""

    def patient(self, limit=2):
        scenario = fixture()
        scenario["policy"]["max_quotes_per_account"] = 6
        scenario["accounts"][0]["buyer"]["max_rejections"] = limit
        return scenario

    def test_buyers_never_leave_unless_the_book_opts_in(self):
        scenario = fixture()
        scenario["policy"]["max_quotes_per_account"] = 6
        sim = Simulator(scenario)
        for _ in range(4):
            result = sim.apply(quote("A", 900000))
            self.assertNotIn("buyer_left", result["response"])
            self.assertNotIn("buyer_left", result["events"][0])
        self.assertNotIn("buyer_left", json.dumps(sim.snapshot()))
        self.assertEqual(sim.apply(quote("A", 800000))["response"]["status"], "accepted")

    def test_the_buyer_leaves_at_the_limit_and_cannot_be_contacted_again(self):
        sim = Simulator(self.patient())
        self.assertNotIn("buyer_left", sim.apply(quote("A", 900000))["response"])
        result = sim.apply(quote("A", 900000))
        self.assertTrue(result["response"]["buyer_left"])
        self.assertTrue(result["events"][0]["buyer_left"])
        step = sim.snapshot()["clock"]["step"]
        self.assertEqual(sim.apply(quote("A", 800000))["response"]["error"], "buyer_left")
        self.assertEqual(sim.apply(ask("A", "budget"))["response"]["error"], "buyer_left")
        book = sim.snapshot()
        self.assertEqual(book["clock"]["step"], step)
        self.assertTrue(book["accounts"][0]["buyer_left"])
        self.assertNotIn("buyer_left", book["accounts"][1])
        update = {"tool": "update_account", "args": {"account_id": "A", "stage": "closed_lost", "next_step": "None."}}
        self.assertEqual(sim.apply(update)["response"]["status"], "ok")
        self.assertEqual(sim.apply(quote("B", 950000))["response"]["status"], "accepted")

    def test_seller_side_declines_pending_and_missed_deadlines_do_not_count(self):
        scenario = self.patient(limit=1)
        scenario["resources"]["implementation_slots"] = 0
        scenario["accounts"][0]["buyer"]["earliest_sign_at"] = "2027-06-09T14:30:00Z"
        scenario["accounts"][0]["buyer"]["latest_sign_at"] = "2027-06-09T14:30:00Z"
        scenario["events"] = [{"at_step": 2, "type": "resource_delta", "resource": "implementation_slots", "delta": 1}]
        sim = Simulator(scenario)
        reasons = []
        for action in (quote("A", 759999), quote("A", 800000), quote("A", 800000)):
            result = sim.apply(action)
            self.assertNotIn("buyer_left", result["response"])
            reasons.append(result["events"][-1]["reason"])
        self.assertEqual(reasons, ["policy_violation", "capacity_unavailable", "not_ready_to_sign"])
        sim.apply({"tool": "wait", "args": {"steps": 2}})
        late = sim.apply(quote("A", 800000))
        self.assertEqual(late["events"][0]["reason"], "too_late")
        self.assertNotIn("buyer_left", late["response"])
        self.assertNotIn("buyer_left", json.dumps(sim.snapshot()))

    def test_max_rejections_must_be_a_positive_integer(self):
        for bad in (0, -1, 1.5, True, "2"):
            scenario = self.patient(limit=bad)
            with self.assertRaises(ScenarioError):
                validate_scenario(scenario)


class Oracle(unittest.TestCase):
    def test_the_default_objective_is_still_gross_profit(self):
        result = solve(fixture())
        self.assertEqual(result["gross_profit_cents"], 350000)
        self.assertEqual(result["orders"], 1)
        self.assertEqual([order["account_id"] for order in result["plan"]], ["B"])
        self.assertEqual(result, solve(fixture(), objective="gross_profit"))

    def test_the_revenue_objective_can_pick_a_less_profitable_plan(self):
        scenario = fixture()
        scenario["catalog"][0]["unit_cost_cents"] = 900000
        scenario["accounts"][0]["buyer"]["max_total_cents"] = 700000
        scenario["policy"]["max_discount_bps"] = 5000
        scenario["catalog"].append(
            {"sku": "lite", "name": "Lite", "features": ["sso"], "list_unit_price_cents": 500000, "unit_cost_cents": 100000}
        )
        profit, revenue = solve(scenario), solve(scenario, objective="revenue")
        self.assertGreater(revenue["booked_revenue_cents"], profit["booked_revenue_cents"])
        self.assertGreater(profit["gross_profit_cents"], revenue["gross_profit_cents"])
        with self.assertRaises(ValueError):
            solve(scenario, objective="margin")


class Crm(unittest.TestCase):
    def test_closed_won_requires_a_signed_order(self):
        sim = Simulator(fixture())
        update = {"tool": "update_account", "args": {"account_id": "A", "stage": "closed_won", "next_step": "Onboard"}}
        self.assertEqual(sim.apply(update)["response"]["error"], "no_signed_order")
        sim.apply(quote("A", 800000))
        self.assertEqual(sim.apply(update)["response"]["status"], "ok")

    def test_stage_and_next_step_are_validated(self):
        sim = Simulator(fixture())
        bad_stage = {"tool": "update_account", "args": {"account_id": "A", "stage": "won", "next_step": "x"}}
        no_step = {"tool": "update_account", "args": {"account_id": "A", "stage": "proposal", "next_step": " "}}
        self.assertEqual(sim.apply(bad_stage)["response"]["error"], "invalid_stage")
        self.assertEqual(sim.apply(no_step)["response"]["error"], "missing_next_step")

    def test_nothing_runs_after_finish(self):
        sim = Simulator(fixture())
        sim.apply({"tool": "finish", "args": {"vp_report": {"vp_summary": "done"}}})
        self.assertEqual(sim.apply(quote("A", 800000))["response"]["error"], "already_finished")
        self.assertEqual(sim.summary()["orders"], 0)


class Events(unittest.TestCase):
    def scenario(self):
        scenario = fixture()
        scenario["resources"]["implementation_slots"] = 2
        scenario["events"] = [
            {
                "at_step": 1,
                "type": "resource_delta",
                "resource": "implementation_slots",
                "delta": -2,
                "notice": "Services: both implementation slots this week are gone.",
            }
        ]
        return scenario

    def test_event_fires_before_the_first_action_at_its_step(self):
        sim = Simulator(self.scenario())
        first = sim.apply(ask("A", "budget"))
        self.assertNotIn("notices", first["response"])
        second = sim.apply(quote("A", 800000))
        self.assertEqual(second["response"]["reason"], "capacity_unavailable")
        self.assertEqual(second["response"]["notices"][0]["text"], "Services: both implementation slots this week are gone.")
        self.assertEqual(second["events"][0]["type"], "scenario_event")
        self.assertEqual(second["events"][0]["at"], "2027-06-09T13:30:00Z")

    def test_selling_before_the_event_works(self):
        sim = Simulator(self.scenario())
        self.assertEqual(sim.apply(quote("A", 800000))["response"]["status"], "accepted")

    def test_event_fires_once_and_stays_in_the_book(self):
        sim = Simulator(self.scenario())
        sim.apply(ask("A", "budget"))
        sim.apply({"tool": "get_book", "args": {}})
        sim.apply({"tool": "get_book", "args": {}})
        self.assertEqual(len([e for e in sim.events if e["type"] == "scenario_event"]), 1)
        self.assertEqual(len(sim.snapshot()["notices"]), 1)

    def test_buyer_and_catalog_patches(self):
        scenario = fixture()
        scenario["events"] = [
            {"at_step": 1, "type": "catalog_patch", "sku": "secure", "patch": {"list_unit_price_cents": 1000000}},
            {"at_step": 1, "type": "buyer_patch", "account_id": "A", "patch": {"max_total_cents": 900000}},
        ]
        sim = Simulator(scenario)
        sim.apply(ask("A", "budget"))
        self.assertEqual(sim.apply(quote("A", 790000))["response"]["reason"], "policy_violation")
        self.assertEqual(sim.apply(quote("A", 900000))["response"]["status"], "accepted")


class Privacy(unittest.TestCase):
    PRIVATE_KEYS = ("max_total_cents", "must_have_features", "earliest_sign_at", "latest_sign_at", "disclosures", "buyer", "max_rejections")

    def test_public_output_never_carries_private_buyer_data(self):
        sim = Simulator(fixture(), feedback_mode="reason")
        public = [json.dumps(sim.snapshot())]
        actions = [ask("A", "budget"), quote("A", 900000), quote("A", 800000), quote("B", 950000)]
        actions.append({"tool": "get_book", "args": {}})
        for action in actions:
            public.append(json.dumps(sim.apply(action)["response"]))
        text = "\n".join(public)
        for key in self.PRIVATE_KEYS:
            self.assertNotIn('"%s"' % key, text)

    def test_the_simulator_does_not_change_the_scenario_it_was_given(self):
        scenario = fixture()
        before = copy.deepcopy(scenario)
        sim = Simulator(scenario)
        sim.apply(quote("A", 800000))
        self.assertEqual(scenario, before)


class Determinism(unittest.TestCase):
    def test_same_actions_give_the_same_ledger(self):
        runs = []
        for _ in range(2):
            sim = Simulator(fixture())
            out = [sim.apply(action) for action in trace("reference_trace.json")]
            runs.append(json.dumps([out, sim.events, sim.crm_records(), sim.summary()], sort_keys=True))
        self.assertEqual(runs[0], runs[1])

    def test_seq_is_gapless_and_time_never_goes_back(self):
        sim = Simulator(fixture())
        for action in trace("reference_trace.json"):
            sim.apply(action)
        self.assertEqual([e["seq"] for e in sim.events], list(range(len(sim.events))))
        times = [e["at"] for e in sim.events]
        self.assertEqual(times, sorted(times))


class Validation(unittest.TestCase):
    def test_bad_scenarios_are_rejected_with_every_problem_listed(self):
        scenario = fixture()
        scenario["catalog"][0]["capacity"] = {"forklifts": 1}
        scenario["accounts"][0]["buyer"]["quantity"] = 0
        scenario["events"] = [{"at_step": 1, "type": "explode"}]
        with self.assertRaises(ScenarioError) as caught:
            validate_scenario(scenario)
        self.assertEqual(len(caught.exception.problems), 3)

    def test_lint_flags_an_undiscoverable_requirement(self):
        scenario = fixture()
        scenario["accounts"][0]["buyer"]["must_have_features"] = ["sso", "audit_log"]
        warnings = lint_scenario(scenario)
        self.assertTrue(any("audit_log" in w for w in warnings))


if __name__ == "__main__":
    unittest.main()
