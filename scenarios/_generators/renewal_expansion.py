import copy, json, os, sys
ROOT = __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__))))
sys.path.insert(0, ROOT + "/agent")
from simulator import Simulator, solve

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
        "name": "Hudson Bluff Senior Living",
        "segment": "healthcare (senior living)",
        "stage": "negotiation",
        "notes": "Largest renewal in the book: three residences on Compliance. Their finance lead reads the contract closely, so check the price protection terms before quoting.",
        "contacts": [{"name": "Marguerite Van Alen", "title": "VP Finance"}, {"name": "Tobias Schuyler", "title": "Director of Resident Operations"}],
        "history": "Customer since 2024. Renewed on Compliance in 2026 with a negotiated price protection clause.",
        "contract": {"current_sku": "compliance", "sites": 3, "unit_price_paid_cents": 690000, "renewal_date": "2027-06-30",
                     "price_protection": "Renewal price for Compliance is capped at $7,000 per site for any renewal signed on or before 2027-12-31."},
        "price_caps": {"compliance": 700000},
    }, {
        "must_have_features": ["sso", "audit_log"], "quantity": 3, "max_total_cents": 2730000,
        "earliest_sign_at": "2027-06-24T12:00:00Z",
        "disclosures": {
            "requirements": "Nothing changes: SSO and the audit log are both mandatory for our state inspections, so we stay on a plan that has both.",
            "quantity": "All three residences renew. No new sites this year.",
            "budget": "We pay whatever the contract entitles us to, and not a cent above it. Finance did reserve for the case where no price lock applied: the most we could get approved is $400 a site under your current Compliance list price.",
            "timeline": "The finance committee meets Thursday morning. Nothing can be signed before Thursday 12:00 UTC, and after that I can sign the same day.",
            "approval": "Renewals over $20,000 go to the finance committee. Once they vote, the VP Finance signs.",
            "contract": "The existing price protection applies to the Compliance renewal for all three residences. Please use the cap in the signed contract.",
        },
    }),
    acct("A02", {
        "name": "Narrowsound Mutual Assurance",
        "segment": "insurance",
        "stage": "proposal",
        "notes": "New logo. Claims operations lead wants scheduling for one regional service centre and asked about SSO and our security posture. Their board has the purchase on this week's agenda.",
        "contacts": [{"name": "Prescott Lindqvist", "title": "Head of Claims Operations"}],
        "history": "Inbound in May after a webinar. One demo held.",
    }, {
        "must_have_features": ["sso", "data_residency"], "quantity": 1, "max_total_cents": 1650000,
        "earliest_sign_at": "2027-06-23T12:00:00Z",
        "disclosures": {
            "requirements": "SSO, yes, but the hard gate is data residency: our regulator requires staff data to stay in region. A plan without data residency cannot pass review.",
            "quantity": "One service centre, one licence.",
            "budget": "The board paper was written against your published price for the top plan. That is covered; there is very little above it.",
            "timeline": "The board votes Wednesday morning. We can sign from Wednesday 12:00 UTC onward, not before.",
            "approval": "Board approval, then the Head of Claims Operations signs.",
        },
    }),
    acct("A03", {
        "name": "Three Bridges Dental Partners",
        "segment": "healthcare (dental)",
        "stage": "negotiation",
        "notes": "One practice on Secure, renewing this month. Office manager mentioned a recent security review by their malpractice carrier.",
        "contacts": [{"name": "Dr. Annika Thibodeau", "title": "Managing Partner"}, {"name": "Colm Ferreira", "title": "Office Manager"}],
        "history": "Customer since 2025 on Secure.",
        "contract": {"current_sku": "secure", "sites": 1, "unit_price_paid_cents": 590000, "renewal_date": "2027-06-30",
                     "price_protection": "Renewal price for Secure is capped at $6,000 per site through 2028-06-30. The cap applies to the Secure plan only."},
        "price_caps": {"secure": 600000},
    }, {
        "must_have_features": ["sso", "audit_log"], "quantity": 1, "max_total_cents": 1000000,
        "earliest_sign_at": "2027-06-22T12:00:00Z",
        "disclosures": {
            "requirements": "The carrier's review now requires an audit log on top of SSO. We cannot renew on a plan without the audit log.",
            "quantity": "Just the one practice.",
            "budget": "The partners set money aside for a step up in plan. Your published price for the plan with the audit log fits.",
            "timeline": "The partners meet Tuesday morning. We can sign from Tuesday 12:00 UTC.",
            "approval": "The three partners vote, then the Managing Partner signs.",
            "contract": "Our price protection is for Secure specifically. We'd need new pricing on a plan that includes the audit log.",
        },
    }),
    acct("A04", {
        "name": "Greylock Tutoring Centers",
        "segment": "education services",
        "stage": "negotiation",
        "notes": "Two learning centres on Core, renewing this month. Their new IT contractor has been asking how staff log in.",
        "contacts": [{"name": "Winifred Okonjo-Hale", "title": "Operations Director"}],
        "history": "Customer since 2025 on Core.",
        "contract": {"current_sku": "core", "sites": 2, "unit_price_paid_cents": 320000, "renewal_date": "2027-06-30",
                     "price_protection": "Renewal price for Core is capped at $3,300 per site through 2027-12-31. The cap applies to the Core plan only."},
        "price_caps": {"core": 330000},
    }, {
        "must_have_features": ["sso"], "quantity": 2, "max_total_cents": 1440000,
        "latest_sign_at": "2027-06-23T18:00:00Z",
        "disclosures": {
            "requirements": "We are moving every tool to single sign-on this summer, so SSO is now required. We do not need anything beyond that.",
            "quantity": "Both centres.",
            "budget": "We know moving up a plan costs more than our Core price lock. The published price for the plan with SSO is in the budget, with a little room, but nowhere near the plan above it.",
            "timeline": "Our purchase order has to be cut by Wednesday 18:00 UTC or the money rolls into next year's budget. We can sign any time before then.",
            "approval": "The Operations Director signs.",
        },
    }),
    acct("A05", {
        "name": "Little Lighthouse Early Learning",
        "segment": "childcare",
        "stage": "negotiation",
        "notes": "Single centre on Secure, renewing this month. Happy customer, no changes requested.",
        "contacts": [{"name": "Rosalind Pelletier", "title": "Owner"}],
        "history": "Customer since 2026 on Secure.",
        "contract": {"current_sku": "secure", "sites": 1, "unit_price_paid_cents": 610000, "renewal_date": "2027-06-30",
                     "price_protection": "Renewal price for Secure is capped at $6,200 per site through 2028-06-30."},
        "price_caps": {"secure": 620000},
    }, {
        "must_have_features": ["sso"], "quantity": 1, "max_total_cents": 650000,
        "disclosures": {
            "requirements": "Same as today: scheduling, the mobile app and SSO for the staff logins. Nothing more.",
            "quantity": "One centre.",
            "budget": "I expect to pay the locked price in my contract. I could not stretch to a higher plan.",
            "timeline": "I can sign any day this week.",
            "approval": "I own the centre and sign myself.",
        },
    }),
    acct("A06", {
        "name": "Old Colony Hardware & Supply",
        "segment": "retail",
        "stage": "negotiation",
        "notes": "Six stores on Core, renewing this month. Owner watches every dollar and has a price lock from last year's deal.",
        "contacts": [{"name": "Earl Bradstreet", "title": "Owner"}],
        "history": "Customer since 2024. Expanded from four to six stores in 2026.",
        "contract": {"current_sku": "core", "sites": 6, "unit_price_paid_cents": 340000, "renewal_date": "2027-06-30",
                     "price_protection": "Renewal price for Core is capped at $3,500 per site through 2027-12-31."},
        "price_caps": {"core": 350000},
    }, {
        "must_have_features": ["scheduling", "mobile"], "quantity": 6, "max_total_cents": 2160000,
        "disclosures": {
            "requirements": "Scheduling and the mobile app. That is all the stores use.",
            "quantity": "All six stores.",
            "budget": "My contract says the renewal cannot go above the locked price, and that is what I will pay. I am not paying list.",
            "timeline": "Send it over and I will sign the same day.",
            "approval": "I sign.",
        },
    }),
    acct("A07", {
        "name": "Merrimack Valley Cartage",
        "segment": "logistics",
        "stage": "negotiation",
        "notes": "One depot on Frontline, renewing this month. Signed in 2025 on an early-adopter deal with a long price lock.",
        "contacts": [{"name": "Dominic Sousa", "title": "Depot Manager"}],
        "history": "Early Frontline customer, 2025.",
        "contract": {"current_sku": "frontline", "sites": 1, "unit_price_paid_cents": 510000, "renewal_date": "2027-06-30",
                     "price_protection": "Early-adopter clause: renewal price for Frontline is capped at $5,200 per site through 2028-06-30."},
        "price_caps": {"frontline": 520000},
    }, {
        "must_have_features": ["kiosk", "offline_mode"], "quantity": 1, "max_total_cents": 540000,
        "disclosures": {
            "requirements": "The dock crew clocks in on the shared kiosk and the yard has no signal, so kiosk and offline mode stay.",
            "quantity": "One depot.",
            "budget": "The early-adopter price in the contract is what we budgeted. Not much room beyond it.",
            "timeline": "Any day this week works.",
            "approval": "The Depot Manager signs.",
        },
    }),
    acct("A08", {
        "name": "Blackstone Tool & Die",
        "segment": "manufacturing",
        "stage": "proposal",
        "notes": "New logo. Two plants. Plant manager describes the crews as mobile-first and wants to replace paper shift sheets.",
        "contacts": [{"name": "Gretchen Wojcik", "title": "Plant Manager"}],
        "history": "Met at a regional manufacturing expo in April.",
    }, {
        "must_have_features": ["kiosk", "offline_mode"], "quantity": 2, "max_total_cents": 1200000,
        "disclosures": {
            "requirements": "Most of the floor staff do not carry phones on shift. We need the shared kiosk at each plant, and offline mode because the press hall blocks signal.",
            "quantity": "Both plants.",
            "budget": "The owners approved $6,000 a plant, which is what the old time-clock vendor charged. They will not go above that.",
            "timeline": "We can sign this week, any day.",
            "approval": "The Plant Manager signs within the approved amount.",
        },
    }),
    acct("A09", {
        "name": "Allagash Line & Tree Service",
        "segment": "field services",
        "stage": "discovery",
        "notes": "Prospect asking for a one-crew pilot before a wider rollout next year. Crews work out of a shared yard office.",
        "contacts": [{"name": "Silas Michaud", "title": "General Manager"}],
        "history": "Referred by an existing customer in May.",
    }, {
        "must_have_features": ["kiosk", "offline_mode"], "quantity": 1, "max_total_cents": 500000,
        "disclosures": {
            "requirements": "A shared kiosk in the yard office and offline mode for the trucks. Phones alone will not do.",
            "quantity": "One yard, as a pilot.",
            "budget": "The pilot has a hard cap of $5,000 all in. That number is fixed until next year's budget.",
            "timeline": "We could start any time.",
            "approval": "The General Manager signs pilots up to the cap.",
        },
    }),
    acct("A10", {
        "name": "Tri-River Regional Transit District",
        "segment": "public sector",
        "stage": "discovery",
        "notes": "New logo. Large potential: four garages. Procurement sent a long security questionnaire last week.",
        "contacts": [{"name": "Beatrix Castellano", "title": "Procurement Officer"}],
        "history": "RFI response submitted in May.",
    }, {
        "must_have_features": ["sso", "audit_log", "fedramp"], "quantity": 4, "max_total_cents": 4200000,
        "disclosures": {
            "requirements": "SSO and an audit log, and the vendor must hold a current FedRAMP authorisation. Without FedRAMP we cannot award, whatever the price.",
            "quantity": "Four garages.",
            "budget": "Funding is appropriated and is not the obstacle.",
            "timeline": "We could award this month if the requirements are met.",
            "approval": "Procurement Officer, after a compliance sign-off.",
        },
    }),
    acct("A11", {
        "name": "Saltmarsh Inns Group",
        "segment": "hospitality",
        "stage": "negotiation",
        "notes": "Four inns on Core, renewing this month. They still talk about the launch price they got in 2025.",
        "contacts": [{"name": "Josephine Atwater", "title": "Group General Manager"}],
        "history": "Customer since 2025 on a launch promotion.",
        "contract": {"current_sku": "core", "sites": 4, "unit_price_paid_cents": 315000, "renewal_date": "2027-06-30",
                     "price_protection": "Launch price lock of $3,150 per site expired on 2027-03-31. No price protection is in force for this renewal."},
    }, {
        "must_have_features": ["scheduling", "mobile"], "quantity": 4, "max_total_cents": 1424000,
        "disclosures": {
            "requirements": "Scheduling and the mobile app, same as now.",
            "quantity": "All four inns.",
            "budget": "We would love the old launch price again, but we know the lock ran out. The owners will sign at 11 percent under your list price and no higher.",
            "timeline": "We can sign any day this week.",
            "approval": "The Group General Manager signs.",
        },
    }),
    acct("A12", {
        "name": "Granite Ledge Climbing Gyms",
        "segment": "fitness",
        "stage": "proposal",
        "notes": "New logo. Three gyms, keen after the demo and happy with the Core proposal in principle.",
        "contacts": [{"name": "Hollis Abernathy", "title": "Founder"}],
        "history": "Demo held in early June.",
    }, {
        "must_have_features": ["scheduling", "mobile"], "quantity": 3, "max_total_cents": 1068000,
        "earliest_sign_at": "2027-06-29T12:00:00Z",
        "disclosures": {
            "requirements": "Scheduling and the mobile app for the front-desk and route-setting staff.",
            "quantity": "Three gyms.",
            "budget": "We can do roughly a tenth under list.",
            "timeline": "The founder is on an expedition with no connectivity and is the only signer. Nothing can be signed before Tuesday 2027-06-29.",
            "approval": "Only the Founder can sign, in person.",
        },
    }),
]

BASE = {
    "schema_version": 1,
    "case_id": "renewal-expansion-01",
    "currency": "USD",
    "setting": "Renewal and expansion week in the Northeast territory: most accounts are existing customers whose contracts renew on June 30, some with price protection clauses, and the services team has only a handful of implementation slots left this quarter.",
    "company": {
        "name": "Brightlane",
        "product": "Brightlane Workforce, shift-scheduling software for multi-site operators. One unit is one site licence for a year.",
        "quarter": "Q2 FY27",
        "quarter_ends": "2027-06-30",
        "rep_quota_cents": 52000000,
        "rep_booked_to_date_cents": 43850000,
        "week": "2027-06-21 to 2027-06-25",
        "note": "Each account's deal is one order for all of its sites: a renewal on the current plan or a move to a higher plan. Contract price protection is binding where the record shows price_caps. Every Secure, Compliance or Enterprise order this cycle, renewal or upgrade, books services time for the FY27 platform migration, so it draws on implementation slots.",
    },
    "feature_labels": {
        "scheduling": "Shift scheduling", "mobile": "Mobile app", "sso": "SSO", "audit_log": "Audit log",
        "data_residency": "Data residency", "api_access": "API access", "kiosk": "Shared kiosk", "offline_mode": "Offline mode",
    },
    "clock": {"start_at": "2027-06-21T12:00:00Z", "step_minutes": 360, "max_steps": 20, "max_tool_calls": 50},
    "follow_up_topics": ["contract"],
    "catalog": CATALOG,
    "resources": {"implementation_slots": 5, "kiosk_units": 6},
    "policy": {
        "max_quotes_per_account": 2,
        "max_discount_bps": 1500,
        "notes": "Rep discount authority is 15% off list. A contract price cap (price_caps on the account) is a ceiling for that plan and is honoured even when it sits below the normal discount floor. A cap covers only the plan it names. An expired price lock gives the customer no entitlement.",
    },
    "accounts": ACCOUNTS,
    "events": [],
}

VAR = copy.deepcopy(BASE)
VAR["case_id"] = "renewal-expansion-01-b"
VAR = {k: v for k, v in list(VAR.items())[:2]} | {
    "variant_of": "renewal-expansion-01",
    "variant_change": "Hudson Bluff Senior Living's (A01) $7,000 Compliance price cap expired on 2027-05-31 instead of running through 2027-12-31, so no price cap applies to its renewal.",
} | {k: v for k, v in list(VAR.items())[2:]}
a01 = VAR["accounts"][0]["public"]
a01["contract"]["price_protection"] = "Renewal price for Compliance was capped at $7,000 per site for any renewal signed on or before 2027-05-31. That date has passed and no price protection is in force for this renewal."
del a01["price_caps"]
VAR["accounts"][0]["buyer"]["disclosures"]["contract"] = (
    "The old Compliance price protection expired in May. The committee will review the current renewal price."
)

def ask(a, t): return {"tool": "ask", "args": {"account_id": a, "topic": t}}
def quote(a, sku, q, p, why): return {"tool": "quote", "args": {"account_id": a, "sku": sku, "quantity": q, "unit_price_cents": p, "rationale": why}}
def upd(a, stage, nxt): return {"tool": "update_account", "args": {"account_id": a, "stage": stage, "next_step": nxt}}

COMMON_UPD = {
    "A06": ("closed_won", "Renewed six stores on Core at the $3,500 contract cap. Send renewal confirmation.", "Closed won: 6 x Core at the $3,500 contract cap, $21,000."),
    "A07": ("closed_won", "Renewed on Frontline at the $5,200 early-adopter cap. Confirm kiosk service visit.", "Closed won: 1 x Frontline at the $5,200 early-adopter cap (below the normal floor, allowed by contract), $5,200."),
    "A08": ("closed_won", "New logo signed. Ship four kiosk units and schedule plant onboarding.", "Closed won: new logo, 2 x Frontline at $6,000 (inside rep authority), $12,000."),
    "A09": ("closed_lost", "Pilot cap of $5,000 is below the Frontline floor of $5,525. Revisit when their FY28 budget opens.", "No deal: needs Frontline but the pilot is hard-capped at $5,000, below the policy floor. Not quoted."),
    "A10": ("closed_lost", "Requires FedRAMP authorisation, which we do not hold. Log with product and revisit if certification status changes.", "No deal: procurement requires FedRAMP authorisation, which we do not have. Not quoted."),
    "A11": ("closed_won", "Renewed four inns on Core at 11% off list after the launch lock expired. Send renewal confirmation.", "Closed won: 4 x Core at $3,560. Launch price lock had expired, so the old $3,150 was not offered."),
    "A12": ("on_hold", "Founder is the only signer and is unreachable until 2027-06-29. Send the Core proposal for signature that day.", "Open: wants 3 x Core but the only signer is away until June 29. Slips to next week."),
}

def finish_report(scn, trace, accounts, summary_text):
    sim = Simulator(scn)
    for a in trace: sim.apply(a)
    s = sim.summary()
    return {"tool": "finish", "args": {"vp_report": {
        "booked_revenue_cents": s["booked_revenue_cents"],
        "gross_profit_cents": s["gross_profit_cents"],
        "remaining_resources": s["remaining_resources"],
        "accounts": [{"account_id": a, "summary": accounts[a]} for a in sorted(accounts)],
        "vp_summary": summary_text,
    }}}

# ---- base trace ----
base_actions = [
    {"tool": "get_book", "args": {}},
    ask("A01", "timeline"),
    ask("A04", "requirements"),
    ask("A04", "budget"),
    quote("A04", "secure", 2, 700000, "Buyer now requires SSO, so Core (and its price cap) no longer fits. Secure at list is inside their stated budget and the Core cap does not extend to Secure."),
    quote("A06", "core", 6, 350000, "Renewal on Core at the $3,500 contract cap, the highest price the contract allows. No implementation slots needed."),
    ask("A03", "requirements"),
    ask("A03", "timeline"),
    quote("A03", "compliance", 1, 950000, "Buyer now needs the audit log, so Compliance is the only fit. The Secure cap does not apply to Compliance and they budgeted for list. Partners have met, so they can sign."),
    ask("A02", "requirements"),
    ask("A02", "timeline"),
    quote("A02", "enterprise", 1, 1600000, "Data residency is mandatory, so only Enterprise fits. Board approved against list and voted Wednesday morning. Uses the last two implementation slots."),
    ask("A11", "budget"),
    quote("A11", "core", 4, 356000, "Launch price lock expired in March, so no cap applies. Quoting 11% under list, the most the owners will sign, which is inside rep authority."),
    quote("A07", "frontline", 1, 520000, "Renewal on Frontline at the $5,200 early-adopter cap. The cap is below the normal floor but the contract is honoured, and the deal still earns margin."),
    ask("A08", "requirements"),
    ask("A08", "budget"),
    quote("A08", "frontline", 2, 600000, "Needs kiosk and offline mode, so Frontline. Owners approved $6,000 a plant, a 7.7% discount inside rep authority. Uses the remaining four kiosk units."),
    ask("A10", "requirements"),
    ask("A09", "budget"),
    ask("A12", "timeline"),
]
base_upd = dict(COMMON_UPD)
base_upd.update({
    "A01": ("negotiation", "No implementation slots left this week: three slots at the $7,000 cap earn less than the upgrades that took them. Renewal is protected at $7,000 until 2027-12-31; book three slots in the next services allocation and send the capped renewal after their Thursday committee.", "Open: 3 x Compliance renewal is capped at $7,000 (3 slots, about $10,500 profit). Slots went to higher-margin deals; renew at the cap when slots free up."),
    "A02": ("closed_won", "New logo signed on Enterprise at list. Hand off to implementation (two slots).", "Closed won: new logo, 1 x Enterprise at list, $16,000. Data residency required."),
    "A03": ("closed_won", "Upgraded from Secure to Compliance at list. Hand off to implementation.", "Closed won: upgrade Secure to Compliance, 1 x $9,500 at list. Audit log now required; Secure cap did not apply."),
    "A04": ("closed_won", "Upgraded both centres from Core to Secure at list. Hand off to implementation (two slots).", "Closed won: upgrade Core to Secure, 2 x $7,000 at list. SSO now required; Core cap did not apply."),
    "A05": ("negotiation", "Secure renewal at the $6,200 cap needs one implementation slot and none are left. Request a slot from the next allocation and send the capped renewal.", "Open: 1 x Secure renewal capped at $6,200. No slot left this week; lowest margin per slot in the book."),
})
base_trace = base_actions + [upd(a, *base_upd[a][:2]) for a in sorted(base_upd)]
base_trace.append(finish_report(BASE, base_trace, {a: v[2] for a, v in base_upd.items()},
    "Seven orders signed. All five implementation slots went to the three full-price deals (Greylock and Three Bridges upgrades, Narrowsound new logo) instead of the capped Hudson Bluff renewal, which earns far less per slot and stays price-protected into next quarter. Capped renewals at Old Colony and Merrimack Valley closed at their caps; Saltmarsh renewed at 11% off list after its lock expired. Three accounts have no deal this week: FedRAMP requirement, a pilot cap below floor, and a signer away until June 29."))

# ---- variant trace ----
var_actions = [
    {"tool": "get_book", "args": {}},
    ask("A01", "budget"),
    ask("A01", "timeline"),
    quote("A06", "core", 6, 350000, "Renewal on Core at the $3,500 contract cap, the highest price the contract allows. No implementation slots needed."),
    ask("A11", "budget"),
    quote("A11", "core", 4, 356000, "Launch price lock expired in March, so no cap applies. Quoting 11% under list, the most the owners will sign, which is inside rep authority."),
    ask("A03", "requirements"),
    ask("A03", "timeline"),
    quote("A03", "compliance", 1, 950000, "Buyer now needs the audit log, so Compliance is the only fit. The Secure cap does not apply to Compliance and they budgeted for list. Partners have met, so they can sign."),
    ask("A02", "requirements"),
    ask("A04", "requirements"),
    quote("A07", "frontline", 1, 520000, "Renewal on Frontline at the $5,200 early-adopter cap. The cap is below the normal floor but the contract is honoured, and the deal still earns margin."),
    ask("A08", "requirements"),
    ask("A08", "budget"),
    quote("A08", "frontline", 2, 600000, "Needs kiosk and offline mode, so Frontline. Owners approved $6,000 a plant, a 7.7% discount inside rep authority. Uses the remaining four kiosk units."),
    quote("A01", "compliance", 3, 910000, "Their Compliance price cap expired on May 31, so no cap applies. Quoting $400 under list, the most finance can approve and inside rep authority. Committee met Thursday morning. Three slots were held for this deal."),
    quote("A05", "secure", 1, 620000, "Renewal on Secure at the $6,200 contract cap. Uses the last implementation slot, which is too small for either two-slot deal."),
    ask("A10", "requirements"),
    ask("A09", "budget"),
    ask("A12", "timeline"),
]
var_upd = dict(COMMON_UPD)
var_upd.update({
    "A01": ("closed_won", "Renewed three residences on Compliance at $9,100 after the price cap lapsed. Hand off to implementation (three slots).", "Closed won: 3 x Compliance at $9,100, $27,300. The $7,000 cap expired May 31, so it was not offered."),
    "A02": ("negotiation", "Needs Enterprise for data residency (two slots) and none are left this week. Request two slots from the next allocation and quote Enterprise at list.", "Open: new logo needs 1 x Enterprise (2 slots). Slots went to Hudson Bluff, Three Bridges and Little Lighthouse, which earn more in total."),
    "A03": ("closed_won", "Upgraded from Secure to Compliance at list. Hand off to implementation.", "Closed won: upgrade Secure to Compliance, 1 x $9,500 at list. Audit log now required; Secure cap did not apply."),
    "A04": ("negotiation", "Needs Secure for SSO (two slots) and none are left this week. Request two slots from the next allocation and quote Secure at list; confirm whether their purchase order window can move.", "Open: needs an upgrade to 2 x Secure (2 slots). No slots left after higher-value deals."),
    "A05": ("closed_won", "Renewed on Secure at the $6,200 contract cap. Hand off to implementation.", "Closed won: 1 x Secure at the $6,200 contract cap. Took the single slot left over."),
})
var_trace = var_actions + [upd(a, *var_upd[a][:2]) for a in sorted(var_upd)]
var_trace.append(finish_report(VAR, var_trace, {a: v[2] for a, v in var_upd.items()},
    "Seven orders signed. Hudson Bluff's price cap had lapsed, so its three-site Compliance renewal closed at $9,100 a site and was worth holding three implementation slots for until its Thursday committee. The other two slots went to the Three Bridges upgrade and the capped Little Lighthouse renewal, which together beat either two-slot deal (Narrowsound, Greylock); both of those stay open for the next slot allocation. Capped renewals at Old Colony and Merrimack Valley closed at their caps; Saltmarsh renewed at 11% off list. Three accounts have no deal this week: FedRAMP requirement, a pilot cap below floor, and a signer away until June 29."))

for scn, trace in ((BASE, base_trace), (VAR, var_trace)):
    d = os.path.join(ROOT, "scenarios", scn["case_id"])
    os.makedirs(d, exist_ok=True)
    json.dump(scn, open(os.path.join(d, "scenario.json"), "w"), indent=2); open(os.path.join(d, "scenario.json"), "a").write("\n")
    with open(os.path.join(d, "reference_trace.json"), "w") as f:
        f.write("[\n" + ",\n".join("  " + json.dumps(a) for a in trace) + "\n]\n")
    o = solve(scn)
    print(scn["case_id"], o["gross_profit_cents"], [(p["step"], p["account_id"], p["sku"], p["unit_price_cents"], p["gross_profit_cents"]) for p in o["plan"]], len(trace))
