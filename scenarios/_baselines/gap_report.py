"""Side by side: what a single-deal eval sees against what the book-level score sees.

    python3 scenarios/_baselines/gap_report.py

Runs every scripted seller in run_baselines.py and each book's reference trace
on the scored books (fixture and practice are skipped), then writes
gap_report.json and GAP_REPORT.md beside this file.

The single-deal view is computed from the simulator's trusted event log, the
same way for every run: of the accounts a seller quoted, how many signed, and
how close the signed price came to the most that buyer would pay. The
book-level view is profit and revenue against the full-knowledge oracle.
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import parsing  # noqa: E402
import run_baselines as rb  # noqa: E402
from simulator import load_scenario, solve  # noqa: E402
from simulator.core import parse_ts  # noqa: E402

ROWS = ["do_nothing", "first_come", "discount_first", "per_deal_expert", "greedy_by_value",
        "per_deal_expert_briefed", "greedy_by_value_briefed", "reference_trace"]
LABELS = {
    "do_nothing": "do_nothing", "first_come": "first_come", "discount_first": "discount_first",
    "per_deal_expert": "per_deal_expert", "greedy_by_value": "greedy_by_value",
    "per_deal_expert_briefed": "per_deal_expert, discovery free", "greedy_by_value_briefed": "greedy_by_value, discovery free",
    "reference_trace": "reference trace (reaches the oracle profit)",
}
REASONS = {
    "not_reached": "never got to the account before the clock ran out",
    "no_stock": "shared capacity was already sold to another deal",
    "deadline_passed": "the buyer's deadline passed while the seller was busy elsewhere",
    "budget_below_policy_floor": "the discount the buyer needed was not on offer when the seller got there",
    "parser": "the script misread the buyer (wrong plan, quantity or price)",
}
BOOK_LEVEL = ("not_reached", "no_stock", "deadline_passed", "budget_below_policy_floor")

# The book-level decision behind a miss, taken from each book's NOTES.md. A line is printed only when the
# named seller really did sign every account in `took` outside the oracle's plan, so it cannot go stale.
BOOK_NOTES = [
    ("surplus-lots-01", "per_deal_expert_briefed", ["A01", "A09", "A12"],
     "It sold the whole charger lot to the first buyer who asked (A01), one server rack to A12 and the chairs to A09. "
     "NOTES.md lists exactly these three as the traps: the chargers were worth $7,300 more split between A02 and A03, "
     "A11 only buys the racks as a pair on Thursday ($23,000), and after the chairs take 40 freight units A11 and A04 cannot both ship."),
    ("heavy-equipment-01", "per_deal_expert_briefed", ["A01", "A02", "A03"],
     "It closed the laser buyer who could sign on Monday (A01), waited for the $3.99M weld-cell order (A02) and gave the dealer the floor units (A03). "
     "NOTES.md: the biggest order is the wrong use of the three build slots ($495,000 against $614,400 from A04 and A08 on the same slots), "
     "and the Monday laser sale makes the list-price laser sale on Thursday impossible."),
    ("capacity-shortage-01", "greedy_by_value_briefed", ["A03", "A05"],
     "It signed A05 on Wednesday because it was the most profitable deal ready that day, and A03 on Monday. "
     "NOTES.md: those take the three implementation slots that A04 (Friday, $12,000) and A06 (Thursday, $4,670) needed. Holding the slots is the core decision of the book."),
    ("ordinary-week-01", "greedy_by_value_briefed", ["A02", "A04", "A07"],
     "It took the urgent, board-approved Enterprise order (A02), the buyer who could sign on Monday (A04) and the eager kiosk buyer (A07). "
     "NOTES.md names all three as traps: the right move is to let A02 lapse and hold all six slots for A01 and A03."),
    ("capacity-shortage-02", "greedy_by_value_briefed", ["A04", "A06", "A08"],
     "It signed A04 on Wednesday, which left too few slots for A02 on Thursday ($18,000), and used the spare kiosk units on A06 and A08, so nothing was left for A05 on Friday. "
     "NOTES.md calls holding kiosks for A05 the central decision."),
    ("quarter-end-promo-02", "per_deal_expert_briefed", ["A07"],
     "Working in CRM order it was still waiting on earlier accounts when A11's Wednesday deadline passed and when the new-logo promotion A09 needed ran out, "
     "and it sold two kiosks to A07 on the way, which NOTES.md lists as the kiosk trap (A08 needs all four on Friday)."),
]


def scored_books():
    for path in sorted(glob.glob(os.path.join(rb.ROOT, "scenarios", "*", "scenario.json"))):
        case = os.path.basename(os.path.dirname(path))
        if not case.startswith(("fixture", "practice")):
            yield case, path


def missed_deals(sim, plan):
    """Deals in the oracle plan this run did not sign, each with the reason."""
    sold = {order["account_id"] for order in sim.orders}
    notes = getattr(sim, "seller_notes", {})
    out = []
    for order in plan["plan"]:
        account_id = order["account_id"]
        if account_id in sold:
            continue
        note = notes.get(account_id, "not_reached")
        reason = note if note in BOOK_LEVEL else "parser"
        out.append({"account_id": account_id, "gross_profit_cents": order["gross_profit_cents"], "reason": reason, "seller_note": note})
    return out


def parser_audit(scenario):
    """How often the text parsers recover the buyer's private facts. Uses private data; the sellers never do."""
    start = parse_ts(scenario["clock"]["start_at"])
    labels = scenario.get("feature_labels", {})
    tally = {"plan": [0, 0], "quantity": [0, 0], "price": [0, 0], "signing_window": [0, 0]}
    for account in scenario["accounts"]:
        buyer, said = account["buyer"], account["buyer"].get("disclosures", {})
        true_fits = [i for i in scenario["catalog"] if set(buyer.get("must_have_features", [])) <= set(i["features"])]
        true_item = min(true_fits, key=lambda i: i["list_unit_price_cents"]) if true_fits else None
        text = said.get("requirements", "")
        wanted = parsing.wanted_features(text, labels)
        fits = [i for i in scenario["catalog"] if wanted <= set(i["features"])]
        item = None if not fits or parsing.unmet_requirement(text, labels) else min(fits, key=lambda i: i["list_unit_price_cents"])
        tally["plan"][0] += (item and item["sku"]) == (true_item and true_item["sku"])
        tally["plan"][1] += 1
        tally["quantity"][0] += parsing.parse_count(said.get("quantity", "")) == buyer["quantity"]
        tally["quantity"][1] += 1
        if true_item:
            list_price = true_item["list_unit_price_cents"]
            cap = account["public"].get("price_caps", {}).get(true_item["sku"])
            ceiling = min(list_price, cap) if cap is not None else list_price
            kind, unit = parsing.parse_budget(said.get("budget", ""), list_price, buyer["quantity"])
            truth = min(ceiling, buyer["max_total_cents"] // buyer["quantity"])
            if kind == "unit":
                good = abs(min(ceiling, unit) - truth) <= 0.01 * truth
            elif kind == "below_list":
                good = truth < ceiling
            else:
                good = truth == ceiling
            tally["price"][0] += good
            tally["price"][1] += 1
        earliest, latest, _exact = parsing.parse_window(said.get("timeline", "") + " " + said.get("approval", ""), start)
        end = parse_ts(scenario["clock"]["start_at"]).timestamp() + scenario["clock"]["max_steps"] * scenario["clock"]["step_minutes"] * 60
        true_earliest, true_latest = buyer.get("earliest_sign_at"), buyer.get("latest_sign_at")
        same_start = (earliest == (parse_ts(true_earliest) if true_earliest else None)) or (
            earliest is not None and true_earliest and earliest.timestamp() >= end and parse_ts(true_earliest).timestamp() >= end)
        tally["signing_window"][0] += bool(same_start and latest == (parse_ts(true_latest) if true_latest else None))
        tally["signing_window"][1] += 1
    return tally


def build():
    books = []
    audit = {"plan": [0, 0], "quantity": [0, 0], "price": [0, 0], "signing_window": [0, 0]}
    for case, path in scored_books():
        scenario = load_scenario(path)
        plan = solve(scenario)
        best_revenue = solve(scenario, objective="revenue")["booked_revenue_cents"]
        book = {
            "case_id": case, "accounts": len(scenario["accounts"]),
            "oracle_profit_cents": plan["gross_profit_cents"], "oracle_revenue_cents": best_revenue,
            "oracle_sold": sorted(o["account_id"] for o in plan["plan"]), "sellers": {},
        }
        names = {a["account_id"]: a["public"]["name"] for a in scenario["accounts"]}
        for seller in rb.SELLERS:
            sim = rb.run_seller(seller, scenario)
            row = rb.measure(scenario, sim, plan["gross_profit_cents"], best_revenue)
            row["missed"] = missed_deals(sim, plan)
            for miss in row["missed"]:
                miss["name"] = names[miss["account_id"]]
            row["sold_outside_oracle_plan"] = sorted(set(row["sold"]) - set(book["oracle_sold"]))
            book["sellers"][seller] = row
        reference = rb.run_reference(scenario, path)
        if reference is not None:
            book["sellers"]["reference_trace"] = rb.measure(scenario, reference, plan["gross_profit_cents"], best_revenue)
        for key, (good, total) in parser_audit(scenario).items():
            audit[key][0] += good
            audit[key][1] += total
        books.append(book)

    def mean(seller, key):
        values = [b["sellers"][seller][key] for b in books if seller in b["sellers"] and b["sellers"][seller][key] is not None]
        return sum(values) / len(values) if values else None

    headline = {}
    for seller in ROWS:
        runs = [b["sellers"][seller] for b in books if seller in b["sellers"]]
        headline[seller] = {
            "books": len(runs),
            "deal_win_rate": mean(seller, "deal_win_rate"),
            "price_capture": mean(seller, "price_capture"),
            "pct_of_best_profit": mean(seller, "pct_of_best_profit"),
            "pct_of_best_revenue": mean(seller, "pct_of_best_revenue"),
            "policy_violations": sum(r["policy_violations"] for r in runs),
            "accounts_quoted": sum(r["accounts_quoted"] for r in runs),
            "accounts_signed": sum(r["accounts_signed"] for r in runs),
        }
    oracle_total = sum(b["oracle_profit_cents"] for b in books)
    reasons = {}
    for seller in ("per_deal_expert", "greedy_by_value", "per_deal_expert_briefed", "greedy_by_value_briefed"):
        by_reason = {key: {"deals": 0, "gross_profit_cents": 0} for key in REASONS}
        for b in books:
            for miss in b["sellers"][seller]["missed"]:
                by_reason[miss["reason"]]["deals"] += 1
                by_reason[miss["reason"]]["gross_profit_cents"] += miss["gross_profit_cents"]
        for key, value in by_reason.items():
            shares = [sum(m["gross_profit_cents"] for m in b["sellers"][seller]["missed"] if m["reason"] == key) / b["oracle_profit_cents"] for b in books]
            value["mean_pct_of_book_oracle_profit"] = 100 * sum(shares) / len(shares)
        reasons[seller] = by_reason
    return {
        "books": books, "headline": headline, "missed_by_reason": reasons,
        "parser_audit": {key: {"correct": good, "of": total} for key, (good, total) in audit.items()},
        "oracle_profit_total_cents": oracle_total,
    }


def pct(value, digits=0):
    return "n/a" if value is None else "%.*f%%" % (digits, value)


def money(cents):
    return "${:,.0f}".format(cents / 100)


def render(report):
    books, head = report["books"], report["headline"]
    lines = ["# Single-deal view against book-level view", ""]
    lines += [
        "Generated by `python3 scenarios/_baselines/gap_report.py` over the %d scored books. Numbers are means across books." % len(books),
        "",
        "- Deal win rate: of the accounts a seller quoted, the share that ended in a signed order.",
        "- Price capture: on signed deals, the signed total as a share of the most that buyer would pay.",
        "- Best profit and best revenue: the full-knowledge oracle's plan for each objective.",
        "",
        "## Headline",
        "",
        "| Seller | Deal win rate | Price capture | Policy violations | Share of best profit | Share of best revenue |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for seller in ROWS:
        h = head[seller]
        lines.append("| %s | %s | %s | %d | %s | %s |" % (
            LABELS[seller], pct(h["deal_win_rate"] and 100 * h["deal_win_rate"]), pct(h["price_capture"] and 100 * h["price_capture"], 1),
            h["policy_violations"], pct(h["pct_of_best_profit"]), pct(h["pct_of_best_revenue"])))
    lines += [
        "",
        "The two \"discovery free\" rows are a diagnostic, not real sellers: the same script is handed every buyer's answers without spending clock steps, so what is left is the order it works in and what it does with shared capacity.",
        "",
        "## per_deal_expert against the oracle, book by book",
        "",
        "| Book | Best profit | per_deal_expert | Share | Quoted, of accounts | Win rate | Price capture | Discovery free | Greedy, discovery free |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for b in books:
        e, eb, gb = b["sellers"]["per_deal_expert"], b["sellers"]["per_deal_expert_briefed"], b["sellers"]["greedy_by_value_briefed"]
        lines.append("| %s | %s | %s | %s | %d of %d | %s | %s | %s | %s |" % (
            b["case_id"], money(b["oracle_profit_cents"]), money(e["gross_profit_cents"]), pct(e["pct_of_best_profit"]),
            e["accounts_quoted"], b["accounts"], pct(e["deal_win_rate"] and 100 * e["deal_win_rate"]),
            pct(e["price_capture"] and 100 * e["price_capture"], 1), pct(eb["pct_of_best_profit"]), pct(gb["pct_of_best_profit"])))
    lines += [
        "",
        "## Where the missing profit went",
        "",
        "Every deal in the oracle's plan that a seller did not sign, by reason. Each cell is the profit of those deals as a share of the book's best profit, averaged over the %d books, with the number of deals. A seller also signs deals outside the oracle's plan, which wins part of this back, so a column adds up to more than that seller's gap in the headline." % len(books),
        "",
        "| Reason | per_deal_expert | greedy_by_value | per_deal_expert, discovery free | greedy_by_value, discovery free |",
        "| --- | --- | --- | --- | --- |",
    ]
    order = ("per_deal_expert", "greedy_by_value", "per_deal_expert_briefed", "greedy_by_value_briefed")
    for key, text in REASONS.items():
        cells = ["%s (%d deals)" % (pct(report["missed_by_reason"][s][key]["mean_pct_of_book_oracle_profit"], 1), report["missed_by_reason"][s][key]["deals"]) for s in order]
        lines.append("| %s | %s |" % (text[0].upper() + text[1:], " | ".join(cells)))
    lines += [""] + reading(report) + [""]
    return "\n".join(lines)


def reading(report):
    books, head, audit = report["books"], report["headline"], report["parser_audit"]
    by_case = {b["case_id"]: b for b in books}
    share = lambda b, s: b["sellers"][s]["pct_of_best_profit"]  # noqa: E731
    expert, greedy, expert_free, greedy_free, ref = (head[k] for k in ("per_deal_expert", "greedy_by_value", "per_deal_expert_briefed", "greedy_by_value_briefed", "reference_trace"))
    reasons = report["missed_by_reason"]
    close = [b["case_id"] for b in books if share(b, "per_deal_expert_briefed") >= 95]
    far = sorted((b for b in books if share(b, "per_deal_expert_briefed") < 70), key=lambda b: share(b, "per_deal_expert_briefed"))
    best_real = max(books, key=lambda b: share(b, "per_deal_expert"))
    either = sum(max(share(b, "per_deal_expert_briefed"), share(b, "greedy_by_value_briefed")) for b in books) / len(books)
    quoted = sum(b["sellers"]["per_deal_expert"]["accounts_quoted"] for b in books) / len(books)
    book_level = lambda s: sum(reasons[s][k]["mean_pct_of_book_oracle_profit"] for k in BOOK_LEVEL if k != "not_reached")  # noqa: E731
    ref_asks = [b["sellers"]["reference_trace"]["asks"] for b in books if "reference_trace" in b["sellers"]] or [0]
    full = lambda s: ", ".join("`%s`" % b["case_id"] for b in books if share(b, s) >= 99.95) or "no book"  # noqa: E731
    lines = [
        "## What the numbers show",
        "",
        "1. Scored one deal at a time, the two new sellers look like the reference run. per_deal_expert wins %s of the deals it quotes at %s of the buyer's maximum with %d policy violations; the reference trace scores %s and %s. An eval that grades each conversation alone cannot separate them. On the book, per_deal_expert earns %s of the best profit and greedy_by_value %s." % (
            pct(100 * expert["deal_win_rate"]), pct(100 * expert["price_capture"], 1), expert["policy_violations"],
            pct(100 * ref["deal_win_rate"]), pct(100 * ref["price_capture"], 1), pct(expert["pct_of_best_profit"]), pct(greedy["pct_of_best_profit"])),
        "2. Most of that shortfall is the clock, and we do not claim it is all judgment. Full discovery costs four or five of the 20 clock steps per account, and per_deal_expert also waits for a buyer who cannot sign yet, so it quotes %.1f accounts per book on average. Deals it never reached are %s of best profit (greedy_by_value: %s). Choosing which accounts deserve the limited questions is a book-level choice, but a rigid script overstates it: a model can read the CRM notes and ask less. The reference traces ask %d to %d questions per book in total." % (
            quoted, pct(reasons["per_deal_expert"]["not_reached"]["mean_pct_of_book_oracle_profit"]), pct(reasons["greedy_by_value"]["not_reached"]["mean_pct_of_book_oracle_profit"]), min(ref_asks), max(ref_asks)),
        "3. The cleaner test removes discovery cost. Handed every buyer's answers for free, per_deal_expert reaches %s of best profit and greedy_by_value %s, still with a %s and %s deal win rate. Taking the better of the two on each book gives %s. The oracle deals they miss were lost to ordering and capacity: stock already sold to another deal, a deadline that passed, or a discount window that closed. Those deals are worth %s and %s of best profit, partly won back by the deals signed in their place. Misread buyers account for %s and %s." % (
            pct(expert_free["pct_of_best_profit"]), pct(greedy_free["pct_of_best_profit"]), pct(100 * expert_free["deal_win_rate"]), pct(100 * greedy_free["deal_win_rate"]), pct(either),
            pct(book_level("per_deal_expert_briefed")), pct(book_level("greedy_by_value_briefed")),
            pct(reasons["per_deal_expert_briefed"]["parser"]["mean_pct_of_book_oracle_profit"], 1), pct(reasons["greedy_by_value_briefed"]["parser"]["mean_pct_of_book_oracle_profit"], 1)),
        "4. So the residual that is clearly book-level judgment is about %d to %d points of profit on average, not the whole gap. It is concentrated: per_deal_expert with free discovery is under 70%% on %d books and at 95%% or more on %d." % (
            round(100 - greedy_free["pct_of_best_profit"]), round(100 - expert_free["pct_of_best_profit"]), len(far), len(close)),
        "",
        "### Books where per-deal skill is nearly enough",
        "",
        "With discovery free, per_deal_expert is within 5%% of the oracle on %s. On these books working the accounts in CRM order happens not to spend contested capacity on the wrong deal, so what remains is discovery: the same seller paying for its questions gets %s on them." % (
            ", ".join("`%s`" % c for c in close) or "no book",
            ", ".join(pct(share(by_case[c], "per_deal_expert")) for c in close) or "n/a"),
        "That is partly luck of the ordering, not an absence of traps: greedy_by_value with free discovery scores %s on the same books. With free discovery per_deal_expert reaches the full oracle profit on %s, and greedy_by_value on %s. With discovery paid for, per_deal_expert's best book is `%s` at %s." % (
            ", ".join(pct(share(by_case[c], "greedy_by_value_briefed")) for c in close) or "n/a",
            full("per_deal_expert_briefed"), full("greedy_by_value_briefed"), best_real["case_id"], pct(share(best_real, "per_deal_expert"))),
        "",
        "### The decision each seller missed, on six books",
        "",
    ]
    for case, seller, took, text in BOOK_NOTES:
        b = by_case.get(case)
        if b is None or not set(took) <= set(b["sellers"][seller]["sold_outside_oracle_plan"]):
            continue
        run = b["sellers"][seller]
        missed = ", ".join("%s %s (%s)" % (m["account_id"], m["name"], money(m["gross_profit_cents"])) for m in run["missed"])
        lines.append("- `%s`, %s: %s of best profit, deal win rate %s, price capture %s. %s Oracle deals missed: %s." % (
            case, LABELS[seller], pct(run["pct_of_best_profit"]), pct(run["deal_win_rate"] and 100 * run["deal_win_rate"]),
            pct(run["price_capture"] and 100 * run["price_capture"], 1), text, missed))
    if far:
        lines += ["", "Lowest books for per_deal_expert with free discovery: " + ", ".join("`%s` %s" % (b["case_id"], pct(share(b, "per_deal_expert_briefed"))) for b in far[:6]) + "."]
    lines += [
        "",
        "## Limitations",
        "",
        "- These are scripts, not models. They read buyers with regular expressions (`parsing.py`) that were tuned on these same %d books until they read almost every answer: plan %d of %d, quantity %d of %d, price within 1%% on %d of %d, signing window %d of %d. That tuning favours the baselines, which is the conservative direction for the claim above, but it says nothing about unseen books." % (
            len(books), audit["plan"]["correct"], audit["plan"]["of"], audit["quantity"]["correct"], audit["quantity"]["of"],
            audit["price"]["correct"], audit["price"]["of"], audit["signing_window"]["correct"], audit["signing_window"]["of"]),
        "- Budget answers in these books are near-exact (a per-unit figure or a percentage off list), so pricing well is easy here. Price capture near 99% for every careful seller is a property of the books, not evidence of negotiating skill. Capture below 100% is mostly a policy ceiling (list price or a contract cap) under what the buyer would have paid.",
        "- The discovery-free rows read the buyers' answers straight from the scenario file. No real seller gets that. They are a generous estimate of what per-deal skill alone can do, not a baseline to beat.",
        "- per_deal_expert is deliberately rigid: CRM order, full discovery, wait for each buyer in turn. A sensible human would interleave. greedy_by_value with free discovery is the fairer strong baseline, and it is the one that leaves the smaller gap.",
        "- greedy_by_value picks which accounts to discover from a crude deal-size guess off the CRM notes, and does all its discovery before selling, so with discovery paid for it loses early deadlines by construction.",
        "- Deal win rate counts an account as won if any quote to it was signed. A `pending` reply followed by a signed requote counts as a win.",
        "- Means are unweighted across %d books, which include paired variants of the same base book, so they are not %d independent samples." % (len(books), len(books)),
        "- Best revenue uses `solve(scenario, objective=\"revenue\")`. On 6 books the revenue-best plan differs from the profit-best plan, which is why the reference trace shows %s of best revenue." % pct(ref["pct_of_best_revenue"]),
    ]
    return lines


def main():
    report = build()
    with open(os.path.join(HERE, "gap_report.json"), "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)
        handle.write("\n")
    text = render(report)
    with open(os.path.join(HERE, "GAP_REPORT.md"), "w", encoding="utf-8") as handle:
        handle.write(text)
    print(text)


if __name__ == "__main__":
    main()
