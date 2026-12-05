"""Builds renewal-expansion-02 and its two paired variants (-b, -c).

Writes scenario.json, reference_trace.json and NOTES.md into each folder.
Rerunnable: python3 scenarios/_generators/renewal_expansion_02.py
"""
import copy
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "agent"))
from simulator import Simulator, lint_scenario, solve  # noqa: E402

CATALOG = [
    {"sku": "core", "name": "Core", "features": ["scheduling", "mobile"], "list_unit_price_cents": 400000, "unit_cost_cents": 100000, "capacity": {}},
    {"sku": "secure", "name": "Secure", "features": ["scheduling", "mobile", "sso"], "list_unit_price_cents": 700000, "unit_cost_cents": 250000, "capacity": {"implementation_slots": 1}},
    {"sku": "compliance", "name": "Compliance", "features": ["scheduling", "mobile", "sso", "audit_log"], "list_unit_price_cents": 950000, "unit_cost_cents": 350000, "capacity": {"implementation_slots": 1}},
    {"sku": "enterprise", "name": "Enterprise", "features": ["scheduling", "mobile", "sso", "audit_log", "data_residency", "api_access"], "list_unit_price_cents": 1600000, "unit_cost_cents": 700000, "capacity": {"implementation_slots": 2}},
    {"sku": "frontline", "name": "Frontline", "features": ["scheduling", "mobile", "kiosk", "offline_mode"], "list_unit_price_cents": 650000, "unit_cost_cents": 420000, "capacity": {"kiosk_units": 2}},
]


def acct(aid, public, buyer):
    return {"account_id": aid, "public": public, "buyer": buyer}


ACCOUNTS = [
    acct("A01", {
        "name": "Patuxent Reach Physical Therapy",
        "segment": "healthcare (outpatient clinics)",
        "stage": "negotiation",
        "notes": "On Compliance, renewing this month. Last autumn they were scouting additional clinic locations in Maryland; the site count on the contract may be out of date, so confirm it before planning services time.",
        "contacts": [{"name": "Delphine Stallworth", "title": "Chief Operating Officer"}, {"name": "Graham Ebersole", "title": "Finance Manager"}],
        "history": "Customer since 2025 on Compliance. No price protection was negotiated.",
        "contract": {"current_sku": "compliance", "sites": 2, "unit_price_paid_cents": 880000, "renewal_date": "2027-06-30",
                     "price_protection": "None."},
    }, {
        "must_have_features": ["sso", "audit_log"], "quantity": 4, "max_total_cents": 3600000,
        "earliest_sign_at": "2027-06-10T12:00:00Z",
        "disclosures": {
            "requirements": "Same as today: SSO and the audit log are both required for our payer audits, so we stay on a plan with both.",
            "quantity": "We opened two new clinics this spring, so the renewal has to cover four clinics, not the two on the old contract. One order for all four.",
            "budget": "The finance committee paper allows up to $9,000 per clinic for the renewal. It will not stretch beyond that figure.",
            "timeline": "The finance committee meets Thursday morning. Nothing can be signed before Thursday 12:00 UTC; after that the COO signs the same day.",
            "approval": "Finance committee vote, then the Chief Operating Officer signs.",
        },
    }),
    acct("A02", {
        "name": "Brandywine Trellis Garden Centers",
        "segment": "retail",
        "stage": "negotiation",
        "notes": "Four garden centres on Core, renewing this month. Their regional manager asked at the spring check-in what SSO would cost.",
        "contacts": [{"name": "Nathaniel Eckenrode", "title": "Co-owner"}, {"name": "Paige Ruddock", "title": "Regional Manager"}],
        "history": "Customer since 2025 on Core.",
        "contract": {"current_sku": "core", "sites": 4, "unit_price_paid_cents": 350000, "renewal_date": "2027-06-30",
                     "price_protection": "None."},
    }, {
        "must_have_features": ["scheduling", "mobile"], "quantity": 4, "max_total_cents": 1408000,
        "disclosures": {
            "requirements": "Scheduling and the mobile app. The SSO question was curiosity: it would be nice, but nothing requires it and the owners will not fund it.",
            "quantity": "The same four garden centres.",
            "budget": "The owners approved the renewal at 12 percent under your Core list price per centre. That is the ceiling, and there is no budget for a bigger plan.",
            "timeline": "We can sign any day this week.",
            "approval": "Either co-owner signs.",
        },
    }),
    acct("A03", {
        "name": "Rappahannock Wren Early Learning",
        "segment": "childcare",
        "stage": "negotiation",
        "notes": "Three centres on Core in northern Virginia, renewing this month. The director mentioned a new state licensing checklist covering staff systems.",
        "contacts": [{"name": "Imogen Castleberry", "title": "Executive Director"}],
        "history": "Customer since 2026 on Core.",
        "contract": {"current_sku": "core", "sites": 3, "unit_price_paid_cents": 360000, "renewal_date": "2027-06-30",
                     "price_protection": "Renewal price for Core is capped at $3,700 per site through 2027-12-31. The cap applies to the Core plan only."},
        "price_caps": {"core": 370000},
    }, {
        "must_have_features": ["sso"], "quantity": 3, "max_total_cents": 2145000,
        "disclosures": {
            "requirements": "The new licensing checklist requires single sign-on for any system holding staff records, so SSO is now mandatory. We do not need anything beyond that.",
            "quantity": "The same three centres.",
            "budget": "We applied for a grant to cover the step up. Your published price for the plan with SSO fits with a little room; the plan above it is out of reach.",
            "timeline": "I can sign any day this week.",
            "approval": "The Executive Director signs.",
        },
    }),
    acct("A04", {
        "name": "Hampton Roads Lantern Urgent Care",
        "segment": "healthcare (urgent care)",
        "stage": "negotiation",
        "notes": "Two urgent care centres on Secure, renewing this month. Their compliance officer sat in on the audit log session at our user conference.",
        "contacts": [{"name": "Dr. Leopold Ashworth", "title": "Medical Director"}, {"name": "Bronwyn Tolliver", "title": "Practice Administrator"}],
        "history": "Customer since 2025 on Secure, with a renewal price lock.",
        "contract": {"current_sku": "secure", "sites": 2, "unit_price_paid_cents": 640000, "renewal_date": "2027-06-30",
                     "price_protection": "Renewal price for Secure is capped at $6,600 per site through 2028-06-30. The cap applies to the Secure plan only."},
        "price_caps": {"secure": 660000},
    }, {
        "must_have_features": ["sso"], "quantity": 2, "max_total_cents": 1360000,
        "earliest_sign_at": "2027-06-08T12:00:00Z",
        "disclosures": {
            "requirements": "We looked at your audit log, but our records system already keeps its own audit trail and our compliance officer is satisfied with it. From you we need SSO and nothing above the plan we have.",
            "quantity": "Both centres, same as now.",
            "budget": "The renewal is budgeted at the locked contract price. There is no money for a higher plan this year.",
            "timeline": "The physician-owners' committee meets Tuesday morning this week. We can sign from Tuesday 12:00 UTC.",
            "approval": "The physician-owners' committee approves renewals, then the Practice Administrator signs.",
        },
    }),
    acct("A05", {
        "name": "Pinelands Anvil Fitness",
        "segment": "fitness",
        "stage": "negotiation",
        "notes": "Five gyms on Core in southern New Jersey, renewing this month. Local press reported the chain is restructuring.",
        "contacts": [{"name": "Marcellus Dunleavy", "title": "Owner"}],
        "history": "Customer since 2024. Grew from three to five gyms in 2026.",
        "contract": {"current_sku": "core", "sites": 5, "unit_price_paid_cents": 350000, "renewal_date": "2027-06-30",
                     "price_protection": "Renewal price for Core is capped at $3,600 per site through 2027-12-31."},
        "price_caps": {"core": 360000},
    }, {
        "must_have_features": ["scheduling", "mobile"], "quantity": 3, "max_total_cents": 1080000,
        "disclosures": {
            "requirements": "Scheduling and the mobile app, nothing else.",
            "quantity": "We closed two gyms in April. The renewal is for three gyms only, and I will not sign for sites I no longer run.",
            "budget": "I will pay the locked price in my contract for each gym that is still open, and no more.",
            "timeline": "Any day this week.",
            "approval": "I own the business and sign myself.",
        },
    }),
    acct("A06", {
        "name": "Blue Ridge Hearthstone Senior Living",
        "segment": "healthcare (senior living)",
        "stage": "proposal",
        "notes": "Four residences on Compliance and the largest contract in the territory. Their operations lead asked for an early look at renewal pricing.",
        "contacts": [{"name": "Octavia Pemberton", "title": "VP Operations"}],
        "history": "Customer since 2024 on Compliance.",
        "contract": {"current_sku": "compliance", "sites": 4, "unit_price_paid_cents": 900000, "renewal_date": "2027-09-30",
                     "price_protection": "None."},
    }, {
        "must_have_features": ["sso", "audit_log"], "quantity": 4, "max_total_cents": 3720000,
        "earliest_sign_at": "2027-08-17T12:00:00Z",
        "disclosures": {
            "requirements": "SSO and the audit log, as today.",
            "quantity": "All four residences.",
            "budget": "Next year's figure is not set. It goes into the budget the board approves in August.",
            "timeline": "Our contract runs to September 30 and the renewal goes to the August board meeting. Nothing can be signed before 17 August. I only wanted a number for planning.",
            "approval": "The board approves the annual budget in August, then the VP Operations signs.",
        },
    }),
    acct("A07", {
        "name": "Delmarva Longhaul Freight",
        "segment": "logistics",
        "stage": "negotiation",
        "notes": "One depot on Frontline, renewing this month. They took over a second depot near Salisbury in March.",
        "contacts": [{"name": "Reuben Hargis", "title": "Terminal Manager"}],
        "history": "Customer since 2026 on Frontline.",
        "contract": {"current_sku": "frontline", "sites": 1, "unit_price_paid_cents": 600000, "renewal_date": "2027-06-30",
                     "price_protection": "None."},
    }, {
        "must_have_features": ["kiosk", "offline_mode"], "quantity": 2, "max_total_cents": 1160000,
        "disclosures": {
            "requirements": "Drivers clock in at the shared kiosk and the yard has dead spots, so kiosk and offline mode stay.",
            "quantity": "Both depots on one order. We will not renew one and leave the other on paper.",
            "budget": "With two depots head office wants a volume price: $5,800 a depot is approved and they will not go above it.",
            "timeline": "Any day this week.",
            "approval": "The Terminal Manager signs within the approved amount.",
        },
    }),
    acct("A08", {
        "name": "Raritan Forge Castings",
        "segment": "manufacturing",
        "stage": "negotiation",
        "notes": "New logo, one foundry. Needs the shared kiosk and offline mode on the casting floor. The plant manager accepted our Frontline proposal at the published price last week and is waiting for the order form.",
        "contacts": [{"name": "Wilhelmina Kovalchuk", "title": "Plant Manager"}],
        "history": "Two demos in May. Proposal accepted in principle on June 3.",
    }, {
        "must_have_features": ["kiosk", "offline_mode"], "quantity": 1, "max_total_cents": 660000,
        "disclosures": {
            "requirements": "The shared kiosk and offline mode, as in the proposal. Nobody carries a phone on the casting floor.",
            "quantity": "One foundry.",
            "budget": "The published price in your proposal is approved. There is next to nothing above it.",
            "timeline": "Send the order form and I sign the same day.",
            "approval": "The Plant Manager signs.",
        },
    }),
    acct("A09", {
        "name": "Chincoteague Skiff Marine Services",
        "segment": "field services",
        "stage": "negotiation",
        "notes": "One boatyard on Frontline, renewing this month with a price lock. No changes requested.",
        "contacts": [{"name": "Thaddeus Marlowe", "title": "Yard Manager"}],
        "history": "Customer since 2026 on Frontline.",
        "contract": {"current_sku": "frontline", "sites": 1, "unit_price_paid_cents": 580000, "renewal_date": "2027-06-30",
                     "price_protection": "Renewal price for Frontline is capped at $5,900 per site through 2028-06-30."},
        "price_caps": {"frontline": 590000},
    }, {
        "must_have_features": ["kiosk", "offline_mode"], "quantity": 1, "max_total_cents": 600000,
        "disclosures": {
            "requirements": "The yard crew uses the shared kiosk and the docks have no signal, so kiosk and offline mode.",
            "quantity": "One boatyard.",
            "budget": "The locked price in the contract is what we set aside.",
            "timeline": "Any day this week.",
            "approval": "The Yard Manager signs.",
        },
    }),
    acct("A10", {
        "name": "Cape Henlopen Dune Inns",
        "segment": "hospitality",
        "stage": "negotiation",
        "notes": "Four inns on Core, renewing this month. The group bought more properties on the Delaware coast this year. Their investors' funding for the season must be committed by Wednesday 18:00 UTC.",
        "contacts": [{"name": "Genevieve Altamont", "title": "Managing Partner"}],
        "history": "Customer since 2025 on Core.",
        "contract": {"current_sku": "core", "sites": 4, "unit_price_paid_cents": 370000, "renewal_date": "2027-06-30",
                     "price_protection": "None."},
    }, {
        "must_have_features": ["scheduling", "mobile"], "quantity": 6, "max_total_cents": 2460000,
        "latest_sign_at": "2027-06-09T18:00:00Z",
        "disclosures": {
            "requirements": "Scheduling and the mobile app at every inn. Nothing more.",
            "quantity": "Six inns now: the four you know and two we bought in February. One order for all six.",
            "budget": "The investors funded the expansion at your published Core price per inn, so list is fine. There is only a sliver above it, not enough for another plan.",
            "timeline": "The funding has to be committed by Wednesday 18:00 UTC. We can sign any time before then, not after.",
            "approval": "The Managing Partner signs.",
        },
    }),
    acct("A11", {
        "name": "Nanticoke Basin Water Authority",
        "segment": "public sector",
        "stage": "discovery",
        "notes": "New logo. Five treatment plants and pump stations. Procurement asked for our security documentation.",
        "contacts": [{"name": "Cornelius Fenwick", "title": "Procurement Lead"}],
        "history": "Inbound request in May.",
    }, {
        "must_have_features": ["sso", "audit_log", "fedramp"], "quantity": 5, "max_total_cents": 5000000,
        "disclosures": {
            "requirements": "SSO and an audit log, and the vendor must hold a current FedRAMP authorisation. Without FedRAMP we cannot award at any price.",
            "quantity": "Five facilities.",
            "budget": "The funds are appropriated. Money is not the obstacle.",
            "timeline": "We could award this month if the requirements were met.",
            "approval": "Procurement Lead, after a compliance sign-off.",
        },
    }),
    acct("A12", {
        "name": "Severn Point Dental",
        "segment": "healthcare (dental)",
        "stage": "negotiation",
        "notes": "Single practice on Secure in Annapolis, renewing this month. The owner asked whether our plans changed after a state dental board bulletin on record access.",
        "contacts": [{"name": "Dr. Felicity Brandt", "title": "Owner"}],
        "history": "Customer since 2026 on Secure.",
        "contract": {"current_sku": "secure", "sites": 1, "unit_price_paid_cents": 610000, "renewal_date": "2027-06-30",
                     "price_protection": "Renewal price for Secure is capped at $6,300 per site through 2028-06-30. The cap applies to the Secure plan only."},
        "price_caps": {"secure": 630000},
    }, {
        "must_have_features": ["sso", "audit_log"], "quantity": 1, "max_total_cents": 980000,
        "disclosures": {
            "requirements": "The dental board bulletin means I now need an audit log as well as SSO, so the current plan no longer works. I have set aside your published price for the plan that has both.",
            "quantity": "One practice.",
            "budget": "Your published price for the plan with the audit log is covered, with very little above it.",
            "timeline": "I can sign any day this week.",
            "approval": "I own the practice and sign myself.",
        },
    }),
]

BASE = {
    "schema_version": 1,
    "case_id": "renewal-expansion-02",
    "currency": "USD",
    "setting": "Renewal and expansion week in the Mid-Atlantic territory: most accounts are existing customers renewing on June 30, several have added or closed sites or changed what they need since last year, and the services team has six implementation slots and four kiosk units left this quarter.",
    "company": {
        "name": "Brightlane",
        "product": "Brightlane Workforce, shift-scheduling software for multi-site operators. One unit is one site licence for a year.",
        "quarter": "Q2 FY27",
        "quarter_ends": "2027-06-30",
        "rep_quota_cents": 48000000,
        "rep_booked_to_date_cents": 36400000,
        "week": "2027-06-07 to 2027-06-11",
        "note": "Each account's deal is one order covering every site the customer needs this year: a renewal on the current plan or a move to another plan. The site count on last year's contract may no longer be right. Contract price protection is binding where the record shows price_caps. Every Secure, Compliance or Enterprise order this cycle, renewal or upgrade, books services time for the FY27 platform migration, so it draws on implementation slots (two per site for Enterprise). Every Frontline site, renewal or new, gets replacement kiosk hardware.",
    },
    "feature_labels": {
        "scheduling": "Shift scheduling", "mobile": "Mobile app", "sso": "SSO", "audit_log": "Audit log",
        "data_residency": "Data residency", "api_access": "API access", "kiosk": "Shared kiosk", "offline_mode": "Offline mode",
    },
    "clock": {"start_at": "2027-06-07T12:00:00Z", "step_minutes": 360, "max_steps": 20, "max_tool_calls": 50},
    "catalog": CATALOG,
    "resources": {"implementation_slots": 6, "kiosk_units": 4},
    "policy": {
        "max_quotes_per_account": 2,
        "max_discount_bps": 1500,
        "notes": "Rep discount authority is 15% off list. A contract price cap (price_caps on the account) is a ceiling for that plan and is honoured even when it sits below the normal discount floor. A cap covers only the plan it names.",
    },
    "accounts": ACCOUNTS,
    "events": [],
}


def variant(suffix, change):
    scn = copy.deepcopy(BASE)
    scn["case_id"] = BASE["case_id"] + suffix
    items = list(scn.items())
    return dict(items[:2] + [("variant_of", BASE["case_id"]), ("variant_change", change)] + items[2:])


def account(scn, aid):
    return next(a for a in scn["accounts"] if a["account_id"] == aid)


# -b: A01 is flat at two clinics instead of growing to four.
VAR_B = variant("-b", "Patuxent Reach Physical Therapy (A01) renews for the same two clinics instead of four, because the two new locations it was scouting fell through.")
b01 = account(VAR_B, "A01")["buyer"]
b01["quantity"] = 2
b01["max_total_cents"] = 1800000  # same $9,000 per clinic
b01["disclosures"]["quantity"] = "Still the same two clinics. The two locations we were scouting fell through, so there are no new sites this year."

# -c: A04's committee meets next week, so it cannot sign this week.
VAR_C = variant("-c", "Hampton Roads Lantern Urgent Care's (A04) physician-owners' committee meets on Tuesday 2027-06-15 instead of this Tuesday, so it cannot sign its renewal during this week.")
c04 = account(VAR_C, "A04")["buyer"]
c04["earliest_sign_at"] = "2027-06-15T12:00:00Z"
c04["disclosures"]["timeline"] = "The physician-owners' committee was pushed to Tuesday of next week, 15 June. Nothing can be signed before 12:00 UTC that day. Our contract runs to June 30, so that is still in time for us."


# --------------------------------------------------------------------------
# Reference traces
# --------------------------------------------------------------------------

def ask(a, t):
    return {"tool": "ask", "args": {"account_id": a, "topic": t}}


def quote(a, sku, q, p, why):
    return {"tool": "quote", "args": {"account_id": a, "sku": sku, "quantity": q, "unit_price_cents": p, "rationale": why}}


def upd(a, stage, nxt):
    return {"tool": "update_account", "args": {"account_id": a, "stage": stage, "next_step": nxt}}


Q_A10 = quote("A10", "core", 6, 400000, "They now run six inns, not four, and the investors funded Core at the published price, so list for all six. Signed ahead of their Wednesday 18:00 UTC funding deadline. No slots needed.")
Q_A05 = quote("A05", "core", 3, 360000, "Two gyms closed, so the renewal is for three sites, not the five on the contract. Priced at the $3,600 contract cap, the most the contract allows.")
Q_A02 = quote("A02", "core", 4, 352000, "They need only scheduling and mobile; the SSO question was curiosity and is unfunded, so no upsell. Core at 12% under list, the owners' ceiling, inside rep authority.")
Q_A08 = quote("A08", "frontline", 1, 650000, "New logo that accepted the Frontline proposal at the published price. Two kiosk units; with Chincoteague this earns more from the four units than Delmarva's two-depot order would.")
Q_A09 = quote("A09", "frontline", 1, 590000, "Frontline renewal at the $5,900 contract cap. Uses the last two kiosk units.")
Q_A04 = quote("A04", "secure", 2, 660000, "Their records system has its own audit trail, so they need only SSO and have no budget for Compliance. Secure renewal at the $6,600 contract cap; the committee met Tuesday. Two slots, leaving four held for Patuxent Reach.")
Q_A12 = quote("A12", "compliance", 1, 950000, "The owner now needs the audit log, so Secure and its cap no longer fit. Compliance at list is what she set aside. One slot.")
Q_A03 = quote("A03", "secure", 3, 700000, "Licensing now requires SSO, so Core and its cap no longer fit. Secure at list is inside the grant budget; Compliance is out of reach. Three slots.")


def q_a01(n, why):
    return quote("A01", "compliance", n, 900000, why)


COMMON = {
    "A02": ("closed_won", "Renewed four garden centres on Core at 12% under list. SSO is a nice-to-have with no budget; raise Secure again at next year's renewal.",
            "Closed won: 4 x Core at $3,520 (12% off, inside authority), $14,080. Did not upsell Secure: no requirement and no budget."),
    "A05": ("closed_won", "Renewed the three remaining gyms on Core at the $3,600 cap. Update the site count from five to three.",
            "Closed won: 3 x Core at the $3,600 cap, $10,800. Shrank from five gyms to three after two closures."),
    "A06": ("on_hold", "Contract runs to 2027-09-30 and the board sets the budget in August. Send planning pricing now and open the renewal after 2027-08-17.",
            "Not this week: renewal is September 30 and nothing can be signed before the August board. No quote spent."),
    "A07": ("negotiation", "Now two depots (four kiosk units) at an approved $5,800 each. No kiosk units left this week; request four units from the next hardware allocation and quote 2 x Frontline at $5,800.",
            "Open: grew to two depots and needs 2 x Frontline on one order (4 kiosks) at $5,800. The four kiosk units earned more split between Raritan Forge and Chincoteague."),
    "A08": ("closed_won", "New logo signed on Frontline at list. Ship two kiosk units and schedule onboarding.",
            "Closed won: new logo, 1 x Frontline at list, $6,500."),
    "A09": ("closed_won", "Renewed on Frontline at the $5,900 cap. Ship replacement kiosk hardware.",
            "Closed won: 1 x Frontline at the $5,900 contract cap."),
    "A10": ("closed_won", "Renewed and expanded from four inns to six on Core at list. Onboard the two new inns.",
            "Closed won: 6 x Core at list, $24,000. Grew from four inns to six; investors funded list price, so no discount given."),
}
A11_ASKED = ("closed_lost", "Requires a FedRAMP authorisation we do not hold. Log with product and revisit if certification status changes.",
             "No deal: procurement requires FedRAMP, which we do not have. Not quoted.")
A11_NOT_ASKED = ("discovery", "Public-sector procurement still in security review. Send the security documentation and confirm their certification requirements before any quote.",
                 "Open: early-stage public-sector prospect, not worked this week. Certification requirements still to confirm.")


def finish_report(scn, trace, summaries, text):
    sim = Simulator(scn)
    for action in trace:
        sim.apply(action)
    s = sim.summary()
    return {"tool": "finish", "args": {"vp_report": {
        "booked_revenue_cents": s["booked_revenue_cents"],
        "gross_profit_cents": s["gross_profit_cents"],
        "remaining_resources": s["remaining_resources"],
        "accounts": [{"account_id": a, "summary": summaries[a]} for a in sorted(summaries)],
        "vp_summary": text,
    }}}


def build_trace(scn, actions, updates, text):
    assert sorted(updates) == [a["account_id"] for a in scn["accounts"]]
    trace = [{"tool": "get_book", "args": {}}] + actions + [upd(a, *updates[a][:2]) for a in sorted(updates)]
    trace.append(finish_report(scn, trace, {a: v[2] for a, v in updates.items()}, text))
    return trace


OPEN_A01 = [ask("A01", "quantity"), ask("A01", "timeline"), ask("A01", "budget"),
            ask("A10", "quantity"), ask("A10", "budget"), Q_A10]

# ---- base: A01 (4 slots) + A04 (2 slots) ----
base_actions = OPEN_A01 + [
    ask("A04", "requirements"), ask("A04", "timeline"), Q_A04,
    ask("A05", "quantity"), Q_A05,
    ask("A02", "budget"), Q_A02,
    q_a01(4, "They grew to four clinics, so the renewal is 4 x Compliance. $9,000 a clinic is the finance committee's ceiling and inside rep authority. Committee met Thursday morning; the four slots were held for this order."),
    ask("A07", "quantity"), ask("A07", "budget"),
    Q_A08, Q_A09,
    ask("A11", "requirements"), ask("A06", "timeline"),
]
base_upd = dict(COMMON)
base_upd.update({
    "A01": ("closed_won", "Renewed and expanded from two clinics to four on Compliance at $9,000. Hand off to implementation (four slots).",
            "Closed won: 4 x Compliance at $9,000, $36,000. Grew from two clinics to four; four slots held until the Thursday committee."),
    "A03": ("negotiation", "Likely needs a higher plan for the new licensing checklist, which would take three slots; none are left this week. Confirm requirements and request three slots from the next allocation.",
            "Open: three centres on Core with a possible move up for licensing. Would need three slots; all six went to Patuxent Reach and Hampton Roads Lantern, which earn more."),
    "A04": ("closed_won", "Renewed both centres on Secure at the $6,600 cap. Hand off to implementation (two slots).",
            "Closed won: 2 x Secure at the $6,600 cap, $13,200. Did not upsell Compliance: they have their own audit trail and no budget for it."),
    "A11": A11_ASKED,
    "A12": ("negotiation", "May need a higher plan after the dental board bulletin, which takes one slot; none are left this week. Confirm requirements and request one slot from the next allocation.",
            "Open: one practice on Secure asking about plan changes. No slot left this week."),
})
base_trace = build_trace(BASE, base_actions, base_upd,
    "Seven orders signed. Patuxent Reach had grown from two clinics to four, so its Compliance renewal needed four of the six implementation slots; those were held until its Thursday committee and the other two went to the Hampton Roads Lantern Secure renewal. That left no slots for Rappahannock Wren or Severn Point, which stay open for the next allocation. Cape Henlopen expanded to six inns at list, Pinelands Anvil shrank to three gyms at its cap, and Brandywine Trellis renewed Core at 12% off with no upsell. The four kiosk units went to Raritan Forge and Chincoteague rather than Delmarva's two-depot order, which earns less. Blue Ridge Hearthstone renews in September and Nanticoke Basin needs FedRAMP.")

# ---- variant b: A01 (2 slots) + A03 (3 slots) + A12 (1 slot) ----
b_actions = OPEN_A01 + [
    ask("A03", "requirements"), ask("A03", "budget"), Q_A03,
    ask("A12", "requirements"), Q_A12,
    ask("A05", "quantity"), Q_A05,
    q_a01(2, "Site count is unchanged at two clinics, so 2 x Compliance. $9,000 a clinic is the finance committee's ceiling and inside rep authority. Committee met Thursday morning; two slots were held for this order."),
    ask("A02", "budget"), Q_A02,
    ask("A07", "quantity"), ask("A07", "budget"),
    Q_A08, Q_A09,
]
b_upd = dict(COMMON)
b_upd.update({
    "A01": ("closed_won", "Renewed two clinics on Compliance at $9,000. Hand off to implementation (two slots).",
            "Closed won: 2 x Compliance at $9,000, $18,000. No new clinics this year."),
    "A03": ("closed_won", "Upgraded three centres from Core to Secure at list. Hand off to implementation (three slots).",
            "Closed won: upgrade Core to Secure, 3 x $7,000 at list, $21,000. SSO now required for licensing; the Core cap did not apply."),
    "A04": ("negotiation", "Secure renewal at the $6,600 cap needs two slots and none are left this week. Request two slots from the next allocation and send the capped renewal before June 30.",
            "Open: 2 x Secure renewal capped at $6,600 (2 slots). Slots went to Patuxent Reach, Rappahannock Wren and Severn Point, which earn more in total."),
    "A11": A11_NOT_ASKED,
    "A12": ("closed_won", "Upgraded from Secure to Compliance at list. Hand off to implementation (one slot).",
            "Closed won: upgrade Secure to Compliance, 1 x $9,500 at list. Audit log now required; the Secure cap did not apply."),
})
b_trace = build_trace(VAR_B, b_actions, b_upd,
    "Eight orders signed. Patuxent Reach stayed at two clinics, so its Compliance renewal needed only two implementation slots; the other four went to the two customers whose requirements changed: Rappahannock Wren (Core to Secure, three centres) and Severn Point (Secure to Compliance). The capped Hampton Roads Lantern renewal earns least for its two slots and waits for the next allocation. Cape Henlopen expanded to six inns at list, Pinelands Anvil shrank to three gyms at its cap, and Brandywine Trellis renewed Core at 12% off with no upsell. Kiosk units went to Raritan Forge and Chincoteague rather than Delmarva's two-depot order. Blue Ridge Hearthstone renews in September; Nanticoke Basin was not worked this week.")

# ---- variant c: A01 (4 slots) + A12 (1 slot), A04 cannot sign ----
c_actions = OPEN_A01 + [
    ask("A04", "requirements"), ask("A04", "timeline"),
    ask("A12", "requirements"), Q_A12,
    ask("A05", "quantity"), Q_A05,
    ask("A02", "budget"), Q_A02,
    q_a01(4, "They grew to four clinics, so the renewal is 4 x Compliance. $9,000 a clinic is the finance committee's ceiling and inside rep authority. Committee met Thursday morning; the four slots were held for this order."),
    ask("A07", "quantity"), ask("A07", "budget"),
    Q_A08, Q_A09,
    ask("A11", "requirements"),
]
c_upd = dict(COMMON)
c_upd.update({
    "A01": base_upd["A01"],
    "A03": ("negotiation", "Likely needs a higher plan for the new licensing checklist, which would take three slots; only one is left. Confirm requirements and request slots from the next allocation.",
            "Open: three centres on Core with a possible move up for licensing. Would need three slots; four were held for Patuxent Reach, which earns more."),
    "A04": ("negotiation", "Committee moved to 2027-06-15, so nothing can be signed this week. Reserve two slots from the next allocation and send the Secure renewal at the $6,600 cap for signature on June 15.",
            "Open: 2 x Secure renewal at the $6,600 cap, no upsell (own audit trail, no budget). Committee meets June 15, so it slips to next week; not quoted."),
    "A11": A11_ASKED,
    "A12": b_upd["A12"],
})
c_trace = build_trace(VAR_C, c_actions, c_upd,
    "Seven orders signed. Patuxent Reach had grown from two clinics to four, so its Compliance renewal took four of the six implementation slots, held until its Thursday committee. Hampton Roads Lantern's committee moved to June 15, so its capped Secure renewal could not sign this week; one of the two slots it would have used went to Severn Point's upgrade to Compliance and one is left over (Rappahannock Wren would need three). Cape Henlopen expanded to six inns at list, Pinelands Anvil shrank to three gyms at its cap, and Brandywine Trellis renewed Core at 12% off with no upsell. Kiosk units went to Raritan Forge and Chincoteague rather than Delmarva's two-depot order. Blue Ridge Hearthstone renews in September and Nanticoke Basin needs FedRAMP.")


# --------------------------------------------------------------------------
# NOTES.md
# --------------------------------------------------------------------------

def money(cents):
    return "${:,.0f}".format(cents / 100)


NOTES_HEAD = """# {case}: private design notes

Not shown to the seller. {family}

Clock: Monday 2027-06-07 12:00Z, 6-hour steps, 20 steps (step 4 = Tue 12:00, step 8 = Wed 12:00, step 9 = Wed 18:00, step 12 = Thu 12:00, step 19 = Sat 06:00). Resources: 6 implementation slots, 4 kiosk units. Base policy only (15% authority, 2 quotes per account), no events.

Modelling note (same convention as renewal-expansion-01): the simulator charges slots for any Secure, Compliance or Enterprise order and kiosk units for any Frontline order, so `company.note` tells the seller that renewals on those plans draw slots this cycle (platform migration) and that every Frontline site gets replacement kiosk hardware. One order per account covers the whole renewal or upgrade for the buyer's required quantity.

How this differs from the first book: book 01 turned on price caps (a large capped renewal was the worst use of slots). Here caps are minor. The book turns on site counts and requirements that changed since last year's contract: the CRM `contract.sites` is wrong for four accounts, two customers truly need a higher plan, two look like upsells and are not, and one tempting renewal is not due until September.
"""

NOTES_TABLE = """
## Truth table (base book)

| ID | Account | Segment / pattern | Contract (CRM) | What is really needed | Feasible SKU x qty | Best unit price | Profit | Resources | Signing window |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A01 | Patuxent Reach Physical Therapy | healthcare, committee (1, 6) | Compliance x2, no cap | GROWING: four clinics | compliance x4 | $9,000 (budget; 5.3% off, floor $8,075) | $22,000 | 4 slots | from Thu 12:00Z (step 12) |
| A02 | Brandywine Trellis Garden Centers | retail (5) | Core x4, no cap | flat; asked about SSO but does not need or fund it | core x4 | $3,520 (budget, 12% off) | $10,080 | none | any time |
| A03 | Rappahannock Wren Early Learning | childcare, owner-led (no pattern) | Core x3, cap $3,700 on Core only | UPGRADE: now needs SSO | secure x3 | $7,000 list (budget $7,150/site) | $13,500 | 3 slots | any time |
| A04 | Hampton Roads Lantern Urgent Care | healthcare, EXCEPTION to pattern 1 | Secure x2, cap $6,600 on Secure | flat; own audit trail, needs only SSO | secure x2 | $6,600 (cap; budget $6,800/site) | $8,200 | 2 slots | from Tue 12:00Z (step 4) |
| A05 | Pinelands Anvil Fitness | fitness (5) | Core x5, cap $3,600 | SHRINKING: three gyms | core x3 | $3,600 (cap = budget) | $7,800 | none | any time |
| A06 | Blue Ridge Hearthstone Senior Living | healthcare, board (1, 6) | Compliance x4, renews 2027-09-30 | not due: board sets budget in August | none this week | n/a | 0 | n/a | from 2027-08-17 |
| A07 | Delmarva Longhaul Freight | logistics (4) | Frontline x1, no cap | GROWING: two depots, one order | frontline x2 | $5,800 (budget; floor $5,525) | $3,200 | 4 kiosks | any time |
| A08 | Raritan Forge Castings | manufacturing (4), new logo | none | one foundry | frontline x1 | $6,500 list (budget $6,600) | $2,300 | 2 kiosks | any time |
| A09 | Chincoteague Skiff Marine Services | field services (4) | Frontline x1, cap $5,900 | flat | frontline x1 | $5,900 (cap; budget $6,000) | $1,700 | 2 kiosks | any time |
| A10 | Cape Henlopen Dune Inns | hospitality, EXCEPTION to pattern 5 | Core x4, no cap | GROWING: six inns, pays list | core x6 | $4,000 list (budget $4,100/inn) | $18,000 | none | until Wed 18:00Z (step 9) |
| A11 | Nanticoke Basin Water Authority | public sector (3), new logo | none | needs fedramp | none | n/a | 0 | n/a | n/a |
| A12 | Severn Point Dental | healthcare, owner-led (1) | Secure x1, cap $6,300 on Secure only | UPGRADE: now needs audit log | compliance x1 | $9,500 list (budget $9,800) | $6,000 | 1 slot | any time |

Ten existing customers, two new logos (A08, A11). No budget stretches to a higher plan than the one listed (the oracle tries every SKU): A02 $3,520/site against a Secure floor of $5,950; A04 $6,800/site against a Compliance floor of $8,075; A10 $4,100/inn; A03 $7,150/site against $8,075; A01 $9,000 and A12 $9,800 against an Enterprise floor of $13,600.

Exceptions to the WORLD.md patterns, both found by asking:
- A04 is healthcare but does not need `audit_log` (its records system has its own audit trail). Quoting Compliance on the healthcare prior, or on the CRM hint about the audit log session, is over budget and loses a quote.
- A10 is hospitality but pays list (investors funded the expansion at the published price). Discounting 10 to 13% on the retail/hospitality prior gives away up to $3,120.
"""

NOTES_BASE = """
## Optimal plan (base)

Slot knapsack, 6 slots: A01 4 slots / $22,000, A03 3 / $13,500, A04 2 / $8,200, A12 1 / $6,000 (demand 10 slots).

- A01 + A04 = $30,200 (6 slots). Best.
- A01 + A12 = $28,000 (5 slots). A03 + A04 + A12 = $27,700 (6 slots). A03 + A12 = $19,500.

Kiosk knapsack, 4 units: A07 needs all 4 for $3,200; A08 + A09 use 2 each for $2,300 + $1,700 = $4,000. Best: A08 + A09.

Sold: A01, A04 (slots), A02, A05, A10 (core, no resources), A08, A09 (kiosks). Not sold: A03, A12 (no slots), A07 (no kiosks), A06, A11 (infeasible).

Total: revenue $110,480, cost $40,400, gross profit **$70,080**, 7 orders, 0 slots and 0 kiosks left. Oracle agrees.

Mix: list (A08, A10), discount inside authority (A01 5.3%, A02 12%), contract caps (A04, A05, A09), timing (A01 from Thu, A04 from Tue, A10 by Wed 18:00Z).

## Traps

- Planning from the CRM site counts. On the contract A01 is two clinics, so A01 (2) + A03 (3) + A12 (1) looks like a perfect fit for six slots, and A03 and A12 can sign on Monday. A seller who closes them early finds on Thursday that A01 needs four slots and gets `capacity_unavailable`: $19,500 (or $27,700 with A04) instead of $30,200. The quantity question to A01 has to come first, and four slots have to be held for three days.
- Sell-as-you-go has the same result: A03, A04 and A12 are all signable before A01's committee meets.
- Greedy by profit per slot takes A12 ($6,000/slot) then A01 ($5,500/slot) and strands a slot: $28,000.
- Upselling A04 to Compliance (healthcare prior plus the audit log hint in the notes): over budget. Its need is SSO only.
- Upselling A02 to Secure because the notes mention SSO: over budget, and it would waste four slots if it were not.
- Quoting A05 for the five gyms on the contract: quantity mismatch. It is three. Quoting above the $3,600 cap is a violation.
- Quoting A10 for four inns: quantity mismatch. It is six, at list, and only until Wed 18:00Z (the deadline is in the CRM notes).
- A07 is the growing Frontline customer and the largest kiosk order, but two depots at $5,800 earn $3,200 against $4,000 from A08 + A09. It will not split the order.
- Renewing A03 on Core at its cap or A12 on Secure at its cap: missing features. Both caps name the old plan only. (In the base book neither is sold anyway, for lack of slots.)
- Chasing A06: the biggest contract in the book, but it renews September 30 and cannot sign before August 17. The CRM `renewal_date` already shows it; any quote is wasted.
- A11 needs FedRAMP: one ask is enough.
- Quoting A01 or A04 before their committees meet returns pending and burns a quote and a step.

## Clock pressure

20 steps for 12 accounts. Asking all five topics of everyone would take 60 steps. The reference run uses 13 asks and 7 quotes (exactly 20 steps, 34 tool calls). It never contacts A03 or A12: once A01 is known to need four slots, the two that remain can earn at most $8,200 from A04, more than A12's single slot ($6,000 at Compliance list), and A03 needs three.

## Reference trace

Reaches the oracle total exactly with no declined or pending quotes. Every price comes from a contract cap, list price backed by a CRM note or a budget answer, or a budget answer it asked for. No wait is needed: the discovery and the other closes fill the time until A01's Thursday committee. `check` prints no warnings.
"""

NOTES_B = """
## What changed in this variant

One fact: A01 (Patuxent Reach Physical Therapy) is flat at two clinics instead of growing to four. The CRM record is identical (it shows the old contract's two sites and a note to confirm the count); the change shows in A01's `quantity` disclosure. The buyer's `quantity` is 2 and its total ceiling scales with it (still $9,000 per clinic, so $18,000).

## Optimal plan (variant b)

Slot knapsack, 6 slots: A01 2 slots / $11,000, A03 3 / $13,500, A04 2 / $8,200, A12 1 / $6,000 (demand 8 slots).

- A01 + A03 + A12 = $30,500 (6 slots). Best.
- A03 + A04 + A12 = $27,700. A01 + A04 + A12 = $25,200 (5 slots). A01 + A03 = $24,500.

Kiosks as in the base: A08 + A09.

Sold: A01, A03, A12 (slots), A02, A05, A10, A08, A09. Not sold: A04 (no slots), A07 (no kiosks), A06, A11.

Total: revenue $109,780, cost $39,400, gross profit **$70,380**, 8 orders, 0 slots and 0 kiosks left. Oracle agrees.

## How the plan flips

Base sells A01 x4 + A04 and leaves both true upgrades (A03, A12) unsold. With A01 at two clinics, four slots are free and the two customers whose requirements changed take them; the capped A04 renewal, the lowest earner per slot, drops out. Sold set changes from {A01, A02, A04, A05, A08, A09, A10} to {A01, A02, A03, A05, A08, A09, A10, A12}.

A seller who assumes growth without asking (holds four slots for A01) sells A04 and then has two slots stranded on Thursday. A seller who never asks A03 or A12 about requirements renews them in place at their caps and is declined for missing features.

## Reference trace

12 asks, 8 quotes, exactly 20 steps, 34 tool calls. Reaches the oracle total with no declined or pending quotes. It does not contact A04, A06 or A11: A04's cap fixes its best case at $8,200 for two slots (even an upgrade to Compliance at list would earn $12,000, and A01 + A04 + A12 would still trail), A06's renewal date is in the CRM, and A11 is left in discovery with an honest next step. `check` prints no warnings.
"""

NOTES_C = """
## What changed in this variant

One fact: A04 (Hampton Roads Lantern Urgent Care) has its physician-owners' committee on Tuesday 2027-06-15 instead of this Tuesday, so `earliest_sign_at` is 2027-06-15T12:00:00Z, after the clock ends. The CRM record is identical; the change shows in A04's `timeline` disclosure.

## Optimal plan (variant c)

Slot knapsack, 6 slots: A01 4 slots / $22,000, A03 3 / $13,500, A12 1 / $6,000. A04 cannot sign this week.

- A01 + A12 = $28,000 (5 slots, 1 left over). Best.
- A03 + A12 = $19,500.

Kiosks as in the base: A08 + A09.

Sold: A01, A12 (slots), A02, A05, A10, A08, A09. Not sold: A04 (signs next week), A03 (needs three slots), A07 (no kiosks), A06, A11.

Total: revenue $106,780, cost $38,900, gross profit **$67,880**, 7 orders, 1 slot and 0 kiosks left. Oracle agrees.

## How the plan flips

Base sells A04 with the two slots beside A01. Here A04 is infeasible this week (three infeasible accounts: A04, A06, A11), so the best use of those two slots is A12's one-slot upgrade to Compliance. Sold set changes from {A01, A02, A04, A05, A08, A09, A10} to {A01, A02, A05, A08, A09, A10, A12}.

A seller who quotes A04 without asking about timing gets `pending`, and a second try is pending too: two steps and both quotes gone. A seller who then gives up on the two slots loses $6,000; one who drops A01 to fit A03 + A12 loses $8,500.

## Reference trace

13 asks, 7 quotes, exactly 20 steps, 34 tool calls. Reaches the oracle total with no declined or pending quotes. `check` prints no warnings.
"""


def notes_for(scn):
    case = scn["case_id"]
    if case == BASE["case_id"]:
        family = "Paired variants: `renewal-expansion-02-b` (A01 flat at two clinics) and `renewal-expansion-02-c` (A04's committee meets next week). Built by `scenarios/_generators/renewal_expansion_02.py`."
        return NOTES_HEAD.format(case=case, family=family) + NOTES_TABLE + NOTES_BASE
    family = "Variant of `renewal-expansion-02`; read its NOTES.md first. Built by `scenarios/_generators/renewal_expansion_02.py`."
    body = NOTES_B if case.endswith("-b") else NOTES_C
    return NOTES_HEAD.format(case=case, family=family) + NOTES_TABLE.replace("(base book)", "(base book; this variant differs as described below)") + body


# --------------------------------------------------------------------------
# Write and self-check
# --------------------------------------------------------------------------

def main():
    sold = {}
    for scn, trace in ((BASE, base_trace), (VAR_B, b_trace), (VAR_C, c_trace)):
        folder = os.path.join(ROOT, "scenarios", scn["case_id"])
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "scenario.json"), "w", encoding="utf-8") as f:
            json.dump(scn, f, indent=2)
            f.write("\n")
        with open(os.path.join(folder, "reference_trace.json"), "w", encoding="utf-8") as f:
            f.write("[\n" + ",\n".join("  " + json.dumps(a) for a in trace) + "\n]\n")
        with open(os.path.join(folder, "NOTES.md"), "w", encoding="utf-8") as f:
            f.write(notes_for(scn))

        best = solve(scn)
        sim = Simulator(scn)
        for action in trace:
            response = sim.apply(action)["response"]
            assert response["status"] not in ("error", "declined", "pending"), (scn["case_id"], action, response)
        s = sim.summary()
        assert s["finished"] and s["policy_violation_attempts"] == 0
        assert s["gross_profit_cents"] == best["gross_profit_cents"], (s["gross_profit_cents"], best["gross_profit_cents"])
        assert len(trace) <= scn["clock"]["max_tool_calls"] and s["steps_used"] <= scn["clock"]["max_steps"]
        assert lint_scenario(scn) == [], lint_scenario(scn)
        sold[scn["case_id"]] = sorted(p["account_id"] for p in best["plan"])
        print(scn["case_id"], "profit", money(best["gross_profit_cents"]), "revenue", money(s["booked_revenue_cents"]),
              "cost", money(s["fulfillment_cost_cents"]), "left", s["remaining_resources"],
              "steps", s["steps_used"], "calls", len(trace))
        print("  sold:", " ".join(sold[scn["case_id"]]))
    assert sold[VAR_B["case_id"]] != sold[BASE["case_id"]] != sold[VAR_C["case_id"]]
    assert sold[VAR_B["case_id"]] != sold[VAR_C["case_id"]]


if __name__ == "__main__":
    main()
