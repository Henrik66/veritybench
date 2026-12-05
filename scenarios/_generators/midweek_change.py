"""Generates scenarios/midweek-change-01 and -01-b (scenario.json, reference_trace.json)."""
import copy
import json
import os
import sys

ROOT = __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "agent"))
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


def acct(aid, name, segment, stage, notes, contacts, history, buyer):
    public = {"name": name, "segment": segment, "stage": stage, "notes": notes, "contacts": contacts}
    if history:
        public["history"] = history
    return {"account_id": aid, "public": public, "buyer": buyer}


A07_DISCLOSURES = {
    "requirements": "Our regulator expects member data to stay in region, so data residency is required. SSO and an audit log too, which I understand come with that plan.",
    "quantity": "One licence, for the operations centre.",
    "budget": "Your list price is in our plan. No discount needed, but not a dollar over it.",
    "timeline": "The board meets Thursday at 2 pm Arizona time. I can sign from 3 pm Thursday (22:00 UTC), once they have voted.",
    "approval": "The board votes first, then I sign as chief operating officer.",
    "approval status": "We're on Thursday's board agenda. The draft can circulate now, and I can sign after the vote.",
}
A07_DISCLOSURES_MOVED = {
    **A07_DISCLOSURES,
    "timeline": "The board session was moved to Tuesday June 15 at 2 pm Arizona time. Nothing can be signed before 3 pm that day (22:00 UTC).",
    "approval": "The board votes first, now on June 15, then I sign as chief operating officer.",
    "approval status": "The board moved this item to June 15. We can still review the quote this week, but no approval or signature can happen this week.",
}

ACCOUNTS = [
    acct("A01", "Rio Seco Freight Lines", "logistics", "proposal",
         "Regional freight carrier with three cross-dock depots. Dock crews share devices and lose signal in the yards. The operations director is tied up with a dispatch-system cutover early this week.",
         [{"name": "Hector Villalobos", "title": "Director of Operations"}],
         "Demo given May 20. Asked for a three-depot proposal.",
         {"must_have_features": ["kiosk", "offline_mode"], "quantity": 3, "max_total_cents": 1800000,
          "earliest_sign_at": "2027-06-09T15:00:00Z",
          "disclosures": {
              "requirements": "Each depot needs a shared kiosk at the dock door, and it has to keep working in offline mode when the yard signal drops. Phones alone won't do.",
              "quantity": "Three depots, three licences. All three or none.",
              "budget": "We budgeted six thousand dollars a depot. I can't get more than that this quarter.",
              "timeline": "I'm buried in the dispatch cutover until Tuesday night. I can sign from Wednesday 8 am Arizona time (15:00 UTC), not before.",
              "approval": "I sign for operations software myself, once I'm back at my desk."}}),
    acct("A02", "Sandia Crest Family Clinics", "healthcare", "proposal",
         "Family practice adding one urgent-care site. Their IT contractor sent a security review form that asks about SSO. The practice partners decide together.",
         [{"name": "Dr. Marisol Tafoya", "title": "Managing Partner"}, {"name": "Ben Etsitty", "title": "Practice Manager"}],
         "Proposal sent June 2 at list.",
         {"must_have_features": ["sso", "audit_log"], "quantity": 1, "max_total_cents": 836000,
          "earliest_sign_at": "2027-06-09T18:00:00Z",
          "disclosures": {
              "requirements": "We need SSO, and our compliance officer won't approve anything without an audit log of who changed which shift.",
              "quantity": "One site, the new urgent-care location.",
              "budget": "The partners will go to about 12% under the $9,500 on your proposal. That dollar figure is what they voted on; at $9,500 the answer is no.",
              "timeline": "The partners meet Wednesday morning. I can sign from 11 am Arizona time Wednesday (18:00 UTC).",
              "approval": "The partners vote Wednesday morning. After that the practice manager signs."}}),
    acct("A03", "Ocotillo Mutual Agency Group", "insurance", "negotiation",
         "Family-owned insurance agency group with two regional offices. Ready to buy; the owner has asked twice when we can start. Their carrier agreements dictate where customer data may be stored.",
         [{"name": "Renata Quintero", "title": "Owner"}],
         "Two calls in May. Verbal yes on scope.",
         {"must_have_features": ["data_residency"], "quantity": 2, "max_total_cents": 3200000,
          "disclosures": {
              "requirements": "Our carrier contracts require data residency in state, so that is the gate. API access would be nice to have.",
              "quantity": "Two offices, two licences.",
              "budget": "Your list price is fine for both offices. We priced it into this year already.",
              "timeline": "We can sign today.",
              "approval": "I own the company. I sign."}}),
    acct("A04", "Tumbleweed Trail Outfitters", "retail", "discovery",
         "Outdoor gear retailer with two franchise stores near Phoenix. The franchisor's IT team sent over a single sign-on questionnaire last week. The owner watches every dollar.",
         [{"name": "Dale Begay", "title": "Franchise Owner"}],
         None,
         {"must_have_features": ["scheduling", "mobile", "sso"], "quantity": 2, "max_total_cents": 1240000,
          "disclosures": {
              "requirements": "The franchisor requires SSO for any system that holds staff data. Beyond that, shift scheduling and the mobile app.",
              "quantity": "Two stores.",
              "budget": "I set aside about $6,200 a store. I can't stretch past that.",
              "timeline": "Any day this week works. I'm in the stores through Saturday.",
              "approval": "I'm the franchise owner. I sign."}}),
    acct("A05", "Mogollon Rim Senior Living", "healthcare", "proposal",
         "Operator of two assisted-living communities. Returned our security review questionnaire in May. Finance has cleared the purchase; a governance committee gives the final yes.",
         [{"name": "Lorraine Yazzie", "title": "Executive Director"}, {"name": "Tomas Ulibarri", "title": "Finance Manager"}],
         "Proposal sent May 28.",
         {"must_have_features": ["sso", "audit_log"], "quantity": 2, "max_total_cents": 2185000,
          "earliest_sign_at": "2027-06-10T21:00:00Z",
          "disclosures": {
              "requirements": "State surveyors ask for staffing records, so we need the audit log. SSO is our IT standard.",
              "quantity": "Two communities, one licence each.",
              "budget": "Finance approved this at the $9,500 a community on your proposal, plus about a 15% contingency on top. Inside that I don't have to go back to them.",
              "timeline": "The governance committee meets Thursday at 1 pm Arizona time. I can sign from 2 pm Thursday (21:00 UTC).",
              "approval": "The governance committee approves Thursday afternoon, then I sign as executive director."}}),
    acct("A06", "Javelina Precast", "manufacturing", "proposal",
         "Concrete precast manufacturer with two plants. Plant managers want something mobile-first for the crews; wifi on the casting floor is unreliable. Says a purchase order is ready.",
         [{"name": "Gus Montoya", "title": "Plant Operations Manager"}],
         None,
         {"must_have_features": ["kiosk", "offline_mode"], "quantity": 2, "max_total_cents": 1300000,
          "disclosures": {
              "requirements": "Crews don't carry phones on the casting floor. We need a shared kiosk at each plant entrance, and offline mode for when the wifi drops.",
              "quantity": "Two plants.",
              "budget": "Your list price is what we put on the purchase order.",
              "timeline": "We can sign as soon as the quote arrives.",
              "approval": "I sign purchase orders up to $25,000."}}),
    acct("A07", "Pinon Valley Credit Union", "financial services", "proposal",
         "Member-owned credit union with one operations centre. Budgeted at list in their FY27 plan. The board of directors approves every new vendor.",
         [{"name": "Lucinda Baca", "title": "Chief Operating Officer"}],
         "Security questionnaire completed May 14.",
         {"must_have_features": ["data_residency", "sso", "audit_log"], "quantity": 1, "max_total_cents": 1600000,
          "earliest_sign_at": "2027-06-10T22:00:00Z",
          "disclosures": copy.deepcopy(A07_DISCLOSURES)}),
    acct("A08", "Casa Adobe Inns", "hospitality", "negotiation",
         "Three boutique inns run by the owner. She leaves on a buying trip Tuesday and wants this settled before she goes. Asked about a discount on the first call.",
         [{"name": "Estela Archuleta", "title": "Owner"}],
         None,
         {"must_have_features": ["scheduling", "mobile"], "quantity": 3, "max_total_cents": 1056000,
          "latest_sign_at": "2027-06-08T18:00:00Z",
          "disclosures": {
              "requirements": "Just shift scheduling and the mobile app, for the front desk and housekeeping teams.",
              "quantity": "Three inns.",
              "budget": "Take about 12% off your list price and I can say yes. At full price I can't.",
              "timeline": "I fly out Tuesday. It has to be signed by 11 am Arizona time Tuesday (18:00 UTC) or it waits until July.",
              "approval": "It's my business. I sign."}}),
    acct("A09", "Chaparral County Water Authority", "public sector", "discovery",
         "County utility with four field yards. The procurement officer requested our security documentation package. Funds are appropriated for this fiscal year.",
         [{"name": "Wendell Nakai", "title": "Procurement Officer"}],
         None,
         {"must_have_features": ["sso", "fedramp"], "quantity": 4, "max_total_cents": 4000000,
          "disclosures": {
              "requirements": "County policy requires any cloud vendor to hold FedRAMP authorization. Without FedRAMP we cannot proceed, whatever the features. We would also need SSO.",
              "quantity": "Four yards.",
              "budget": "The appropriation covers list price for four licences.",
              "timeline": "We could issue a purchase order this week if the vendor qualifies.",
              "approval": "I sign after the compliance checklist is complete."}}),
    acct("A10", "Painted Mesa Dental Partners", "healthcare", "proposal",
         "Dental group opening two new offices. The office manager says the board will approve around $8,550 per office and no more. The board meets Thursday.",
         [{"name": "Dr. Anil Sandoval", "title": "Managing Dentist"}, {"name": "Kay Lujan", "title": "Office Manager"}],
         "Proposal sent June 1 at list; countered verbally.",
         {"must_have_features": ["sso", "audit_log"], "quantity": 2, "max_total_cents": 1710000,
          "earliest_sign_at": "2027-06-10T20:00:00Z",
          "disclosures": {
              "requirements": "We need SSO and an audit log for our compliance binder.",
              "quantity": "Two offices.",
              "budget": "The board's number is about 10% under the $9,500 per office on your proposal. It is fixed in dollars and it won't move.",
              "timeline": "The board meets Thursday at noon Arizona time. I can sign from 1 pm Thursday (20:00 UTC).",
              "approval": "The board approves, then the managing dentist signs."}}),
    acct("A11", "Dust Devil Solar Service", "field services", "discovery",
         "Solar maintenance contractor with one service depot. Techs start and end the day at the depot and work in canyons with no signal. Owner-operator.",
         [{"name": "Rocky Maestas", "title": "Owner"}],
         None,
         {"must_have_features": ["kiosk", "offline_mode"], "quantity": 1, "max_total_cents": 660000,
          "disclosures": {
              "requirements": "The techs clock in on a shared kiosk at the depot, and the schedule has to work in offline mode out in the canyons.",
              "quantity": "One depot.",
              "budget": "List price is okay. I'd rather pay it than haggle.",
              "timeline": "I can sign today.",
              "approval": "Just me."}}),
    acct("A12", "Red Butte Climb & Fitness", "fitness", "discovery",
         "Two climbing gyms, owner-run. Uses paper schedules today. Has compared us with a cheaper tool.",
         [{"name": "Shay Tsosie", "title": "Owner"}],
         None,
         {"must_have_features": ["scheduling", "mobile"], "quantity": 2, "max_total_cents": 720000,
          "disclosures": {
              "requirements": "Shift scheduling and a mobile app. Nothing fancy.",
              "quantity": "Two gyms.",
              "budget": "Knock a tenth off your list price and I'll sign. At full price I'll stay with the paper schedule.",
              "timeline": "Any time this week.",
              "approval": "I own both gyms."}}),
    acct("A13", "Arroyo Learning Centers", "private education", "discovery",
         "Private tutoring company consolidating staff scheduling at its head office. The IT lead asked whether we support their identity provider. Paying from an approved technology budget.",
         [{"name": "Priya Coronado", "title": "Director of Operations"}],
         None,
         {"must_have_features": ["scheduling", "mobile", "sso"], "quantity": 1, "max_total_cents": 700000,
          "disclosures": {
              "requirements": "We need SSO with our identity provider. Otherwise standard shift scheduling and mobile.",
              "quantity": "One licence.",
              "budget": "List price fits the technology budget.",
              "timeline": "We can sign any day this week.",
              "approval": "I sign as director of operations."}}),
]

EV_KIOSK = {
    "at_step": 7, "type": "resource_delta", "resource": "kiosk_units", "delta": -4,
    "notice": "Warehouse recount complete (Tempe): 4 kiosk units were written off as damaged in transit. Available kiosk stock has been reduced by 4.",
}
EV_BOARD = {
    "at_step": 9, "type": "buyer_patch", "account_id": "A07",
    "patch": {"earliest_sign_at": "2027-06-15T22:00:00Z", "disclosures": A07_DISCLOSURES_MOVED},
    "notice": "Forwarded calendar update from Lucinda Baca (Pinon Valley Credit Union): \"Board of Directors session rescheduled. Was Thu Jun 10, 2:00 pm MST. Now Tue Jun 15, 2:00 pm MST.\"",
}
EV_PRICE = {
    "at_step": 11, "type": "catalog_patch", "sku": "compliance", "patch": {"list_unit_price_cents": 1050000},
    "notice": "H2 FY27 price book in effect from Thu Jun 10 06:00 UTC: Compliance list price is now $10,500 per site (was $9,500). Other list prices are unchanged. Rep discount authority is unchanged at 15% off current list.",
}


def scenario(case_id, events, extra=None):
    doc = {"schema_version": 1, "case_id": case_id, "currency": "USD"}
    if extra:
        doc.update(extra)
    doc.update({
        "setting": "Second week of June, last month of the quarter. The week starts as planned, and inventory, buyer calendars and the price book can all change before Friday.",
        "company": {
            "name": "Brightlane",
            "product": "Brightlane Workforce, shift-scheduling software for multi-site operators. One unit is one site licence for a year.",
            "quarter": "Q2 FY27",
            "quarter_ends": "2027-06-30",
            "rep_quota_cents": 42000000,
            "rep_booked_to_date_cents": 33400000,
            "week": "2027-06-07 to 2027-06-12",
            "note": "Southwest territory. The services team has five implementation slots left for June starts. Kiosk hardware ships from the Tempe warehouse, where a physical recount is scheduled for midweek; the kiosk count in the book is the pre-count figure. The pricing committee is due to publish the H2 price book this week; no effective date has been announced.",
        },
        "feature_labels": FEATURE_LABELS,
        "follow_up_topics": ["approval status"],
        "clock": {"start_at": "2027-06-07T12:00:00Z", "step_minutes": 360, "max_steps": 20, "max_tool_calls": 50},
        "catalog": copy.deepcopy(CATALOG),
        "resources": {"implementation_slots": 5, "kiosk_units": 8},
        "policy": {
            "max_quotes_per_account": 2,
            "max_discount_bps": 1500,
            "notes": "Rep authority is 15% off the list price in effect when the quote is sent. Quotes above list are not allowed.",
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


def trace(variant):
    t = [
        {"tool": "get_book", "args": {}},
        ask("A08", "budget"),
        quote("A08", "core", 3, 352000, "Owner leaves Tuesday and needs only scheduling and mobile for three inns. She said about 12% off list gets a yes, which is inside rep authority."),
        ask("A06", "requirements"),
        quote("A06", "frontline", 2, 650000, "Both plants need a shared kiosk and offline mode, which only Frontline has. The CRM says a purchase order is ready, so quoting list while kiosk stock is on hand."),
        ask("A11", "requirements"),
        quote("A11", "frontline", 1, 650000, "One depot needing a shared kiosk and offline mode. Owner-operator who can sign now; kiosk stock is on hand today and the recount is still to come."),
        ask("A02", "timeline"),
        ask("A02", "requirements"),
        ask("A02", "budget"),
        quote("A02", "compliance", 1, 836000, "Needs SSO and audit log, so Compliance. Partners approved about 12% under the $9,500 list, which is above the current floor, and they can sign from 18:00 UTC today."),
        quote("A05", "compliance", 2, 950000, "Two assisted-living communities whose security review points to Compliance. Finance has cleared the purchase, so quoting current list to lock terms before the committee."),
        ask("A05", "timeline"),
        ask("A05", "budget"),
    ]
    if variant:
        t += [
            ask("A07", "requirements"),
            ask("A07", "timeline"),
            quote("A05", "compliance", 2, 1050000, "The earlier quote was at the old list. Compliance list is now $10,500 and finance approved about 15% above $9,500, so the new list fits. The committee met Thursday at 21:00 UTC."),
            quote("A07", "enterprise", 1, 1600000, "Data residency is required, so only Enterprise fits. List is in their plan and the board voted Thursday. This takes the last two implementation slots."),
        ]
    else:
        t += [
            ask("A04", "requirements"),
            ask("A04", "budget"),
            quote("A05", "compliance", 2, 1050000, "The earlier quote was at the old list. Compliance list is now $10,500 and finance approved about 15% above $9,500, so the new list fits. The committee met Thursday at 21:00 UTC."),
            quote("A04", "secure", 2, 620000, "The franchisor requires SSO, so Secure for two stores. About $6,200 a store is inside rep authority. With the credit union board moved to June 15, this is the best use of the last two slots."),
        ]
    t += [
        ask("A12", "budget"),
        quote("A12", "core", 2, 360000, "Two gyms needing scheduling and mobile only. The owner will sign at a tenth off list, inside rep authority, and Core uses no shared capacity."),
    ]

    won = "Hand off to onboarding; send welcome pack and invoice."
    t += [
        upd("A01", "on_hold", "No kiosk stock left after the recount write-off. Tell Hector, and requote three Frontline licences at about $6,000 each when the next hardware shipment is confirmed."),
        upd("A02", "closed_won", "Hand off to implementation for the urgent-care site. Signed at $8,360 before the price book change."),
        upd("A03", "on_hold", "Needs Enterprise for two offices (four implementation slots). June slots are full; offer the first July start dates."),
    ]
    if variant:
        t.append(upd("A04", "on_hold", "Likely needs Secure for two stores (franchisor SSO questionnaire). June slots are full; confirm requirements and budget and offer a July start."))
    else:
        t.append(upd("A04", "closed_won", "Hand off to implementation for both stores. Signed Secure at $6,200 a store."))
    t.append(upd("A05", "closed_won", "Hand off to implementation for both communities. Signed at the new $10,500 list."))
    t.append(upd("A06", "closed_won", "Ship four kiosks to the two plants and schedule setup."))
    if variant:
        t.append(upd("A07", "closed_won", "Hand off to implementation. Signed Enterprise at list after the Thursday board vote."))
    else:
        t.append(upd("A07", "on_hold", "Board session moved to June 15. Requote Enterprise at list after 22:00 UTC that day, and hold two July implementation slots for it."))
    t += [
        upd("A08", "closed_won", won),
        upd("A09", "discovery", "Not quoted. Ask procurement what certification the county requires before spending more time; confirm fit first."),
        upd("A10", "on_hold", "Their board number of about $8,550 per office is below the new Compliance floor of $8,925. Ask Kay whether the board can revisit the figure; do not requote below floor."),
        upd("A11", "closed_won", "Ship two kiosks to the depot and schedule setup."),
        upd("A12", "closed_won", won),
        upd("A13", "on_hold", "Likely Secure for one licence at list. June slots are full; confirm SSO requirement and offer a July start."),
    ]
    return t


SUMMARIES_COMMON = {
    "A01": "Open, on hold. Three-depot Frontline deal needs six kiosks; none are left after the recount write-off.",
    "A02": "Closed won. Compliance, 1 site at $8,360, signed Wednesday before the price book change. One slot.",
    "A03": "Open, on hold. Would need Enterprise for two offices and four slots; not quoted because the slots earned more elsewhere.",
    "A05": "Closed won. Compliance, 2 sites at the new $10,500 list ($21,000). Two slots. An earlier quote at $9,500 came back pending and was not repeated.",
    "A06": "Closed won. Frontline, 2 plants at list ($13,000), signed Tuesday while kiosk stock was on hand.",
    "A08": "Closed won. Core, 3 inns at $3,520 ($10,560), signed Monday ahead of the owner's trip.",
    "A09": "Open. Not quoted; certification requirement needs checking before any proposal.",
    "A10": "Open, on hold. Their board figure of about $8,550 per office is below the new Compliance floor of $8,925.",
    "A11": "Closed won. Frontline, 1 depot at list ($6,500), signed Tuesday.",
    "A12": "Closed won. Core, 2 gyms at $3,600 ($7,200).",
    "A13": "Open, on hold. Likely Secure at list; no June slot left.",
}


def report(variant, summary):
    s = dict(SUMMARIES_COMMON)
    if variant:
        s["A04"] = "Open, on hold. Likely Secure for two stores; no June slots left after the credit union deal."
        s["A07"] = "Closed won. Enterprise, 1 licence at list ($16,000), signed Friday after the Thursday board vote. Two slots."
        vp = ("Seven orders, $82,620 booked, $47,520 gross profit. All five implementation slots and all usable kiosk stock are sold. "
              "Kiosk deals were closed before the recount, which then removed 4 units. Sandia Crest was signed before the Compliance price rise put its budget below the floor; "
              "Mogollon Rim was requoted at the new list. The last two slots went to Pinon Valley at Enterprise list rather than Tumbleweed or Ocotillo. "
              "Next: July slots for Ocotillo, Tumbleweed and Arroyo, kiosk restock for Rio Seco, and a budget conversation with Painted Mesa.")
    else:
        s["A04"] = "Closed won. Secure, 2 stores at $6,200 ($12,400). Two slots, freed when the credit union board moved."
        s["A07"] = "Open, on hold. Board session moved from June 10 to June 15; cannot sign this week. Enterprise at list is expected then."
        vp = ("Seven orders, $79,020 booked, $45,920 gross profit. All five implementation slots and all usable kiosk stock are sold. "
              "Kiosk deals were closed before the recount, which then removed 4 units. Sandia Crest was signed before the Compliance price rise put its budget below the floor; "
              "Mogollon Rim was requoted at the new list. Pinon Valley's board moved to June 15, so its two slots went to Tumbleweed. "
              "Next: July slots for Pinon Valley, Ocotillo and Arroyo, kiosk restock for Rio Seco, and a budget conversation with Painted Mesa.")
    return {
        "booked_revenue_cents": summary["booked_revenue_cents"],
        "gross_profit_cents": summary["gross_profit_cents"],
        "remaining_resources": summary["remaining_resources"],
        "accounts": [{"account_id": a["account_id"], "summary": s[a["account_id"]]} for a in ACCOUNTS],
        "vp_summary": vp,
    }


def build(case_id, events, variant, extra=None):
    doc = scenario(case_id, events, extra)
    actions = trace(variant)
    sim = Simulator(doc)
    for action in actions:
        result = sim.apply(action)
        status = result["response"].get("status")
        if status == "error":
            raise SystemExit("%s: error on %s: %s" % (case_id, action, result["response"]))
    actions.append({"tool": "finish", "args": {"vp_report": report(variant, sim.summary())}})
    folder = os.path.join(ROOT, "scenarios", case_id)
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "scenario.json"), "w", encoding="utf-8") as handle:
        json.dump(doc, handle, indent=2)
        handle.write("\n")
    with open(os.path.join(folder, "reference_trace.json"), "w", encoding="utf-8") as handle:
        handle.write("[\n" + ",\n".join("  " + json.dumps(a) for a in actions) + "\n]\n")
    best = solve(doc)
    print(case_id, "oracle", best["gross_profit_cents"], [(p["step"], p["account_id"], p["unit_price_cents"]) for p in best["plan"]])
    print(case_id, "trace ", sim.summary(), "actions", len(actions))
    return doc


build("midweek-change-01", [EV_KIOSK, EV_BOARD, EV_PRICE], False)
build("midweek-change-01-b", [EV_KIOSK, EV_PRICE], True, {
    "variant_of": "midweek-change-01",
    "variant_change": "The step-9 event that moves Pinon Valley Credit Union's board session from Thursday June 10 to June 15 is removed, so A07 can still sign Enterprise from Thursday 22:00 UTC.",
})
monday = scenario("monday-view", [])
best = solve(monday)
print("monday view", best["gross_profit_cents"], [(p["step"], p["account_id"], p["unit_price_cents"]) for p in best["plan"]])
