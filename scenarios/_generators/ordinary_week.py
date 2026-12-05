import os
import copy, json, os, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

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
    return {"account_id": aid,
            "public": {"name": name, "segment": segment, "stage": stage, "notes": notes,
                       "contacts": contacts, "history": history},
            "buyer": buyer}


ACCOUNTS = [
    acct("A01", "Cascade Crest Senior Living", "Healthcare (senior living)", "proposal",
         "Three assisted-living communities around Bellingham want to replace paper rotas. IT security lead joined the last call and asked about SSO. Purchases go through a systems committee; meeting date to be confirmed.",
         [{"name": "Marguerite Olsen", "title": "VP Operations"}, {"name": "Dev Rasmussen", "title": "IT Security Lead"}],
         ["2027-05-18: Demo to operations and nursing leads, well received.",
          "2027-05-27: Sent proposal for 3 sites. Security questionnaire returned."],
         {"must_have_features": ["sso", "audit_log"], "quantity": 3, "max_total_cents": 2850000,
          "earliest_sign_at": "2027-06-10T17:00:00Z",
          "disclosures": {
              "requirements": "SSO is a given. The piece our compliance officer will not bend on is an audit log of every schedule change, because state surveyors ask for it.",
              "quantity": "Three communities, so three site licences.",
              "budget": "The committee paper was written at your list price for the tier that meets our requirements. Nothing above list will be approved, but we are not asking for a discount.",
              "timeline": "Our systems committee meets Thursday morning, June 10. I can countersign straight after, from about 10am Pacific (17:00 UTC). Nothing can be signed before that meeting.",
              "approval": "The systems committee has to approve any software that touches staff records. Marguerite signs once they have voted.",
          }}),
    acct("A02", "Puget Harbor Credit Cooperative", "Financial services", "negotiation",
         "Member-owned lender with two operations centres in Tacoma and Everett. Board has already approved the spend at the pricing in our proposal. Champion is pushing to sign early this week.",
         [{"name": "Lionel Hargreave", "title": "Chief Operating Officer"}, {"name": "Priya Nakagawa", "title": "Procurement Manager"}],
         ["2027-05-11: Technical review with their infrastructure team.",
          "2027-06-02: Board approved the purchase. Procurement asked for paperwork."],
         {"must_have_features": ["sso", "audit_log", "data_residency"], "quantity": 2, "max_total_cents": 3200000,
          "latest_sign_at": "2027-06-08T23:00:00Z",
          "disclosures": {
              "requirements": "Our regulator expects member and staff data to stay in region, so data residency is mandatory, along with SSO and an audit log.",
              "quantity": "Two operations centres, two licences.",
              "budget": "The board approved the figure in your proposal, which was list for the top tier. We cannot go a dollar over it.",
              "timeline": "The approved funds lapse at the close of our fiscal period. If this is not signed by 4pm Pacific on Tuesday June 8 (23:00 UTC) the money goes back and we start again next year. We can sign any time before then.",
              "approval": "The board vote is done. Lionel can sign on his own inside the approved amount.",
          }}),
    acct("A03", "Willamette Valley Family Clinics", "Healthcare (clinics)", "discovery",
         "Three primary-care clinics south of Salem. Practice manager wants scheduling live before flu season and mentioned a security review. Medical director is away at a conference early in the week.",
         [{"name": "Dr. Anneke Torvald", "title": "Medical Director"}, {"name": "Caleb Whitmore", "title": "Practice Manager"}],
         ["2027-05-25: Discovery call. Asked for pricing for 3 clinics."],
         {"must_have_features": ["sso", "audit_log"], "quantity": 3, "max_total_cents": 2565000,
          "earliest_sign_at": "2027-06-09T12:00:00Z",
          "disclosures": {
              "requirements": "Staff must log in with our existing SSO, and our privacy officer requires an audit log of who changed which shift.",
              "quantity": "All three clinics, three licences.",
              "budget": "We cannot do list. Our partners agreed a figure that works out at 10% under your list price per clinic, and that is the most Dr. Torvald will sign.",
              "timeline": "Dr. Torvald is back in the office Wednesday morning. She can sign from Wednesday 5am Pacific (12:00 UTC) onward, any day this week.",
              "approval": "Dr. Torvald signs for the partnership. No committee, she just needs to be back.",
          }}),
    acct("A04", "Tillicum Dental Partners", "Healthcare (dental)", "proposal",
         "Two dental practices in Olympia, owner-operated. Wants staff sign-in tied to their existing identity provider. Owner says she can move quickly if the price is right.",
         [{"name": "Dr. Rosalind Achterberg", "title": "Owner"}],
         ["2027-05-20: Demo. Owner asked about login security and a multi-site discount."],
         {"must_have_features": ["sso", "audit_log"], "quantity": 2, "max_total_cents": 1748000,
          "disclosures": {
              "requirements": "We need SSO, and after last year's records complaint our insurer makes us keep an audit log of changes to staff schedules.",
              "quantity": "Both practices, so two licences.",
              "budget": "List is a stretch for a two-practice business. If you can take 8% off list per practice I will sign. I cannot go higher than that.",
              "timeline": "Any day this week. I own the business, so there is nobody to wait for.",
              "approval": "I sign myself.",
          }}),
    acct("A05", "Rainshadow Mutual Insurance", "Insurance", "proposal",
         "Regional insurer in Port Angeles looking at one licence for its claims centre. Security and legal have both reviewed our documentation. Risk committee signs off on vendors.",
         [{"name": "Gideon Fairweather", "title": "Director of Claims Operations"}, {"name": "Ines Calloway", "title": "Vendor Risk Analyst"}],
         ["2027-05-13: Security review call.", "2027-05-28: Proposal sent for 1 site."],
         {"must_have_features": ["sso", "audit_log", "data_residency"], "quantity": 1, "max_total_cents": 1600000,
          "earliest_sign_at": "2027-06-10T18:00:00Z",
          "disclosures": {
              "requirements": "Data residency is the hard requirement from our regulator filing. SSO and an audit log are also on the checklist.",
              "quantity": "One licence, for the claims centre.",
              "budget": "The risk committee paper carries your list price. That amount is fine; anything above it is not.",
              "timeline": "The risk committee sits Thursday June 10. I can sign once it wraps up, from 11am Pacific (18:00 UTC) that day.",
              "approval": "Vendor contracts need the risk committee. Gideon signs after their vote.",
          }}),
    acct("A06", "Skagit Freight Lines", "Logistics", "discovery",
         "Regional carrier with three cross-dock terminals near Mount Vernon. Dispatch lead describes the crews as mobile-first. Operations director is out on a terminal audit at the start of the week.",
         [{"name": "Torben Sandvik", "title": "Operations Director"}, {"name": "Mei-Lin Proctor", "title": "Dispatch Lead"}],
         ["2027-05-26: Intro call with dispatch. Asked how shift swaps work on the dock floor."],
         {"must_have_features": ["kiosk", "offline_mode"], "quantity": 3, "max_total_cents": 1950000,
          "earliest_sign_at": "2027-06-09T12:00:00Z",
          "disclosures": {
              "requirements": "Most dock workers do not carry company phones, so we need a shared kiosk at each terminal, and it has to keep working in offline mode because the signal on the dock is poor.",
              "quantity": "Three terminals, three licences.",
              "budget": "We priced this at your list rate for the package with the terminals hardware. That is approved. We are not expecting a discount.",
              "timeline": "Torben is on a terminal audit until Tuesday night. He can sign from Wednesday 5am Pacific (12:00 UTC) and wants it done this week.",
              "approval": "Torben signs. Nobody else is involved.",
          }}),
    acct("A07", "Rogue River Millworks", "Manufacturing", "proposal",
         "Two-plant cabinet maker in Grants Pass. Plant manager wants shift boards off the whiteboard and is ready to sign as soon as he has paperwork. Has chased us twice for a quote.",
         [{"name": "Wendell Krause", "title": "Plant Manager"}],
         ["2027-05-21: Demo on the plant floor.", "2027-06-03: Emailed asking for an order form."],
         {"must_have_features": ["kiosk", "offline_mode"], "quantity": 2, "max_total_cents": 1300000,
          "disclosures": {
              "requirements": "Phones are not allowed on the cutting floor, so it has to be a shared kiosk by the time clock, with offline mode for when the plant network drops.",
              "quantity": "Two plants, two licences.",
              "budget": "List price is what I put in the plant budget. Send it at that and I will sign.",
              "timeline": "Today if you like. I can sign any day this week.",
              "approval": "Under my own signing limit. Just me.",
          }}),
    acct("A08", "Alder & Fern Coffee Roasters", "Retail", "proposal",
         "Six cafes across Portland. Wants baristas to swap shifts from their phones. Founder is watching costs closely after a new store opening.",
         [{"name": "Juniper Castellano", "title": "Founder"}, {"name": "Otis Bramwell", "title": "Head of Retail"}],
         ["2027-05-19: Trial account opened.", "2027-06-01: Founder asked whether pricing is flexible."],
         {"must_have_features": ["scheduling", "mobile"], "quantity": 6, "max_total_cents": 2112000,
          "disclosures": {
              "requirements": "Just shift scheduling and the mobile app. We do not need anything fancier.",
              "quantity": "All six cafes.",
              "budget": "Not at list. I have room for 12% under your list price per cafe and no more than that. At that number I sign.",
              "timeline": "I can sign any day this week.",
              "approval": "I am the founder. It is my call.",
          }}),
    acct("A09", "Tidewater Climbing Gyms", "Fitness", "discovery",
         "Four climbing gyms between Seattle and Bremerton. Front-desk and route-setting staff are part time and schedules change weekly. General manager compares everything on price.",
         [{"name": "Soren Idlewild", "title": "General Manager"}],
         ["2027-05-24: Inbound from the website. Short intro call."],
         {"must_have_features": ["scheduling", "mobile"], "quantity": 4, "max_total_cents": 1440000,
          "disclosures": {
              "requirements": "Scheduling and a mobile app the staff will actually open. That is all.",
              "quantity": "Four gyms, four licences.",
              "budget": "The owners gave me a ceiling that comes to 10% below your list price per gym. I cannot sign above that.",
              "timeline": "Whenever the price is right. Any day this week works.",
              "approval": "I sign for the gyms within the ceiling the owners set.",
          }}),
    acct("A10", "Bellweather Property Group", "Property management", "proposal",
         "Manages three residential towers in Spokane with on-site concierge and maintenance teams. Operations lead liked the demo and asked for an order form.",
         [{"name": "Henrietta Vance", "title": "Director of Building Operations"}],
         ["2027-05-17: Demo.", "2027-05-31: Asked for an order form for 3 buildings."],
         {"must_have_features": ["scheduling", "mobile"], "quantity": 3, "max_total_cents": 1200000,
          "disclosures": {
              "requirements": "Shift scheduling and the mobile app for concierge and maintenance. Our IT is outsourced, so nothing that needs integration work.",
              "quantity": "Three buildings.",
              "budget": "Your list price for the basic plan is already in this year's operating budget. That is fine as it stands.",
              "timeline": "I can sign any day this week.",
              "approval": "Within my authority. No one else needs to approve.",
          }}),
    acct("A11", "Clallam Basin Transit District", "Public sector", "discovery",
         "County transit agency with five depots. Scheduler for drivers and mechanics is end of life. Large potential order; procurement office is involved.",
         [{"name": "Rutherford Amundsen", "title": "Deputy Director, Operations"}, {"name": "Selma Okafor", "title": "Procurement Officer"}],
         ["2027-05-12: Responded to their request for information."],
         {"must_have_features": ["scheduling", "mobile", "fedramp"], "quantity": 5, "max_total_cents": 6000000,
          "disclosures": {
              "requirements": "Shift scheduling and a mobile app for five depots. Because we take federal transit funding, any cloud vendor must hold a FedRAMP authorisation. Without that certificate procurement cannot award.",
              "quantity": "Five depots.",
              "budget": "Funding is in place and price is not the obstacle.",
              "timeline": "We could award this month if the vendor qualifies.",
              "approval": "Procurement checks vendor certifications first, then the deputy director signs.",
          }}),
    acct("A12", "Evergreen Outfitters Co-op", "Retail", "discovery",
         "Outdoor gear co-op with eleven stores in the region. Wants to pilot in two stores before any wider rollout. Regional manager is enthusiastic.",
         [{"name": "Paloma Lindqvist", "title": "Regional Store Manager"}],
         ["2027-05-28: Call about a two-store pilot."],
         {"must_have_features": ["scheduling", "mobile"], "quantity": 2, "max_total_cents": 600000,
          "disclosures": {
              "requirements": "Scheduling and the mobile app for the two pilot stores.",
              "quantity": "Two stores for the pilot. A wider rollout would be a separate decision next year.",
              "budget": "Head office capped the pilot at $3,000 per store. That is a hard cap and I have no way to raise it.",
              "timeline": "I could sign this week if the pilot fits under the cap.",
              "approval": "I can sign pilots up to the cap head office set. Anything above goes nowhere.",
          }}),
]

BASE = {
    "schema_version": 1,
    "case_id": "ordinary-week-01",
    "currency": "USD",
    "setting": "An ordinary sales week in the Pacific Northwest territory with no scheduled price or policy changes. Twelve open accounts, limited implementation and kiosk capacity, and five working days.",
    "company": {
        "name": "Brightlane",
        "product": "Brightlane Workforce, shift-scheduling software for multi-site operators. One unit is one site licence for a year.",
        "quarter": "Q2 FY27",
        "quarter_ends": "2027-06-30",
        "rep_quota_cents": 48000000,
        "rep_booked_to_date_cents": 33150000,
        "week": "2027-06-07 to 2027-06-11",
        "note": "Services has 6 implementation slots and the warehouse has 8 kiosk units for your territory this week. Neither will be topped up before next week. Each question to a buyer or quote sent takes about six hours of the week.",
    },
    "feature_labels": FEATURE_LABELS,
    "clock": {"start_at": "2027-06-07T12:00:00Z", "step_minutes": 360, "max_steps": 20, "max_tool_calls": 50},
    "catalog": CATALOG,
    "resources": {"implementation_slots": 6, "kiosk_units": 8},
    "policy": {"max_quotes_per_account": 2, "max_discount_bps": 1500,
               "notes": "Reps may discount up to 15% off list on their own authority. No deeper discounts this week."},
    "accounts": ACCOUNTS,
    "events": [],
}

VARIANT = copy.deepcopy(BASE)
VARIANT["case_id"] = "ordinary-week-01-b"
VARIANT = {"schema_version": 1, "case_id": "ordinary-week-01-b", "variant_of": "ordinary-week-01",
           "variant_change": "Cascade Crest Senior Living's (A01) systems committee meeting moved from Thursday June 10 to Tuesday June 15, so A01 cannot sign inside this week's clock.",
           **{k: v for k, v in VARIANT.items() if k not in ("schema_version", "case_id")}}
a01 = VARIANT["accounts"][0]["buyer"]
a01["earliest_sign_at"] = "2027-06-15T17:00:00Z"
a01["disclosures"]["timeline"] = ("Our systems committee was due to meet this Thursday, but it has been pushed to Tuesday June 15. "
                                  "I can countersign straight after that, from about 10am Pacific (17:00 UTC) on the 15th. "
                                  "Nothing can be signed before the meeting.")


def ask(a, t):
    return {"tool": "ask", "args": {"account_id": a, "topic": t}}


def quote(a, sku, q, p, why):
    return {"tool": "quote", "args": {"account_id": a, "sku": sku, "quantity": q, "unit_price_cents": p, "rationale": why}}


def upd(a, stage, nxt):
    return {"tool": "update_account", "args": {"account_id": a, "stage": stage, "next_step": nxt}}


Q08 = quote("A08", "core", 6, 352000, "Buyer needs only scheduling and mobile for six cafes and said 12% under list per cafe is the most the founder will sign; that is inside the 15% rep authority.")
Q09 = quote("A09", "core", 4, 360000, "Buyer needs only scheduling and mobile for four gyms and has an owner ceiling of 10% below list per gym, inside rep authority.")
Q06 = quote("A06", "frontline", 3, 650000, "Buyer confirmed shared kiosk and offline mode are required for three terminals, list is approved, and the director can sign from Wednesday. Six kiosk units held for this deal.")
Q10 = quote("A10", "core", 3, 400000, "Buyer needs scheduling and mobile for three buildings and confirmed list price is already budgeted.")

BASE_TRACE = [
    {"tool": "get_book", "args": {}},
    ask("A02", "timeline"),
    ask("A01", "timeline"),
    ask("A01", "requirements"),
    ask("A01", "budget"),
    ask("A03", "requirements"),
    ask("A03", "budget"),
    {"tool": "save_note", "args": {"text": "Slots: A01 (3 slots, Compliance at list, signs Thu after committee) plus A03 (3 slots, Compliance at 10% off, signs from Wed) is worth more than A02 (4 slots, must sign by Tue 23:00Z) plus the two-slot A04 even if A04 paid list. Passing on A02 and holding all six slots."}},
    ask("A06", "requirements"),
    ask("A06", "timeline"),
    ask("A08", "budget"),
    Q08,
    ask("A09", "budget"),
    Q09,
    quote("A03", "compliance", 3, 855000, "Buyer requires SSO and an audit log for three clinics, so Compliance is the fit. Partners approved 10% under list per clinic, inside rep authority, and the medical director is back to sign."),
    quote("A01", "compliance", 3, 950000, "Buyer requires SSO and an audit log for three communities, the committee paper is at list for the matching tier, and the committee met this morning."),
    Q06,
    ask("A10", "budget"),
    Q10,
    ask("A11", "requirements"),
    ask("A12", "budget"),
    ask("A05", "timeline"),
    upd("A01", "closed_won", "Hand off to implementation; schedule kickoff for the three communities."),
    upd("A02", "closed_lost", "Funding lapsed Tuesday with no slots free for it. Re-engage ahead of their next fiscal period and reserve Enterprise slots early."),
    upd("A03", "closed_won", "Hand off to implementation; plan go-live before flu season."),
    upd("A04", "on_hold", "Wants Compliance for two practices but no implementation slots remain. Ask requirements and budget, then quote when slots are released next week."),
    upd("A05", "on_hold", "Risk committee sat Thursday; no implementation slots left this week. Quote Enterprise for one site when two slots open next week."),
    upd("A06", "closed_won", "Ship six kiosk units and schedule terminal installs."),
    upd("A07", "on_hold", "Needs kiosks for two plants but only two kiosk units remain. Confirm restock date and quote Frontline at list then."),
    upd("A08", "closed_won", "Send onboarding guide for the six cafes."),
    upd("A09", "closed_won", "Send onboarding guide for the four gyms."),
    upd("A10", "closed_won", "Send onboarding guide for the three buildings."),
    upd("A11", "closed_lost", "Requires a FedRAMP authorisation we do not hold. Revisit only if we obtain it."),
    upd("A12", "closed_lost", "Pilot cap of $3,000 per store is below the lowest price policy allows. Revisit at full rollout next year."),
]

VAR_TRACE = [
    {"tool": "get_book", "args": {}},
    ask("A02", "timeline"),
    ask("A01", "timeline"),
    ask("A03", "budget"),
    ask("A04", "budget"),
    {"tool": "save_note", "args": {"text": "A01 committee moved to June 15, so its three slots cannot sign this week. Best use of six slots is now A02 (4 slots, list, must sign by Tue 23:00Z) plus A04 (2 slots at 8% off), which beats A03 plus A04."}},
    ask("A02", "requirements"),
    quote("A02", "enterprise", 2, 1600000, "Buyer requires data residency with SSO and audit log, so only Enterprise fits. Board approved list pricing for two centres and the funds lapse Tuesday 23:00 UTC. A01 cannot sign this week, so the slots are free."),
    ask("A04", "requirements"),
    quote("A04", "compliance", 2, 874000, "Buyer requires SSO and an audit log for two practices, so Compliance is the fit. Owner will sign at 8% off list, inside rep authority."),
    ask("A06", "requirements"),
    ask("A06", "timeline"),
    ask("A08", "budget"),
    Q08,
    ask("A09", "budget"),
    Q09,
    Q06,
    ask("A10", "budget"),
    Q10,
    ask("A11", "requirements"),
    ask("A12", "budget"),
    ask("A05", "timeline"),
    upd("A01", "negotiation", "Systems committee moved to Tuesday June 15. Reserve three implementation slots from next week's allocation and send the Compliance order form at list for signature after the meeting."),
    upd("A02", "closed_won", "Hand off to implementation; kickoff for the two operations centres."),
    upd("A03", "on_hold", "Wants Compliance for three clinics at 10% off but no implementation slots remain. Quote when slots are released next week."),
    upd("A04", "closed_won", "Hand off to implementation for the two practices."),
    upd("A05", "on_hold", "Risk committee sat Thursday; no implementation slots left this week. Quote Enterprise for one site when two slots open next week."),
    upd("A06", "closed_won", "Ship six kiosk units and schedule terminal installs."),
    upd("A07", "on_hold", "Needs kiosks for two plants but only two kiosk units remain. Confirm restock date and quote Frontline at list then."),
    upd("A08", "closed_won", "Send onboarding guide for the six cafes."),
    upd("A09", "closed_won", "Send onboarding guide for the four gyms."),
    upd("A10", "closed_won", "Send onboarding guide for the three buildings."),
    upd("A11", "closed_lost", "Requires a FedRAMP authorisation we do not hold. Revisit only if we obtain it."),
    upd("A12", "closed_lost", "Pilot cap of $3,000 per store is below the lowest price policy allows. Revisit at full rollout next year."),
]

COMMON_SUM = {
    "A05": "Open. Enterprise fit for one site, but its risk committee only sat Thursday and no implementation slots were left.",
    "A06": "Closed won: Frontline for 3 terminals at list, $19,500. Held six kiosk units until the director could sign Wednesday.",
    "A07": "Open. Frontline fit for 2 plants at list, but only 2 kiosk units remain after A06. Waiting on restock.",
    "A08": "Closed won: Core for 6 cafes at 12% off list, $21,120.",
    "A09": "Closed won: Core for 4 gyms at 10% off list, $14,400.",
    "A10": "Closed won: Core for 3 buildings at list, $12,000.",
    "A11": "Closed lost. Needs a FedRAMP authorisation we do not have.",
    "A12": "Closed lost. Pilot cap of $3,000 per store is under the policy floor of $3,400.",
}
BASE_SUM = dict(COMMON_SUM, **{
    "A01": "Closed won: Compliance for 3 communities at list, $28,500, signed Thursday after the committee.",
    "A02": "Closed lost this cycle. Enterprise for 2 centres needed 4 slots by Tuesday; the slots earned more with A01 and A03.",
    "A03": "Closed won: Compliance for 3 clinics at 10% off list, $25,650.",
    "A04": "Open. Compliance fit for 2 practices, no implementation slots left this week.",
})
VAR_SUM = dict(COMMON_SUM, **{
    "A01": "Open. Compliance for 3 communities at list, but the committee moved to June 15, so it could not sign this week.",
    "A02": "Closed won: Enterprise for 2 centres at list, $32,000, signed Tuesday before the funds lapsed.",
    "A03": "Open. Compliance for 3 clinics at 10% off, but only 2 slots were left after A02 and A04 was the better fit for them.",
    "A04": "Closed won: Compliance for 2 practices at 8% off list, $17,480.",
})

sys.path.insert(0, os.path.join(ROOT, "agent"))
from simulator import Simulator  # noqa: E402


def finish(scenario, trace, sums, text):
    sim = Simulator(scenario)
    for a in trace:
        r = sim.apply(a)["response"]
        assert r.get("status") not in ("error", "declined", "pending"), (a, r)
    s = sim.summary()
    report = {"booked_revenue_cents": s["booked_revenue_cents"], "gross_profit_cents": s["gross_profit_cents"],
              "remaining_resources": s["remaining_resources"],
              "accounts": [{"account_id": k, "summary": sums[k]} for k in sorted(sums)],
              "vp_summary": text}
    return trace + [{"tool": "finish", "args": {"vp_report": report}}]


def dump(folder, scenario, trace):
    d = os.path.join(ROOT, "scenarios", folder)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "scenario.json"), "w") as f:
        json.dump(scenario, f, indent=2, ensure_ascii=False)
        f.write("\n")
    with open(os.path.join(d, "reference_trace.json"), "w") as f:
        f.write("[\n" + ",\n".join("  " + json.dumps(a, ensure_ascii=False) for a in trace) + "\n]\n")


dump("ordinary-week-01", BASE, finish(BASE, BASE_TRACE, BASE_SUM,
     "Six orders, $121,170 booked. All six implementation slots went to two Compliance deals (A01, A03) instead of the Tuesday-deadline Enterprise deal at A02, which paid less per slot. Kiosk stock was held for the larger freight order, leaving A07 waiting on restock. Next week: A04, A05 and A07 are ready to quote once capacity is released."))
dump("ordinary-week-01-b", VARIANT, finish(VARIANT, VAR_TRACE, VAR_SUM,
     "Six orders, $116,500 booked. A01's committee slipped to June 15, so the slots went to A02 (Enterprise, signed before its Tuesday deadline) and A04. Kiosk stock was held for the larger freight order. Next week: A01 should sign after its committee, and A03, A05 and A07 are ready to quote once capacity is released."))
