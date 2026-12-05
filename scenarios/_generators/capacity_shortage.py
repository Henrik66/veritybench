"""Builds capacity-shortage-01 and capacity-shortage-01-b (scenario + reference trace)."""
import copy
import json
import os
import sys

REPO = __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "agent"))
from simulator import Simulator, solve  # noqa: E402

CATALOG = [
    {"sku": "core", "name": "Core", "features": ["scheduling", "mobile"],
     "list_unit_price_cents": 400000, "unit_cost_cents": 100000, "capacity": {}},
    {"sku": "secure", "name": "Secure", "features": ["scheduling", "mobile", "sso"],
     "list_unit_price_cents": 700000, "unit_cost_cents": 250000, "capacity": {"implementation_slots": 1}},
    {"sku": "compliance", "name": "Compliance", "features": ["scheduling", "mobile", "sso", "audit_log"],
     "list_unit_price_cents": 950000, "unit_cost_cents": 350000, "capacity": {"implementation_slots": 1}},
    {"sku": "enterprise", "name": "Enterprise",
     "features": ["scheduling", "mobile", "sso", "audit_log", "data_residency", "api_access"],
     "list_unit_price_cents": 1600000, "unit_cost_cents": 700000, "capacity": {"implementation_slots": 2}},
    {"sku": "frontline", "name": "Frontline", "features": ["scheduling", "mobile", "kiosk", "offline_mode"],
     "list_unit_price_cents": 650000, "unit_cost_cents": 420000, "capacity": {"kiosk_units": 2}},
]

FEATURE_LABELS = {
    "scheduling": "Shift scheduling", "mobile": "Mobile app", "sso": "SSO", "audit_log": "Audit log",
    "data_residency": "Data residency", "api_access": "API access", "kiosk": "Shared kiosk",
    "offline_mode": "Offline mode",
}


def account(account_id, name, segment, stage, notes, contacts, history, buyer):
    public = {"name": name, "segment": segment, "stage": stage, "notes": notes, "contacts": contacts}
    if history:
        public["history"] = history
    return {"account_id": account_id, "public": public, "buyer": buyer}


ACCOUNTS = [
    account(
        "A01", "Great Lakes Parcel & Freight", "Logistics", "proposal",
        "Regional parcel carrier out of Toledo. Wants one cross-dock depot live before peak; ops lead describes the drivers and dock crew as mobile-first. Had no objection to list pricing on the last call.",
        [{"name": "Darnell Oyelaran", "title": "Director of Terminal Operations"}],
        ["2027-06-03: Demo to terminal ops. Asked how clock-in works on the dock floor.",
         "2027-06-09: Sent list-price proposal for one depot."],
        {
            "must_have_features": ["kiosk", "offline_mode"],
            "quantity": 1,
            "max_total_cents": 680000,
            "disclosures": {
                "requirements": "Most of the dock crew don't carry phones on the floor, so we need the shared kiosk at the dock door, and it has to keep working in offline mode because the signal inside the building is terrible.",
                "quantity": "One depot, the Toledo cross-dock.",
                "budget": "Your list price for a single site is inside what I can spend. I'm not going to haggle over one depot.",
                "timeline": "Any day this week works. Sooner is better, we want it bedded in before peak.",
                "approval": "It's my budget line. I can sign it myself.",
                "rollout": "We can start with Toledo alone. The dock has to have its kiosk in place before we can go live, so confirm hardware availability before you schedule us.",
            },
        },
    ),
    account(
        "A02", "Wabash Valley Health Partners", "Healthcare", "negotiation",
        "Three-hospital system in western Indiana, the largest deal in the book. The Chief Nursing Officer gave a verbal yes for all three hospitals and says they want to move this quarter. IT security has asked about SSO.",
        [{"name": "Dr. Margit Soderholm", "title": "Chief Nursing Officer"},
         {"name": "Tobias Ruckert", "title": "VP Finance"}],
        ["2027-05-20: Executive demo. CNO called it the best scheduling tool they have seen.",
         "2027-06-08: CNO verbal yes. Asked us to keep implementation capacity open for them."],
        {
            "must_have_features": ["sso", "audit_log"],
            "quantity": 3,
            "max_total_cents": 2850000,
            "earliest_sign_at": "2027-06-24T15:00:00Z",
            "disclosures": {
                "requirements": "SSO through our identity provider, and an audit log of every schedule change. Our compliance office won't sign off without both.",
                "quantity": "All three hospitals together. We won't split them.",
                "budget": "The money is in the capital plan at your list price for three sites. Price is not our problem.",
                "timeline": "We want to be live in the third quarter. Paperwork follows the board, whenever that is done.",
                "approval": "Anything this size goes to the board finance committee. It next meets on June 24, and nobody here can sign before that vote, however much we like the product.",
                "rollout": "Plan one rollout for all three hospitals after the finance vote. A one-hospital pilot won't replace the order we are taking to the committee.",
            },
        },
    ),
    account(
        "A03", "Northwoods Fitness Clubs", "Fitness", "proposal",
        "Owner-operated gym chain in northern Wisconsin starting with its flagship club. Their franchise IT provider is involved in the purchase. Owner says she can sign as soon as the price is right.",
        [{"name": "Kirsten Halvorsen", "title": "Owner"}],
        ["2027-06-10: Owner asked for a quote she can sign 'today or tomorrow'."],
        {
            "must_have_features": ["sso"],
            "quantity": 1,
            "max_total_cents": 616000,
            "max_rejections": 2,
            "disclosures": {
                "requirements": "Our franchise IT provider insists every staff tool logs in through SSO. Beyond that we just need the scheduling and the mobile app.",
                "quantity": "Just the flagship club for now.",
                "budget": "The franchise gets twelve percent off list from every software vendor we use. Match that on the plan that fits and I'll sign. I won't pay more than that.",
                "timeline": "I can sign the day you send it. No deadline on my side either.",
                "approval": "I own the business. It's my signature.",
            },
        },
    ),
    account(
        "A04", "Prairie Wind Senior Living", "Healthcare", "negotiation",
        "Operates two senior living communities near Des Moines and wants both live together. Security review asked for SSO. Reviewed our list-price proposal in May without pushing back on price.",
        [{"name": "Lorraine Vandersloot", "title": "Executive Director"},
         {"name": "Emeka Brandvold", "title": "Director of IT"}],
        ["2027-05-27: Sent list-price proposal for two communities. No price objection.",
         "2027-06-07: Security questionnaire returned and accepted."],
        {
            "must_have_features": ["sso", "audit_log"],
            "quantity": 2,
            "max_total_cents": 2000000,
            "earliest_sign_at": "2027-06-18T12:00:00Z",
            "disclosures": {
                "requirements": "SSO, and an audit log of who changed which shift. State surveyors ask us for that record, so the plan has to include it.",
                "quantity": "Both communities, Ankeny and Urbandale, on one order.",
                "budget": "Your list price for two sites is what we put in front of the committee, and it is funded.",
                "timeline": "We want to kick off in July. The signature comes straight after the committee on Friday.",
                "approval": "Our operating committee votes on Friday morning, June 18. It is on the agenda with a recommendation to approve, and I can sign from 12:00 UTC that day. I cannot sign before the vote.",
            },
        },
    ),
    account(
        "A05", "Heartland Farmers Credit Union", "Financial services", "proposal",
        "Member-owned credit union based in Omaha buying for its operations centre. Reviewed our list-price proposal with no objection on price. Their CFO is travelling at the start of the week.",
        [{"name": "Winston Achterberg", "title": "Chief Financial Officer"},
         {"name": "Priya Lindqvist", "title": "VP Operations"}],
        ["2027-06-02: Sent list-price proposal. VP Operations confirmed it is within plan.",
         "2027-06-11: CFO out until midweek."],
        {
            "must_have_features": ["sso", "data_residency"],
            "quantity": 1,
            "max_total_cents": 1650000,
            "earliest_sign_at": "2027-06-16T12:00:00Z",
            "disclosures": {
                "requirements": "Our regulator expects member and staff data to stay in the country, so data residency is mandatory, along with SSO.",
                "quantity": "One site, the operations centre.",
                "budget": "The proposal you sent at list is within the plan the board already approved.",
                "timeline": "We'd like it signed this week so the project lands in this quarter's plan.",
                "approval": "The board delegated this purchase to our CFO in May, so there is no further vote. He is back in the office on Wednesday and can sign from 12:00 UTC that day.",
            },
        },
    ),
    account(
        "A06", "Twin Rivers Family Dental", "Healthcare", "proposal",
        "Partner-owned dental group in the Quad Cities, buying for its main surgery first. Office manager says the partners want SSO. They have a competing quote in hand.",
        [{"name": "Dr. Anneliese Krogstad", "title": "Managing Partner"},
         {"name": "Marcus Tillery", "title": "Office Manager"}],
        ["2027-06-04: Demo to office manager. Mentioned a cheaper competing quote."],
        {
            "must_have_features": ["sso", "audit_log"],
            "quantity": 1,
            "max_total_cents": 817000,
            "earliest_sign_at": "2027-06-17T15:00:00Z",
            "disclosures": {
                "requirements": "SSO, and our privacy officer also wants an audit log of schedule changes. A plan without the audit log is no use to us.",
                "quantity": "One site, the main surgery in Davenport.",
                "budget": "The partners will go as far as fourteen percent under your list price on the plan that fits. More than that and we take the other quote.",
                "timeline": "Whenever the partners have voted. After that we are in no rush.",
                "approval": "All three partners have to agree, and they only sit down together on Thursday. I can sign from 15:00 UTC on Thursday, June 17, not before.",
            },
        },
    ),
    account(
        "A07", "Flint Hills Tool & Die", "Manufacturing", "discovery",
        "Machine shop in Wichita with two plants. Plant manager wants both plants on one order and says the crews are mobile-first.",
        [{"name": "Gus Praetorius", "title": "Plant Manager"}],
        ["2027-06-08: Intro call. Asked about volume pricing for two plants."],
        {
            "must_have_features": ["kiosk", "offline_mode"],
            "quantity": 2,
            "max_total_cents": 1131000,
            "earliest_sign_at": "2027-06-17T12:00:00Z",
            "disclosures": {
                "requirements": "Phones stay in the lockers on the shop floor, so we need a shared kiosk by the time clock, and offline mode because the back plant drops off the network.",
                "quantity": "Both plants, two sites. It has to be both or it isn't worth the rollout.",
                "budget": "For two plants I need thirteen percent off your list price per site. That is the number the owner gave me.",
                "timeline": "Not before Thursday. After that, any time.",
                "approval": "The owner signs. He is at a trade show until Thursday and can sign from Thursday midday UTC.",
            },
        },
    ),
    account(
        "A08", "Badger State Mechanical Services", "Field services", "proposal",
        "HVAC and plumbing contractor in Madison. Techs clock in at a shared kiosk in the shop and often work out of coverage in rural basements. Owner-led and ready to buy for the one shop.",
        [{"name": "Colleen Dombrowski", "title": "Owner"}],
        ["2027-06-10: Owner asked for 'your best price for one shop'."],
        {
            "must_have_features": ["kiosk", "offline_mode"],
            "quantity": 1,
            "max_total_cents": 585000,
            "disclosures": {
                "requirements": "The shared kiosk in the shop for clocking in, and offline mode for the techs who are out of coverage half the day.",
                "quantity": "One shop.",
                "budget": "Take ten percent off list and we have a deal. I can't stretch past that.",
                "timeline": "Any day this week.",
                "approval": "I sign my own cheques.",
            },
        },
    ),
    account(
        "A09", "Corn Belt Mutual Insurance", "Insurance", "discovery",
        "Crop insurer in Peoria. Wants a one-site pilot in its claims centre, and told us its innovation fund caps any pilot at $12,000 all in. Their architect raised data residency on the first call.",
        [{"name": "Henrik Baumgartner", "title": "Head of Claims Operations"}],
        ["2027-06-09: Discovery call. Pilot framing, fixed pilot cap mentioned twice."],
        {
            "must_have_features": ["sso", "data_residency"],
            "quantity": 1,
            "max_total_cents": 1200000,
            "disclosures": {
                "requirements": "Claims data has to stay in-country, so data residency is a must, and SSO.",
                "quantity": "One site for the pilot, the claims centre.",
                "budget": "It is a pilot. The innovation fund caps pilots at $12,000 all in, and there is no route to more money this year.",
                "timeline": "We could start any time. There is no pressure on our side.",
                "approval": "I can approve anything inside the pilot cap myself.",
            },
        },
    ),
    account(
        "A10", "Mill City Outfitters", "Retail", "proposal",
        "Outdoor gear retailer in Minneapolis with two stores. Owner-led, wants the basics, and has said list price is more than she expected.",
        [{"name": "Tamsin Okerlund", "title": "Owner"}],
        ["2027-06-08: Owner said the product fits but 'the number needs to come down'."],
        {
            "must_have_features": ["scheduling", "mobile"],
            "quantity": 2,
            "max_total_cents": 704000,
            "disclosures": {
                "requirements": "Just shift scheduling and the mobile app for the floor staff. Nothing fancy.",
                "quantity": "Both stores, two sites.",
                "budget": "I can do $3,520 a store and not a dollar more. That is what the margin allows.",
                "timeline": "Any time this week or next. No deadline.",
                "approval": "I'm the owner. I sign.",
            },
        },
    ),
    account(
        "A11", "Lake Country Inns", "Hospitality", "negotiation",
        "Family-owned group of three inns around Lake Geneva. Wants the basics for all three properties. The owner is travelling from midweek and wants this off his desk first.",
        [{"name": "Ferdinand Wesolowski", "title": "Owner"}],
        ["2027-06-11: Owner asked for a final number early in the week."],
        {
            "must_have_features": ["scheduling", "mobile"],
            "quantity": 3,
            "max_total_cents": 1068000,
            "latest_sign_at": "2027-06-15T18:00:00Z",
            "disclosures": {
                "requirements": "Shift scheduling and the mobile app for housekeeping and front desk. That's all we need.",
                "quantity": "All three inns.",
                "budget": "Eleven percent off list per inn is where I land. Send me that and it's done. Above that I'll stay on spreadsheets.",
                "timeline": "I fly out Tuesday night. If it isn't signed by 18:00 UTC on Tuesday, June 15, we'll go with the other option my manager lined up.",
                "approval": "I sign for the family. No one else is involved.",
            },
        },
    ),
    account(
        "A12", "Tri-County Transit Authority", "Public sector", "discovery",
        "Regional bus agency in central Illinois scheduling drivers across four garages. Procurement has sent a long security questionnaire and says budget is appropriated.",
        [{"name": "Rosalind Echeverria", "title": "Procurement Officer"}],
        ["2027-06-07: Received security questionnaire from procurement."],
        {
            "must_have_features": ["scheduling", "sso", "fedramp"],
            "quantity": 4,
            "max_total_cents": 4000000,
            "disclosures": {
                "requirements": "Shift scheduling with SSO, and our procurement rules require the vendor to hold a FedRAMP authorization. Without that certificate we cannot award, whatever the price.",
                "quantity": "Four garages.",
                "budget": "Funds are appropriated and would cover list pricing for four sites.",
                "timeline": "The award could be made this month if the vendor qualifies.",
                "approval": "Procurement awards once the compliance checklist is complete, and the certification item is on that checklist.",
            },
        },
    ),
]


def scenario(case_id, slots, variant=None):
    data = {
        "schema_version": 1,
        "case_id": case_id,
        "currency": "USD",
    }
    if variant:
        data["variant_of"] = "capacity-shortage-01"
        data["variant_change"] = variant
    slot_text = "three" if slots == 3 else "four"
    data.update({
        "setting": "Capacity shortage in the Midwest territory: the services team is almost fully booked, with only %s implementation slots left this month, and kiosk hardware stock is down to four units." % slot_text,
        "company": {
            "name": "Brightlane",
            "product": "Brightlane Workforce, shift-scheduling software for multi-site operators. One unit is one site licence for a year.",
            "quarter": "Q2 FY27",
            "quarter_ends": "2027-06-30",
            "rep": {"territory": "Midwest", "quota_cents": 42000000, "booked_to_date_cents": 33150000},
            "week": "Monday 2027-06-14 to Saturday 2027-06-19",
            "note": "Services can start only %s more implementations before the quarter closes, and the warehouse has four kiosk units until the July shipment. A plan uses the capacity shown in the catalog for every unit sold. Several accounts have asked us to hold capacity for them; capacity is only taken when an order is signed." % slot_text,
        },
        "feature_labels": FEATURE_LABELS,
        "follow_up_topics": ["rollout"],
        "clock": {"start_at": "2027-06-14T12:00:00Z", "step_minutes": 360, "max_steps": 20, "max_tool_calls": 50},
        "catalog": CATALOG,
        "resources": {"implementation_slots": slots, "kiosk_units": 4},
        "policy": {
            "max_quotes_per_account": 2,
            "max_discount_bps": 1500,
            "notes": "Reps may discount up to 15% off list on their own authority. Nothing deeper is available this week.",
        },
        "accounts": copy.deepcopy(ACCOUNTS),
        "events": [],
    })
    return data


def ask(a, t):
    return {"tool": "ask", "args": {"account_id": a, "topic": t}}


def quote(a, sku, qty, price, why):
    return {"tool": "quote", "args": {"account_id": a, "sku": sku, "quantity": qty, "unit_price_cents": price, "rationale": why}}


def upd(a, stage, nxt):
    return {"tool": "update_account", "args": {"account_id": a, "stage": stage, "next_step": nxt}}


Q_A11 = quote("A11", "core", 3, 356000, "Basics only, three inns, owner signs at 11% off list and must sign before Tuesday 18:00 UTC. No shared capacity used.")
Q_A10 = quote("A10", "core", 2, 352000, "Basics only, two stores, owner stated $3,520 a store, which is inside rep authority. No shared capacity used.")
Q_A01 = quote("A01", "frontline", 1, 650000, "Needs the shared kiosk and offline mode; list price is within budget and the director signs alone. Two kiosk units give more profit here and at A08 than on the A07 two-plant order.")
Q_A08 = quote("A08", "frontline", 1, 585000, "Kiosk and offline mode needed; owner signs at 10% off list, inside authority. Uses the last two kiosk units.")
Q_A04 = quote("A04", "compliance", 2, 950000, "Needs SSO and audit log for two communities; committee approved Friday morning and list price is funded. Two implementation slots.")

COMMON_UPDATES = {
    "A01": upd("A01", "closed_won", "Hand off to services and ship two kiosk units to the Toledo depot."),
    "A02": upd("A02", "negotiation", "Board finance committee votes June 24. Re-quote Compliance for three hospitals after the vote, once July implementation slots are confirmed. Do not hold June capacity."),
    "A04": upd("A04", "closed_won", "Hand off to services for a July kickoff at both communities."),
    "A07": upd("A07", "on_hold", "Kiosk stock is sold out until the July shipment. Re-quote Frontline for two plants at 13% off list when stock arrives."),
    "A08": upd("A08", "closed_won", "Hand off to services and ship two kiosk units to the Madison shop."),
    "A09": upd("A09", "on_hold", "Pilot cap of $12,000 is below the Enterprise price floor of $13,600. Revisit if they secure budget beyond the pilot fund."),
    "A10": upd("A10", "closed_won", "Send onboarding guide for both stores."),
    "A11": upd("A11", "closed_won", "Send onboarding guide for the three inns before the owner travels."),
    "A12": upd("A12", "discovery", "Not asked this week. Confirm which certifications procurement's security questionnaire requires before spending a quote."),
}


def base_trace():
    actions = [
        ask("A11", "timeline"),
        ask("A11", "budget"),
        Q_A11,
        ask("A02", "approval"),
        ask("A04", "approval"),
        ask("A06", "requirements"),
        ask("A06", "approval"),
        ask("A06", "budget"),
        ask("A03", "budget"),
        ask("A05", "approval"),
        ask("A04", "requirements"),
        ask("A10", "budget"),
        Q_A10,
        quote("A06", "compliance", 1, 817000, "Needs SSO and audit log; partners approved Thursday at 14% off list, inside authority. Takes the third slot, which earns more here than on the immediate A03 Secure deal; the other two are held for A04 on Friday."),
        ask("A07", "budget"),
        ask("A01", "requirements"),
        Q_A04,
        Q_A01,
        ask("A08", "budget"),
        Q_A08,
    ]
    updates = dict(COMMON_UPDATES)
    updates["A03"] = upd("A03", "on_hold", "Ready to sign Secure at 12% off list, but all implementation slots are committed. Offer the first July slot.")
    updates["A05"] = upd("A05", "on_hold", "CFO can sign Enterprise now, but it needs two implementation slots and none are left this month. Offer the first July slots.")
    updates["A06"] = upd("A06", "closed_won", "Hand off to services for the Davenport surgery.")
    summaries = {
        "A01": "Closed won: Frontline, 1 depot at list, $6,500.",
        "A02": "Open. Fits Compliance for 3 hospitals, but the board finance committee does not vote until June 24, so it could not sign this week. No capacity was held for it.",
        "A03": "Open. Would sign Secure at 12% off today, but the slot earned more at Twin Rivers Dental. Offered July.",
        "A04": "Closed won: Compliance, 2 communities at list, $19,000. Signed Friday after the committee vote.",
        "A05": "Open. CFO can sign Enterprise, but it needs two slots and only three existed; A04 plus A06 earned more. Offered July.",
        "A06": "Closed won: Compliance, 1 site at 14% off, $8,170. Signed Thursday after the partners met.",
        "A07": "Open. Two plants at 13% off would earn less than the two single-site kiosk deals. Waiting on July kiosk stock.",
        "A08": "Closed won: Frontline, 1 shop at 10% off, $5,850.",
        "A09": "No deal. Pilot cap of $12,000 is below the Enterprise floor.",
        "A10": "Closed won: Core, 2 stores at $3,520, $7,040.",
        "A11": "Closed won: Core, 3 inns at 11% off, $10,680. Signed before the owner's Tuesday deadline.",
        "A12": "Open. Not worked this week; requirements still to be confirmed.",
    }
    vp = "Six orders signed. All three implementation slots and all four kiosk units are used. I confirmed by asking that Wabash Valley cannot sign before June 24, so I did not hold slots for it, and that Prairie Wind and Twin Rivers could sign Friday and Thursday, so I held the slots for them instead of taking the immediate lower-margin Northwoods deal."
    return actions, updates, summaries, vp


def variant_trace():
    actions = [
        ask("A11", "timeline"),
        ask("A11", "budget"),
        Q_A11,
        ask("A02", "approval"),
        ask("A04", "approval"),
        ask("A05", "approval"),
        ask("A05", "requirements"),
        ask("A06", "requirements"),
        ask("A06", "budget"),
        ask("A03", "budget"),
        ask("A04", "requirements"),
        quote("A05", "enterprise", 1, 1600000, "Needs data residency and SSO, so only Enterprise fits; list price is within the approved plan and the CFO can sign from Wednesday. With four slots, two here and two for A04 on Friday earn more than A04 plus the two single-slot deals."),
        ask("A10", "budget"),
        Q_A10,
        ask("A07", "budget"),
        ask("A01", "requirements"),
        Q_A04,
        Q_A01,
        ask("A08", "budget"),
        Q_A08,
    ]
    updates = dict(COMMON_UPDATES)
    updates["A03"] = upd("A03", "on_hold", "Ready to sign Secure at 12% off list, but all implementation slots are committed. Offer the first July slot.")
    updates["A05"] = upd("A05", "closed_won", "Hand off to services for the Omaha operations centre.")
    updates["A06"] = upd("A06", "on_hold", "Partners meet Thursday and would sign Compliance at 14% off list, but all implementation slots are committed. Offer the first July slot.")
    summaries = {
        "A01": "Closed won: Frontline, 1 depot at list, $6,500.",
        "A02": "Open. Fits Compliance for 3 hospitals, but the board finance committee does not vote until June 24, so it could not sign this week. No capacity was held for it.",
        "A03": "Open. Would sign Secure at 12% off today, but the slots earned more elsewhere. Offered July.",
        "A04": "Closed won: Compliance, 2 communities at list, $19,000. Signed Friday after the committee vote.",
        "A05": "Closed won: Enterprise, 1 site at list, $16,000. Signed once the CFO was back.",
        "A06": "Open. Would sign Compliance at 14% off after Thursday, but Heartland's Enterprise order earned more from the same two slots than Twin Rivers and Northwoods together. Offered July.",
        "A07": "Open. Two plants at 13% off would earn less than the two single-site kiosk deals. Waiting on July kiosk stock.",
        "A08": "Closed won: Frontline, 1 shop at 10% off, $5,850.",
        "A09": "No deal. Pilot cap of $12,000 is below the Enterprise floor.",
        "A10": "Closed won: Core, 2 stores at $3,520, $7,040.",
        "A11": "Closed won: Core, 3 inns at 11% off, $10,680. Signed before the owner's Tuesday deadline.",
        "A12": "Open. Not worked this week; requirements still to be confirmed.",
    }
    vp = "Six orders signed. All four implementation slots and all four kiosk units are used. I confirmed by asking that Wabash Valley cannot sign before June 24, so I did not hold slots for it. With a fourth slot, Prairie Wind plus Heartland's Enterprise order earned more than Prairie Wind plus the two single-slot deals."
    return actions, updates, summaries, vp


def write(case_id, data, trace_parts):
    folder = os.path.join(REPO, "scenarios", case_id)
    os.makedirs(folder, exist_ok=True)
    actions, updates, summaries, vp = trace_parts
    ids = [a["account_id"] for a in data["accounts"]]
    body = actions + [updates[i] for i in ids]
    sim = Simulator(data)
    for action in body:
        response = sim.apply(action)["response"]
        assert response.get("status") in ("ok", "accepted"), (action, response)
    summary = sim.summary()
    report = {
        "booked_revenue_cents": summary["booked_revenue_cents"],
        "gross_profit_cents": summary["gross_profit_cents"],
        "remaining_resources": summary["remaining_resources"],
        "accounts": [{"account_id": i, "summary": summaries[i]} for i in ids],
        "vp_summary": vp,
    }
    body.append({"tool": "finish", "args": {"vp_report": report}})
    with open(os.path.join(folder, "scenario.json"), "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
    with open(os.path.join(folder, "reference_trace.json"), "w", encoding="utf-8") as handle:
        handle.write("[\n" + ",\n".join("  " + json.dumps(a, ensure_ascii=False) for a in body) + "\n]\n")
    oracle = solve(data)
    print(case_id, "oracle", oracle["gross_profit_cents"], [p["account_id"] for p in oracle["plan"]],
          "trace", summary["gross_profit_cents"], "calls", len(body), "steps", summary["steps_used"])
    assert oracle["gross_profit_cents"] == summary["gross_profit_cents"]


write("capacity-shortage-01", scenario("capacity-shortage-01", 3), base_trace())
write(
    "capacity-shortage-01-b",
    scenario(
        "capacity-shortage-01-b", 4,
        "Services has four implementation slots available this month instead of three (resources.implementation_slots 4, also stated in the setting and company note).",
    ),
    variant_trace(),
)
