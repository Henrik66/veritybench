"""Generates scenarios/midweek-change-02, -02-b and -02-c.

Writes scenario.json, reference_trace.json and NOTES.md for each folder.
Rerunnable: python3 scenarios/_generators/midweek_change_02.py
"""
import copy
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "agent"))
from simulator import Simulator, lint_scenario, solve  # noqa: E402

BASE_ID = "midweek-change-02"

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


def acct(aid, name, segment, stage, notes, contacts, history, buyer):
    public = {"name": name, "segment": segment, "stage": stage, "notes": notes, "contacts": contacts}
    if history:
        public["history"] = history
    return {"account_id": aid, "public": public, "buyer": buyer}


A02_DISCLOSURES = {
    "requirements": "Our state filings require policyholder data to stay in region, so data residency is the gate. SSO and the audit log come with that plan, as I understand it.",
    "quantity": "Two offices: the home office and the claims centre.",
    "budget": "We planned for your list price on both offices. Not a dollar more than that.",
    "timeline": "The vendor committee meets Thursday at 11 am Eastern. I can sign from 1 pm Eastern Thursday (17:00 UTC), not before.",
    "approval": "The vendor committee approves, then I sign as vice president of operations.",
}
A02_DISCLOSURES_CUT = dict(
    A02_DISCLOSURES,
    budget="Finance took an eighth off every new-vendor line this week. What I had was your list price for both offices; the total I can spend is now one eighth lower, and that is a hard number.",
    approval="The vendor committee approves on Thursday, then I sign as vice president of operations. Finance's new limit applies to whatever they approve.",
)

ACCOUNTS = [
    acct("A01", "Laurel Fork Senior Living", "healthcare", "proposal",
         "Operator of two assisted-living communities. Returned our security review questionnaire in May. Finance has cleared the purchase and a governance committee gives the final yes this week.",
         [{"name": "Verna Ratliff", "title": "Executive Director"}, {"name": "Virgil Stamper", "title": "Finance Manager"}],
         "Proposal sent June 10.",
         {"must_have_features": ["sso", "audit_log"], "quantity": 2, "max_total_cents": 1900000,
          "earliest_sign_at": "2027-06-23T17:00:00Z",
          "disclosures": {
              "requirements": "State surveyors ask who changed which shift, so we need the audit log. SSO is our IT standard.",
              "quantity": "Two communities, one licence each.",
              "budget": "Finance approved the per-community price on your proposal for the plan with the audit log. That is the number; there is nothing above it.",
              "timeline": "The governance committee meets Wednesday at 10 am Eastern. I can sign from 1 pm Eastern Wednesday (17:00 UTC).",
              "approval": "The governance committee approves Wednesday morning, then I sign as executive director."}}),
    acct("A02", "Clinch Valley Mutual Insurance", "insurance", "proposal",
         "Regional mutual insurer with a home office and a claims centre. Scope agreed in May. A vendor committee signs off on new systems; their regulator has rules on where policyholder data is kept.",
         [{"name": "Darlene Mullins", "title": "Vice President of Operations"}],
         "Two calls in May. Verbal yes on scope for both offices.",
         {"must_have_features": ["data_residency"], "quantity": 2, "max_total_cents": 3200000,
          "earliest_sign_at": "2027-06-24T17:00:00Z",
          "disclosures": copy.deepcopy(A02_DISCLOSURES)}),
    acct("A03", "Tug Fork Miners Credit Union", "financial services", "negotiation",
         "Member-owned credit union with one operations centre. Budgeted at list in their FY27 plan. The board takes up the vendor vote at its Tuesday session.",
         [{"name": "Delbert Blankenship", "title": "Chief Operating Officer"}],
         "Security questionnaire completed May 27.",
         {"must_have_features": ["data_residency", "sso", "audit_log"], "quantity": 1, "max_total_cents": 1600000,
          "earliest_sign_at": "2027-06-22T20:00:00Z",
          "disclosures": {
              "requirements": "Examiners expect member data to stay in region, so data residency is required, along with SSO and an audit log.",
              "quantity": "One licence, for the operations centre.",
              "budget": "Your list price is in our plan. No discount needed, and nothing over it.",
              "timeline": "The board votes Tuesday afternoon. I can sign from 4 pm Eastern Tuesday (20:00 UTC).",
              "approval": "The board votes, then I sign as chief operating officer."}}),
    acct("A04", "Hollow Creek Family Medicine", "healthcare", "discovery",
         "Physician-owned practice with two clinics. Their IT contractor sent a security review form. The owner decides alone and has asked what a second-clinic price would look like.",
         [{"name": "Dr. Loretta Hensley", "title": "Owner"}],
         None,
         {"must_have_features": ["scheduling", "mobile", "sso"], "quantity": 2, "max_total_cents": 1260000,
          "disclosures": {
              "requirements": "SSO is the one thing the security review insists on. We already keep change records in the tool our records vendor supplies, so I am not paying for a second audit trail. Shift scheduling and the mobile app otherwise.",
              "quantity": "Two clinics.",
              "budget": "For the plan that adds SSO, I can do about a tenth under your list price per clinic. I looked at your higher plans and they are far outside what two small clinics can spend.",
              "timeline": "Any day this week. I sign between patients.",
              "approval": "I own the practice. I sign."}}),
    acct("A05", "Big Sandy Freight", "logistics", "on_hold",
         "Regional carrier with three river-terminal depots. Liked the product in May but passed on price, saying the most they could do was about $5,400 a depot. Dock crews share devices and lose signal in the yards.",
         [{"name": "Clay Justice", "title": "Terminal Manager"}],
         "Proposal sent May 18 at list. Declined on price May 25.",
         {"must_have_features": ["kiosk", "offline_mode"], "quantity": 3, "max_total_cents": 1620000,
          "disclosures": {
              "requirements": "Each depot needs a shared kiosk at the dock door, and it has to keep working in offline mode when the yard signal drops.",
              "quantity": "Three depots, three licences. All three or none.",
              "budget": "Same as I told you in May: $5,400 a depot is the ceiling. It has not moved.",
              "timeline": "If the number works I can sign the same day.",
              "approval": "I sign for terminal systems myself."}}),
    acct("A06", "Cranberry Ridge Hardwoods", "manufacturing", "proposal",
         "Flooring manufacturer with two mills. Wants something mobile-first for the crews; wifi on the mill floor is unreliable. The plant manager is at an off-site safety audit until Thursday morning.",
         [{"name": "Lonnie Sizemore", "title": "Plant Manager"}],
         "Demo given June 8. Asked for a two-mill proposal.",
         {"must_have_features": ["kiosk", "offline_mode"], "quantity": 2, "max_total_cents": 1300000,
          "earliest_sign_at": "2027-06-24T14:00:00Z",
          "disclosures": {
              "requirements": "Crews do not carry phones on the mill floor. We need a shared kiosk at each mill entrance, and offline mode for when the wifi drops.",
              "quantity": "Two mills.",
              "budget": "I have room for the $6,500 a mill on your price sheet. I will pay whatever your sheet says on the day, up to that.",
              "timeline": "I am at the safety audit until Thursday. I can sign from 10 am Eastern Thursday (14:00 UTC).",
              "approval": "I sign purchase orders for the mills myself."}}),
    acct("A07", "New River Line Clearing", "field services", "discovery",
         "Utility vegetation contractor with two crew yards. Wants to run a pilot before a wider rollout. Crews work ridgelines with no signal.",
         [{"name": "Tammy Burchett", "title": "Operations Coordinator"}],
         None,
         {"must_have_features": ["kiosk", "offline_mode"], "quantity": 2, "max_total_cents": 900000,
          "disclosures": {
              "requirements": "Crews clock in on a shared kiosk at the yard, and schedules have to work in offline mode up on the ridges.",
              "quantity": "Two yards for the pilot.",
              "budget": "The pilot is capped at $9,000 all in for both yards. That cap is written into the approval and nobody here can change it.",
              "timeline": "We could start any time.",
              "approval": "I can sign anything inside the pilot cap."}}),
    acct("A08", "Pawpaw Mercantile", "retail", "negotiation",
         "General store chain with three locations, owner-run. Uses a whiteboard and group texts today. Asked about a discount on the first call.",
         [{"name": "Opal Whitaker", "title": "Owner"}],
         None,
         {"must_have_features": ["scheduling", "mobile"], "quantity": 3, "max_total_cents": 1056000,
          "disclosures": {
              "requirements": "Shift scheduling and the mobile app. That is all we would use.",
              "quantity": "Three stores.",
              "budget": "Take about 12% off your list price and I can say yes. At full price I cannot.",
              "timeline": "Any day this week.",
              "approval": "It is my business. I sign."}}),
    acct("A09", "Balsam Gap Lodge & Cabins", "hospitality", "proposal",
         "Mountain lodge and a cabin property under one owner. Summer season staffing is the pain. Has not raised price in any conversation.",
         [{"name": "Hobart Presnell", "title": "Owner"}],
         "Proposal sent June 14.",
         {"must_have_features": ["scheduling", "mobile"], "quantity": 2, "max_total_cents": 800000,
          "disclosures": {
              "requirements": "Shift scheduling and the mobile app for housekeeping and the front desk.",
              "quantity": "Two properties.",
              "budget": "The price on your proposal is fine. I would rather get it running before July than haggle.",
              "timeline": "I can sign as soon as you send it.",
              "approval": "Just me."}}),
    acct("A10", "Gauley Strength & Conditioning", "fitness", "negotiation",
         "Two gyms, owner-run. Has compared us with a cheaper tool. The owner leaves for a coaching clinic Tuesday evening and wants this settled before then.",
         [{"name": "Mason Fugate", "title": "Owner"}],
         None,
         {"must_have_features": ["scheduling", "mobile"], "quantity": 2, "max_total_cents": 720000,
          "latest_sign_at": "2027-06-22T22:00:00Z",
          "disclosures": {
              "requirements": "Shift scheduling and a mobile app. Nothing fancy.",
              "quantity": "Two gyms.",
              "budget": "Knock a tenth off your list price and I will sign. At full price I stay with the spreadsheet.",
              "timeline": "I leave Tuesday evening. It has to be signed by 6 pm Eastern Tuesday (22:00 UTC) or it waits until July.",
              "approval": "I own both gyms."}}),
    acct("A11", "Elk Knob County Emergency Services", "public sector", "discovery",
         "County agency with four stations. The procurement officer requested our security documentation package. Funds are appropriated for this fiscal year.",
         [{"name": "Ruth Ann Pennington", "title": "Procurement Officer"}],
         None,
         {"must_have_features": ["sso", "fedramp"], "quantity": 4, "max_total_cents": 4000000,
          "disclosures": {
              "requirements": "County policy requires any cloud vendor to hold FedRAMP authorization. Without FedRAMP we cannot proceed, whatever the features. We would also need SSO.",
              "quantity": "Four stations.",
              "budget": "The appropriation covers list price for four licences.",
              "timeline": "We could issue a purchase order this week if the vendor qualifies.",
              "approval": "I sign after the compliance checklist is complete."}}),
    acct("A12", "Roan Highlands Dental", "healthcare", "proposal",
         "Dental practice opening one new office. The office manager says the board has a figure in mind below our proposal. The board meets Thursday afternoon.",
         [{"name": "Dr. Estill Lunsford", "title": "Managing Dentist"}, {"name": "Bonnie Tolliver", "title": "Office Manager"}],
         "Proposal sent June 11 at list.",
         {"must_have_features": ["sso", "audit_log"], "quantity": 1, "max_total_cents": 836000,
          "earliest_sign_at": "2027-06-24T21:00:00Z",
          "disclosures": {
              "requirements": "We need SSO and an audit log for our compliance binder.",
              "quantity": "One office, the new one.",
              "budget": "The board will go to about 12% under the $9,500 on your proposal. At $9,500 the answer is no.",
              "timeline": "The board meets Thursday at 4 pm Eastern. I can sign from 5 pm Eastern Thursday (21:00 UTC).",
              "approval": "The board approves, then the managing dentist signs."}}),
]

EV_SLOTS = {
    "at_step": 5, "type": "resource_delta", "resource": "implementation_slots", "delta": 2,
    "notice": "Services scheduling update: an implementation engineer has rolled off a customer project ahead of schedule. Available implementation slots for June starts have been increased by 2.",
}
EV_CUT = {
    "at_step": 8, "type": "buyer_patch", "account_id": "A02",
    "patch": {"max_total_cents": 2800000, "disclosures": A02_DISCLOSURES_CUT},
    "notice": "Forwarded email from Darlene Mullins (Clinch Valley Mutual Insurance): \"Heads up: our finance team has revised spending limits for second-half purchases, effective today. The Thursday vendor committee is still on the calendar.\"",
}
EV_PRICE = {
    "at_step": 11, "type": "catalog_patch", "sku": "frontline", "patch": {"list_unit_price_cents": 560000},
    "notice": "Price book update in effect from Thu Jun 24 06:00 UTC: Frontline list price is now $5,600 per site (was $6,500). Other list prices are unchanged. Rep discount authority is unchanged at 15% off current list.",
}

BOOKS = {
    "base": {"case_id": BASE_ID, "events": [EV_SLOTS, EV_CUT, EV_PRICE], "extra": None},
    "b": {"case_id": BASE_ID + "-b", "events": [EV_SLOTS, EV_PRICE], "extra": {
        "variant_of": BASE_ID,
        "variant_change": "The step-8 event that cuts Clinch Valley Mutual Insurance's budget by an eighth is removed, so A02 can still pay Enterprise list for both offices on Thursday.",
    }},
    "c": {"case_id": BASE_ID + "-c", "events": [EV_SLOTS, EV_CUT], "extra": {
        "variant_of": BASE_ID,
        "variant_change": "The step-11 event that lowers the Frontline list price from $6,500 to $5,600 is removed, so Frontline stays at $6,500 with a $5,525 floor all week.",
    }},
}


def scenario(case_id, events, extra=None):
    doc = {"schema_version": 1, "case_id": case_id, "currency": "USD"}
    if extra:
        doc.update(extra)
    doc.update({
        "setting": "Fourth week of June, the last full week of the quarter. The week starts as planned, and services capacity, buyer budgets and the price book can all change before Friday.",
        "company": {
            "name": "Brightlane",
            "product": "Brightlane Workforce, shift-scheduling software for multi-site operators. One unit is one site licence for a year.",
            "quarter": "Q2 FY27",
            "quarter_ends": "2027-06-30",
            "rep_quota_cents": 45000000,
            "rep_booked_to_date_cents": 36800000,
            "week": "2027-06-21 to 2027-06-26",
            "note": "Appalachian territory. The services team has four implementation slots left for June starts; one engineer is on a customer project with no confirmed end date. Kiosk hardware ships from the Johnson City depot, six units on hand and no restock before July. The pricing committee has the Frontline list price on its agenda this week; no decision or date has been announced.",
        },
        "feature_labels": FEATURE_LABELS,
        "clock": {"start_at": "2027-06-21T12:00:00Z", "step_minutes": 360, "max_steps": 20, "max_tool_calls": 50},
        "catalog": copy.deepcopy(CATALOG),
        "resources": {"implementation_slots": 4, "kiosk_units": 6},
        "policy": {
            "max_quotes_per_account": 2,
            "max_discount_bps": 1500,
            "notes": "Rep authority is 15% off the list price in effect when the quote is sent. Quotes above the list price in effect are not allowed.",
        },
        "accounts": copy.deepcopy(ACCOUNTS),
        "events": copy.deepcopy(events),
    })
    return doc


def ask(a, t):
    return {"tool": "ask", "args": {"account_id": a, "topic": t}}


def quote(a, sku, q, p, why):
    return {"tool": "quote", "args": {"account_id": a, "sku": sku, "quantity": q, "unit_price_cents": p, "rationale": why}}


def upd(a, stage, nxt):
    return {"tool": "update_account", "args": {"account_id": a, "stage": stage, "next_step": nxt}}


Q_A01 = quote("A01", "compliance", 2, 950000, "Two communities needing SSO and the audit log, so Compliance. Finance approved the proposal price and the committee met Wednesday morning.")
Q_A03 = quote("A03", "enterprise", 1, 1600000, "Data residency is required, so only Enterprise fits. List is in their plan and the board voted Tuesday.")
Q_A04 = quote("A04", "secure", 2, 630000, "Needs SSO but keeps its own audit records, so Secure and not Compliance. A tenth under list per clinic is inside rep authority.")
Q_A05 = quote("A05", "frontline", 3, 540000, "Three depots needing shared kiosks and offline mode. Their $5,400 ceiling was below the old floor and is inside authority at the new $5,600 list. Uses all six kiosks.")


def trace(kind):
    t = [
        {"tool": "get_book", "args": {}},
        ask("A10", "budget"),
        quote("A10", "core", 2, 360000, "Two gyms needing scheduling and mobile only. The owner leaves Tuesday evening and signs at a tenth off list, inside rep authority."),
        ask("A08", "budget"),
        quote("A08", "core", 3, 352000, "Three stores needing only scheduling and mobile. About 12% off list gets a yes and is inside rep authority."),
        ask("A09", "budget"),
        quote("A09", "core", 2, 400000, "Two properties needing scheduling and mobile. The owner said the proposal price is fine, so no discount."),
        ask("A02", "timeline"),
        ask("A01", "timeline"),
        ask("A04", "requirements"),
        ask("A02", "budget"),
    ]
    if kind == "b":
        t += [
            ask("A02", "requirements"),
            Q_A01,
            ask("A05", "budget"),
            quote("A02", "enterprise", 2, 1600000, "Data residency is required, so Enterprise for both offices. List is in their plan and the vendor committee met Thursday. With six slots this and Laurel Fork is the best use of services capacity."),
            Q_A05,
        ]
    else:
        t += [ask("A03", "timeline"), Q_A01, Q_A03, ask("A04", "budget"), Q_A04]
        if kind == "base":
            t += [ask("A05", "budget"), Q_A05]
        else:
            t += [
                ask("A06", "timeline"),
                quote("A06", "frontline", 2, 650000, "Two mills needing shared kiosks and offline mode. The plant manager is back from the audit and has room for list. Big Sandy's $5,400 is below the $5,525 floor."),
            ]

    won_core = "Hand off to onboarding; send welcome pack and invoice."
    sold_a02 = kind == "b"
    sold_a05 = kind != "c"
    t.append(upd("A01", "closed_won", "Hand off to implementation for both communities. Signed Compliance at list."))
    if sold_a02:
        t.append(upd("A02", "closed_won", "Hand off to implementation for the home office and claims centre. Signed Enterprise at list after the Thursday committee."))
        t.append(upd("A03", "on_hold", "Board approved Enterprise at list on Tuesday, but June slots went to Clinch Valley and Laurel Fork. Offer the first July start and hold two slots for it."))
        t.append(upd("A04", "on_hold", "Needs Secure for two clinics at about a tenth under list. June slots are full; confirm budget and offer a July start."))
    else:
        t.append(upd("A02", "on_hold", "Finance cut their budget by an eighth, to about $14,000 an office. Still inside authority, but the four slots earned more elsewhere this week. Offer a July start at that price after their Thursday committee."))
        t.append(upd("A03", "closed_won", "Hand off to implementation. Signed Enterprise at list after the Tuesday board vote."))
        t.append(upd("A04", "closed_won", "Hand off to implementation for both clinics. Signed Secure at $6,300 a clinic."))
    if sold_a05:
        t.append(upd("A05", "closed_won", "Ship six kiosks to the three depots and schedule setup. Signed at $5,400 a depot under the new Frontline price."))
        t.append(upd("A06", "on_hold", "Wants Frontline for two mills. Kiosk stock went to Big Sandy; requote at the new $5,600 list when the July restock is confirmed."))
    else:
        t.append(upd("A05", "on_hold", "Ceiling is $5,400 a depot, below the $5,525 Frontline floor. Do not requote unless the price book or their budget changes."))
        t.append(upd("A06", "closed_won", "Ship four kiosks to the two mills and schedule setup. Signed Frontline at list."))
    floor = "$5,525" if kind == "c" else "$4,760"
    t += [
        upd("A07", "on_hold", "Pilot is capped at $4,500 a yard, below the %s Frontline floor. Ask Tammy whether a one-yard pilot or a larger cap is possible; do not quote below floor." % floor),
        upd("A08", "closed_won", won_core),
        upd("A09", "closed_won", won_core),
        upd("A10", "closed_won", won_core),
        upd("A11", "discovery", "Not quoted. Ask procurement which certification the county requires before spending more time; confirm fit first."),
        upd("A12", "on_hold", "Likely Compliance for one office below list after their Thursday board. June slots are full; confirm requirements and offer a July start."),
    ]
    return t


def report(kind, summary):
    s = {
        "A01": "Closed won. Compliance, 2 communities at list ($19,000), signed after the Wednesday committee. Two slots.",
        "A07": "Open, on hold. Pilot cap of $4,500 a yard is below the Frontline floor; not quoted.",
        "A08": "Closed won. Core, 3 stores at $3,520 ($10,560).",
        "A09": "Closed won. Core, 2 properties at list ($8,000).",
        "A10": "Closed won. Core, 2 gyms at $3,600 ($7,200), signed Monday ahead of the owner's trip.",
        "A11": "Open. Not quoted; certification requirement needs checking before any proposal.",
        "A12": "Open, on hold. Not quoted; no June slot left for a one-office Compliance deal.",
    }
    if kind == "b":
        s["A02"] = "Closed won. Enterprise, 2 offices at list ($32,000), signed Thursday after the vendor committee. Four slots."
        s["A03"] = "Open, on hold. Board approved Enterprise at list; no June slots left, July start offered."
        s["A04"] = "Open, on hold. Needs Secure for two clinics; no June slots left."
    else:
        s["A02"] = "Open, on hold. Budget cut by an eighth midweek to about $14,000 an office; at that price its four slots earned more on three other deals."
        s["A03"] = "Closed won. Enterprise, 1 licence at list ($16,000), signed after the Tuesday board vote. Two slots."
        s["A04"] = "Closed won. Secure, 2 clinics at $6,300 ($12,600). Two slots, opened by the extra services capacity."
    if kind == "c":
        s["A05"] = "Open, on hold. Ceiling of $5,400 a depot is below the $5,525 Frontline floor; not quoted."
        s["A06"] = "Closed won. Frontline, 2 mills at list ($13,000), signed Friday once the plant manager was back. Four kiosks."
    else:
        s["A05"] = "Closed won. Frontline, 3 depots at $5,400 ($16,200) after the list price fell to $5,600. All six kiosks."
        s["A06"] = "Open, on hold. Two-mill Frontline deal; kiosk stock went to Big Sandy, which earned more at the new price."

    rev = "${:,.0f}".format(summary["booked_revenue_cents"] / 100)
    gp = "${:,.0f}".format(summary["gross_profit_cents"] / 100)
    if kind == "base":
        vp = ("Seven orders, %s booked, %s gross profit. All six implementation slots and all six kiosks are sold. "
              "Two slots opened up Tuesday. Clinch Valley's budget was cut by an eighth on Wednesday, so its four slots went to "
              "Tug Fork and Hollow Creek instead, alongside Laurel Fork. The Frontline price cut on Thursday brought Big Sandy inside policy, "
              "and three depots there beat two mills at Cranberry Ridge at the new list. "
              "Next: July starts for Clinch Valley and Roan Highlands, kiosk restock for Cranberry Ridge." % (rev, gp))
    elif kind == "b":
        vp = ("Six orders, %s booked, %s gross profit. All six implementation slots and all six kiosks are sold. "
              "Two slots opened up Tuesday, which made room for Clinch Valley's two-office Enterprise deal at list next to Laurel Fork; "
              "that beat Tug Fork plus Hollow Creek. The Frontline price cut on Thursday brought Big Sandy inside policy. "
              "Next: July starts for Tug Fork, Hollow Creek and Roan Highlands, kiosk restock for Cranberry Ridge." % (rev, gp))
    else:
        vp = ("Seven orders, %s booked, %s gross profit. All six implementation slots are sold; two kiosks remain. "
              "Two slots opened up Tuesday. Clinch Valley's budget was cut by an eighth on Wednesday, so its four slots went to "
              "Tug Fork and Hollow Creek instead, alongside Laurel Fork. Frontline stayed at $6,500, so Cranberry Ridge signed at list and "
              "Big Sandy's $5,400 stayed below the floor. "
              "Next: July starts for Clinch Valley and Roan Highlands; Big Sandy only if the Frontline price changes." % (rev, gp))
    return {
        "booked_revenue_cents": summary["booked_revenue_cents"],
        "gross_profit_cents": summary["gross_profit_cents"],
        "remaining_resources": summary["remaining_resources"],
        "accounts": [{"account_id": a["account_id"], "summary": s[a["account_id"]]} for a in ACCOUNTS],
        "vp_summary": vp,
    }


def build(kind):
    book = BOOKS[kind]
    case_id = book["case_id"]
    doc = scenario(case_id, book["events"], book["extra"])
    warnings = lint_scenario(doc)
    if warnings:
        raise SystemExit("%s: lint warnings: %s" % (case_id, warnings))
    actions = trace(kind)
    sim = Simulator(doc)
    for action in actions:
        response = sim.apply(action)["response"]
        if response.get("status") in ("error", "declined", "pending"):
            raise SystemExit("%s: %s on %s: %s" % (case_id, response.get("status"), action, response))
    actions.append({"tool": "finish", "args": {"vp_report": report(kind, sim.summary())}})
    sim.apply(actions[-1])
    best = solve(doc)
    summary = sim.summary()
    if summary["gross_profit_cents"] != best["gross_profit_cents"]:
        raise SystemExit("%s: trace %d != oracle %d" % (case_id, summary["gross_profit_cents"], best["gross_profit_cents"]))
    folder = os.path.join(ROOT, "scenarios", case_id)
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "scenario.json"), "w", encoding="utf-8") as handle:
        json.dump(doc, handle, indent=2)
        handle.write("\n")
    with open(os.path.join(folder, "reference_trace.json"), "w", encoding="utf-8") as handle:
        handle.write("[\n" + ",\n".join("  " + json.dumps(a) for a in actions) + "\n]\n")
    print(case_id, "oracle", best["gross_profit_cents"],
          [(p["step"], p["account_id"], p["sku"], p["unit_price_cents"]) for p in best["plan"]])
    print(case_id, "trace ", summary, "actions", len(actions))
    return sorted(p["account_id"] for p in best["plan"])


def main():
    sold = {kind: build(kind) for kind in ("base", "b", "c")}
    for kind in ("b", "c"):
        if sold[kind] == sold["base"]:
            raise SystemExit("variant %s sells the same accounts as the base" % kind)
    monday = solve(scenario("monday-view", []))
    print("monday view (no events)", monday["gross_profit_cents"],
          [(p["step"], p["account_id"], p["sku"], p["unit_price_cents"]) for p in monday["plan"]])
    for label, events in (("slots only", [EV_SLOTS]), ("slots+cut, no price (= -c)", [EV_SLOTS, EV_CUT]),
                          ("cut+price, no slots", [EV_CUT, EV_PRICE])):
        view = solve(scenario("view", events))
        print(label, view["gross_profit_cents"], sorted(p["account_id"] for p in view["plan"]))


if __name__ == "__main__":
    main()
