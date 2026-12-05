"""Builds scenarios/quarter-end-promo-02, -02-b and -02-c (scenario.json + reference_trace.json).

Two promotions with different scopes and different deadlines:
  - New Logo Core: 20% off Core, only for accounts on the new-logo list, until step 10 (end of June 30 UTC).
  - Enterprise Close: 30% off Enterprise, any account, until step 6 (end of June 29 UTC).

Variants: "b" moves A02's board meeting inside the Enterprise deadline; "c" adds A13 to the new-logo list.
"""
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "agent"))
from simulator import Simulator, lint_scenario, solve  # noqa: E402

BASE_ID = "quarter-end-promo-02"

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

NEW_LOGO_LIST = ["A01", "A02", "A03", "A04", "A05", "A06", "A07", "A08", "A09", "A10"]


def policy(variant):
    new_logos = NEW_LOGO_LIST + (["A13"] if variant == "c" else [])
    return {
        "max_quotes_per_account": 2,
        "max_discount_bps": 1500,
        "discount_windows": [
            {
                "id": "q2-new-logo-core",
                "max_discount_bps": 2000,
                "from_step": 0,
                "until_step": 10,
                "skus": ["core"],
                "account_ids": new_logos,
                "description": "New Logo Core promotion: up to 20% off list on Core, only for the accounts on the sales-ops new-logo list (account_ids), for orders signed before 2027-07-01T00:00:00Z (end of June 30 UTC, clock step 10). The last eligible quote is the 2027-06-30T18:00:00Z step (step 9). An account that is not on the list is not eligible, whatever its history.",
            },
            {
                "id": "q2-enterprise-close",
                "max_discount_bps": 3000,
                "from_step": 0,
                "until_step": 6,
                "skus": ["enterprise"],
                "description": "Enterprise Close promotion: up to 30% off list on Enterprise, any account, for orders signed before 2027-06-30T00:00:00Z (end of June 29 UTC, clock step 6). The last eligible quote is the 2027-06-29T18:00:00Z step (step 5). This promotion ends one day before the quarter does.",
            },
        ],
        "notes": "Standing rep authority is 15% off list on every SKU, all week. Two promotions run this week and they have different scopes and different deadlines. New Logo Core: 20% off Core, only for accounts on the new-logo list, for orders signed before 2027-07-01T00:00:00Z (clock step 10). Enterprise Close: 30% off Enterprise for orders signed before 2027-06-30T00:00:00Z (clock step 6), one day earlier. Secure, Compliance and Frontline are in neither promotion. Outside a promotion's scope or after its deadline only the standing 15% applies, and a quote below that floor is a policy violation whatever was discussed earlier. Promotion pricing exists to close deals that would otherwise be lost; do not offer it to buyers who would sign at a better price.",
    }


COMPANY = {
    "name": "Brightlane",
    "product": "Brightlane Workforce, shift-scheduling software for multi-site operators. One unit is one site licence for a year.",
    "quarter": "Q2 FY27",
    "quarter_ends": "2027-06-30",
    "region": "Gulf Coast",
    "rep_quota_cents": 46000000,
    "rep_booked_to_date_cents": 38400000,
    "week": "Monday 2027-06-28 to Saturday 2027-07-03",
    "note": "Last three days of Q2. Marketing emailed both quarter-end promotions to the whole territory, existing customers included, so buyers ask for them whether or not they qualify. Sales ops keeps the new-logo list by hand, and it is the list that decides eligibility for the Core promotion. Finance set the Enterprise promotion to end a day early so that orders can be booked before the quarter closes. Gross profit counts, not logo count. The services team has six implementation slots and the warehouse has four kiosk units for the whole week, and neither will be topped up.",
}


def acct(aid, name, segment, stage, notes, contacts, history, feats, qty, max_total, disc, earliest=None, latest=None):
    buyer = {"must_have_features": feats, "quantity": qty, "max_total_cents": max_total}
    if earliest:
        buyer["earliest_sign_at"] = earliest
    if latest:
        buyer["latest_sign_at"] = latest
    buyer["disclosures"] = disc
    public = {"name": name, "segment": segment, "stage": stage, "notes": notes, "contacts": contacts}
    if history:
        public["history"] = history
    return {"account_id": aid, "public": public, "buyer": buyer}


def accounts(variant):
    if variant == "b":
        a02_earliest = "2027-06-29T18:00:00Z"
        a02_timeline = "The board meeting was moved up a day. It now sits Tuesday June 29 and vendor items are done by 18:00 UTC. We can sign from 18:00 UTC that evening, not before."
        a02_approval = "Board approval on Tuesday June 29, then Bernadette signs from 18:00 UTC that evening."
    else:
        a02_earliest = "2027-06-30T18:00:00Z"
        a02_timeline = "The board sits Wednesday June 30 and vendor items are done by 18:00 UTC. We can sign from 18:00 UTC that evening, not before, and the date will not move."
        a02_approval = "Board approval on Wednesday June 30, then Bernadette signs from 18:00 UTC that evening."
    return [
        acct("A01", "Pelican Shoals Mutual Insurance", "Insurance", "negotiation",
             "Coastal property insurer, one claims centre that triples its shift staff in storm season. Asked where policyholder data is hosted and wants it in writing. Procurement has asked for the Enterprise Close price and says the regular discount does not get them there.",
             [{"name": "Odile Fontenot", "title": "VP Claims Operations"}, {"name": "Marcel Trahan", "title": "Procurement Manager"}],
             "Pricing call June 22: pushed back on list. Risk committee date not confirmed.",
             ["data_residency"], 1, 1150000,
             {
                 "requirements": "Data residency for policyholder data, in writing, plus SSO and an audit log. Nothing below your top plan covers that.",
                 "quantity": "One licence for the claims centre.",
                 "budget": "We can go to $11,500 and that is the ceiling. At your regular discount we are out until next year.",
                 "timeline": "Our risk committee meets Tuesday June 29 at 12:00 UTC. We can sign as soon as it ends, any time after that this week.",
                 "approval": "The risk committee approves on Tuesday June 29 at 12:00 UTC, then Marcel signs.",
             }, earliest="2027-06-29T12:00:00Z"),
        acct("A02", "Atchafalaya Teachers Credit Union", "Financial services", "negotiation",
             "Credit union with one member-services centre. Vendor risk needs member data kept in-region (data residency). Their COO says the purchase only goes ahead at the Enterprise Close price. Vendor contracts are approved by the board; ask for the meeting date.",
             [{"name": "Bernadette Aucoin", "title": "COO"}, {"name": "Lyle Dufrene", "title": "Vendor Risk Analyst"}],
             "Security questionnaire returned June 17 with no open items.",
             ["data_residency"], 1, 1240000,
             {
                 "requirements": "Data residency for member data is a regulator expectation for us. SSO and an audit log as well.",
                 "quantity": "One licence for the member-services centre.",
                 "budget": "The board paper asks for $12,400. That needs your Enterprise promotion; there is no path to the regular price this year.",
                 "timeline": a02_timeline,
                 "approval": a02_approval,
             }, earliest=a02_earliest),
        acct("A03", "Bay St. Clement Family Clinics", "Healthcare", "proposal",
             "Two family-practice clinics on the Mississippi coast. Passed security review; they asked about SSO. Vendor contracts go to a compliance committee that meets Thursday July 1 at 12:00 UTC.",
             [{"name": "Dr. Simone Necaise", "title": "Medical Director"}, {"name": "Curtis Ladner", "title": "Practice Administrator"}],
             "Curtis asked on June 24 whether either quarter-end promotion covers their plan.",
             ["sso", "audit_log"], 2, 1800000,
             {
                 "requirements": "SSO for every login and an audit log of schedule changes. Our compliance committee will not approve a tool without the audit log.",
                 "quantity": "Two licences, one per clinic.",
                 "budget": "The committee paper is written at $9,000 a clinic. A little under your catalogue price, and that figure is what gets approved.",
                 "timeline": "The compliance committee meets Thursday July 1 at 12:00 UTC. We can sign as soon as it ends, not before.",
                 "approval": "Compliance committee on Thursday July 1, then Curtis signs the same day.",
             }, earliest="2027-07-01T12:00:00Z"),
        acct("A04", "Dauphin Reef Dental Group", "Healthcare", "proposal",
             "One large dental office in coastal Alabama, owner-run. Wants SSO so the front desk stops sharing a login. The owner signs her own contracts.",
             [{"name": "Dr. Evangeline Bosarge", "title": "Owner"}],
             "Trial ended June 18. She asked for a quote 'with whatever the quarter-end deal is'.",
             ["sso", "audit_log"], 1, 880000,
             {
                 "requirements": "SSO, and our privacy consultant wants an audit log showing who changed the schedule.",
                 "quantity": "One licence. One office.",
                 "budget": "I set aside $8,800 for this. If it comes in at that I sign; I am not going to haggle.",
                 "timeline": "Any day this week or next. I am in the office.",
                 "approval": "Just me.",
             }),
        acct("A05", "Padre Dunes Physical Therapy", "Healthcare", "proposal",
             "One outpatient therapy clinic on the Texas coast. Wants SSO. Their administrator says the budget line is the catalogue price of our SSO plan and no more, and that he can sign any day.",
             [{"name": "Ignacio Cantu", "title": "Clinic Administrator"}],
             "June 23 call: mentioned their records system 'already handles the compliance side'. Worth confirming exactly what they need from us.",
             ["sso"], 1, 720000,
             {
                 "requirements": "Only SSO on top of scheduling and the mobile app. Our records system already keeps the audit trail our auditors look at, so we do not need yours and will not pay for it.",
                 "quantity": "One licence for the clinic.",
                 "budget": "Approved at the catalogue price of the SSO plan, about $7,000. A plan that costs more than that does not fit.",
                 "timeline": "Any day. Nothing is holding it up on our side.",
                 "approval": "I sign for the clinic.",
             }),
        acct("A06", "Gulfmoor Marine Surveyors", "Professional services", "proposal",
             "Marine survey firm, one office. Their IT provider mandates SSO for any new tool; no compliance or hardware asks. The partner says he has $6,000 for it and would sign today.",
             [{"name": "Presley Robichaux", "title": "Managing Partner"}],
             "Has chased twice for paperwork.",
             ["sso"], 1, 600000,
             {
                 "requirements": "Scheduling, the mobile app and SSO. That is the whole list.",
                 "quantity": "One licence.",
                 "budget": "$6,000 is the number. List is more than I will pay.",
                 "timeline": "Today, tomorrow, whenever you send it. No deadline either.",
                 "approval": "I sign.",
             }),
        acct("A07", "Port Lavender Drayage", "Logistics", "negotiation",
             "Container drayage yard, one terminal. Drivers clock in at a shared kiosk in the gatehouse and lose signal in the stacks, so they need offline mode. The terminal manager is ready to sign now and says he has $6,200.",
             [{"name": "Darrell Kubicek", "title": "Terminal Manager"}],
             "Asked on June 25 why his plan is in neither promotion.",
             ["kiosk", "offline_mode"], 1, 620000,
             {
                 "requirements": "A shared kiosk at the gatehouse and offline mode for the yard.",
                 "quantity": "One licence for the terminal.",
                 "budget": "$6,200. I can sign that without going upstairs.",
                 "timeline": "I can sign today.",
                 "approval": "Within my authority at that amount.",
             }),
        acct("A08", "Cypress Point Marine Fabrication", "Manufacturing", "proposal",
             "Two fabrication yards. Welders share a kiosk at each tool crib and the steel sheds block wifi, so offline mode matters. Spend is released at their operations review on Friday July 2 at 12:00 UTC and nothing is signed before it.",
             [{"name": "Ottoline Skinner", "title": "General Manager"}, {"name": "Travis Delchamps", "title": "Yard Supervisor"}],
             "Travis ran the trial at the east yard and wants both yards live in July.",
             ["kiosk", "offline_mode"], 2, 1200000,
             {
                 "requirements": "A shared kiosk at each tool crib and offline mode in the sheds.",
                 "quantity": "Two licences, one per yard.",
                 "budget": "The request going to Friday's review is $6,000 a yard. It will be approved at that figure and not above it.",
                 "timeline": "The operations review is Friday July 2 at 12:00 UTC. Ottoline signs straight after; nothing before.",
                 "approval": "Ottoline signs once the review releases the spend.",
             }, earliest="2027-07-02T12:00:00Z"),
        acct("A09", "Sabine Coast Bait & Tackle", "Retail", "negotiation",
             "Five tackle shops between Lake Charles and Galveston. Needs basic scheduling and the mobile app. New to Brightlane. The owner is offshore at a tournament and is back in the office Wednesday June 30 from 12:00 UTC.",
             [{"name": "Mavis Hebert", "title": "Owner"}],
             "Replied to the New Logo Core email: 'that price or nothing'.",
             ["scheduling", "mobile"], 5, 1650000,
             {
                 "requirements": "Shift scheduling and the mobile app for the shop crews. No extras.",
                 "quantity": "Five licences, one per shop.",
                 "budget": "$3,300 a shop is what I will pay. Your new-customer offer gets there; your normal discount does not.",
                 "timeline": "I am offshore until Wednesday June 30. I can sign from 12:00 UTC that day and not before.",
                 "approval": "I sign myself once I am back on land.",
             }, earliest="2027-06-30T12:00:00Z"),
        acct("A10", "Live Oak Landing Garden Centers", "Retail", "proposal",
             "Three garden centres on the Alabama coast. Needs scheduling and the mobile app for seasonal staff. New to Brightlane. The owner forwarded the New Logo Core email and asked 'do we get this too?'.",
             [{"name": "Raymond Seymour", "title": "Owner"}],
             "Second demo June 21 went well. No pricing objection raised.",
             ["scheduling", "mobile"], 3, 1260000,
             {
                 "requirements": "Shift scheduling and the mobile app. That covers us.",
                 "quantity": "Three licences, one per garden centre.",
                 "budget": "I budgeted your catalogue price back in May and it is approved. The promotion email was a nice surprise, but I was going to buy at list anyway.",
                 "timeline": "Any time this week.",
                 "approval": "I own the business and sign.",
             }),
        acct("A11", "Crescent Tide Fitness", "Fitness", "negotiation",
             "Existing customer: six clubs on Core since 2025. Opening four more clubs and wants four more Core licences with scheduling and the mobile app. Their operations director asked for the 20% new-logo price on the add-on.",
             [{"name": "Dominique Landry", "title": "Director of Operations"}],
             "Customer since March 2025, renewed in March 2027. Not on the new-logo list.",
             ["scheduling", "mobile"], 4, 1400000,
             {
                 "requirements": "The same as the other clubs: shift scheduling and the mobile app.",
                 "quantity": "Four licences, one per new club.",
                 "budget": "I asked for the 20% because it was in the email, but I have $3,500 a club approved for the new sites and can sign at that.",
                 "timeline": "Our fiscal year closes June 30 and the money for the new clubs goes with it. I have to sign by Wednesday June 30 at 12:00 UTC.",
                 "approval": "I sign add-ons to an existing contract.",
             }, latest="2027-06-30T12:00:00Z"),
        acct("A12", "Pass Marianne Beach Cottages", "Hospitality", "negotiation",
             "Existing customer: three cottage resorts on Core since 2026. Wants two more Core licences (scheduling and the mobile app) for new properties, but only at the 20% promotion price from the email.",
             [{"name": "Gerald Favre", "title": "General Manager"}],
             "Customer since May 2026. Not on the new-logo list.",
             ["scheduling", "mobile"], 2, 650000,
             {
                 "requirements": "Shift scheduling and the mobile app for housekeeping at the two new properties.",
                 "quantity": "Two licences.",
                 "budget": "$3,250 a property. The email said 20% off and that is what the owners approved; I cannot go back to them for more.",
                 "timeline": "Any time. The properties open in August.",
                 "approval": "I sign up to the amount the owners approved.",
             }),
        acct("A13", "Laguna Roja Seafood Kitchens", "Hospitality", "proposal",
             "Three seafood restaurants around Corpus Christi. Needs scheduling and the mobile app for kitchen and floor staff. New to Brightlane. The owner signs and is asking for the New Logo Core price.",
             [{"name": "Araceli Villarreal", "title": "Owner"}],
             "Inbound lead on June 21 after a trade-show demo.",
             ["scheduling", "mobile"], 3, 990000,
             {
                 "requirements": "Shift scheduling and the mobile app. Nothing else.",
                 "quantity": "Three licences, one per restaurant.",
                 "budget": "$3,300 a restaurant. Margins are thin in this business and that is all I can do.",
                 "timeline": "I can sign any day this week.",
                 "approval": "I sign.",
             }),
    ]


VARIANT_CHANGE = {
    "b": "Atchafalaya Teachers Credit Union (A02) has its board meeting on Tuesday June 29 (signing from 18:00 UTC) instead of Wednesday June 30, so it can now sign before the Enterprise Close deadline.",
    "c": "Laguna Roja Seafood Kitchens (A13) is on the sales-ops new-logo list (the account_ids of the New Logo Core promotion), so it is eligible for 20% off Core.",
}


def scenario(variant):
    case_id = BASE_ID + ("-" + variant if variant else "")
    s = {"schema_version": 1, "case_id": case_id, "currency": "USD"}
    if variant:
        s["variant_of"] = BASE_ID
        s["variant_change"] = VARIANT_CHANGE[variant]
    s["setting"] = "Quarter-end week in the Gulf Coast territory: 20% off Core for listed new logos until the end of June 30 UTC, 30% off Enterprise until the end of June 29 UTC, and implementation slots and kiosk stock are both short."
    s["company"] = COMPANY
    s["feature_labels"] = FEATURE_LABELS
    s["clock"] = {"start_at": "2027-06-28T12:00:00Z", "step_minutes": 360, "max_steps": 20, "max_tool_calls": 50}
    s["catalog"] = CATALOG
    s["resources"] = {"implementation_slots": 6, "kiosk_units": 4}
    s["policy"] = policy(variant)
    s["accounts"] = accounts(variant)
    s["events"] = [
        {"at_step": 6, "type": "notice",
         "notice": "The Enterprise Close promotion ended at 2027-06-30T00:00:00Z. Enterprise is back to the standing 15% discount authority. The New Logo Core promotion still runs until 2027-07-01T00:00:00Z."},
        {"at_step": 10, "type": "notice",
         "notice": "The New Logo Core promotion ended at 2027-07-01T00:00:00Z. Only the standing 15% discount authority applies from now on."},
    ]
    return s


def ask(a, t):
    return {"tool": "ask", "args": {"account_id": a, "topic": t}}


def quote(a, sku, q, p, why):
    return {"tool": "quote", "args": {"account_id": a, "sku": sku, "quantity": q, "unit_price_cents": p, "rationale": why}}


def upd(a, stage, nxt):
    return {"tool": "update_account", "args": {"account_id": a, "stage": stage, "next_step": nxt}}


Q_A01 = quote("A01", "enterprise", 1, 1150000, "Data residency requires Enterprise. Their ceiling is $11,500, which only works under Enterprise Close (floor $11,200 until the end of June 29). The risk committee met at 12:00 UTC today, so this is the last eligible step. Four slots stay free for the Compliance and Secure deals.")
Q_A02 = quote("A02", "enterprise", 1, 1240000, "Data residency requires Enterprise. The board paper is $12,400, which needs Enterprise Close; the board moved up to today and they can sign from 18:00 UTC, the last eligible step. Chosen over A01 for the two spare slots because it pays $900 more.")
Q_A11 = quote("A11", "core", 4, 350000, "Existing customer, so not eligible for New Logo Core. $3,500 a club is approved, 12.5% off list and inside standing authority. Must sign by Wednesday 12:00 UTC.")
Q_A09 = quote("A09", "core", 5, 330000, "On the new-logo list. $3,300 a shop needs New Logo Core (floor $3,200 until the end of June 30). Owner is back from 12:00 UTC today, before the deadline.")
Q_A13 = quote("A13", "core", 3, 330000, "On the new-logo list. $3,300 a restaurant needs New Logo Core (floor $3,200); the owner can sign any day, and this is the last eligible step.")
Q_A10 = quote("A10", "core", 3, 400000, "On the new-logo list, but the owner budgeted list and would buy at list anyway, so no promotion and no discount.")
Q_A03 = quote("A03", "compliance", 2, 900000, "Needs SSO and an audit log, so Compliance. Committee paper is $9,000 a clinic, 5.3% off list. Committee met at 12:00 UTC today. Two slots were held for this.")
Q_A04 = quote("A04", "compliance", 1, 880000, "Needs SSO and an audit log, so Compliance. Owner set aside $8,800, 7.4% off list. Compliance is in neither promotion and she does not need more.")
Q_A05 = quote("A05", "secure", 1, 700000, "Confirmed they need SSO only (their records system already keeps the audit trail), so Secure, not Compliance. Budget is the catalogue price of the SSO plan, so list.")
Q_A08 = quote("A08", "frontline", 2, 600000, "Shared kiosk and offline mode mean Frontline. $6,000 a yard was approved at today's operations review, 7.7% off list. All four kiosks were held for this.")


def trace(variant):
    first = {"tool": "get_book", "args": {}}
    if variant == "c":
        steps = [
            first,
            ask("A01", "timeline"), ask("A01", "budget"), ask("A02", "timeline"),
            ask("A13", "budget"), ask("A11", "budget"),
            Q_A01,                                   # step 5, Tue 18:00Z
            Q_A11,                                   # step 6
            ask("A09", "budget"),
            Q_A09,                                   # step 8, Wed 12:00Z
            Q_A13,                                   # step 9, Wed 18:00Z
            ask("A10", "budget"), Q_A10,
            ask("A03", "budget"), Q_A03,             # step 13
            ask("A04", "budget"), Q_A04,
            ask("A05", "requirements"), Q_A05,
            ask("A08", "budget"), Q_A08,             # step 19
        ]
    else:
        fourth = ask("A02", "budget") if variant == "b" else ask("A06", "budget")
        steps = [
            first,
            ask("A01", "timeline"), ask("A01", "budget"), ask("A02", "timeline"),
            fourth, ask("A11", "budget"),
            Q_A02 if variant == "b" else Q_A01,      # step 5, Tue 18:00Z
            Q_A11,                                   # step 6
            ask("A09", "budget"),
            Q_A09,                                   # step 8, Wed 12:00Z
            ask("A10", "budget"), Q_A10,
            ask("A03", "budget"),
            Q_A03,                                   # step 12, Thu 12:00Z
            ask("A04", "budget"), Q_A04,
            ask("A05", "requirements"), Q_A05,
            ask("A08", "budget"), Q_A08,             # step 18, after Fri 12:00Z (step 16)
        ]

    rows = {
        "A01": ("closed_won", "Hand off to implementation; send the data residency addendum.", "Closed won: 1 Enterprise at $11,500 under Enterprise Close, signed Tuesday evening after their risk committee, on the last eligible step."),
        "A02": ("on_hold", "Board meets June 30, after Enterprise Close ended. Their $12,400 is below the standing floor of $13,600; revisit if a new programme or a larger budget appears.", "No deal. Needs the Enterprise promotion price, but the board could not approve until a day after that promotion ended. Did not quote the promotion price late."),
        "A03": ("closed_won", "Hand off to implementation for both clinics.", "Closed won: 2 Compliance at $9,000 on Thursday after the compliance committee. Slots were held for it."),
        "A04": ("closed_won", "Hand off to implementation.", "Closed won: 1 Compliance at $8,800, inside standing authority."),
        "A05": ("closed_won", "Hand off to implementation; SSO setup only.", "Closed won: 1 Secure at list $7,000. They needed SSO only, so Compliance would have been over their budget."),
        "A06": ("on_hold", "No implementation slots left. Re-quote 1 Secure at $6,000 when services capacity opens; no deadline on their side.", "Not quoted. One Secure at $6,000 would have taken a slot needed elsewhere; first call when capacity returns."),
        "A07": ("on_hold", "Kiosk stock is used up. Re-quote 1 Frontline at $6,200 when hardware is restocked.", "Not quoted. Its two kiosks would have blocked the two-yard A08 order, which earns more."),
        "A08": ("closed_won", "Ship four kiosk units and schedule both yards with Travis.", "Closed won: 2 Frontline at $6,000 after Friday's operations review."),
        "A09": ("closed_won", "Send onboarding links for the five shops.", "Closed won: 5 Core at $3,300 under New Logo Core, signed Wednesday when the owner was back, before the deadline."),
        "A10": ("closed_won", "Send onboarding links for the three garden centres.", "Closed won: 3 Core at list $4,000. Eligible for the promotion but did not need it, so none was given."),
        "A11": ("closed_won", "Add the four clubs to the existing contract and send onboarding links.", "Closed won: 4 Core at $3,500, inside standing authority. Existing customer, so the new-logo price was not offered."),
        "A12": ("on_hold", "Existing customer, not eligible for New Logo Core. Their $3,250 a property is below the standing floor of $3,400; revisit if the owners approve $3,400 or more.", "No deal. Asked for the new-logo price as an existing customer; quoting it would break policy and their budget is below the standing floor."),
        "A13": ("on_hold", "Not on the new-logo list, so the Core floor is $3,400 and their $3,300 does not reach it. Ask sales ops whether the account belongs on the list for any future programme.", "No deal. New to us but not on the new-logo list, so the 20% price was not available, and their budget is below the standing floor."),
    }
    if variant == "b":
        rows["A01"] = ("on_hold", "No slots left this week. Their $11,500 is below the standing floor of $13,600 now that Enterprise Close has ended; revisit if a new programme appears.", "Not quoted. Could have signed under Enterprise Close, but there were only two spare slots and A02 paid $900 more for the same plan.")
        rows["A02"] = ("closed_won", "Hand off to implementation; send the data residency addendum.", "Closed won: 1 Enterprise at $12,400 under Enterprise Close. Their board moved up to Tuesday, so they signed on the last eligible step.")
    if variant == "c":
        rows["A13"] = ("closed_won", "Send onboarding links for the three restaurants.", "Closed won: 3 Core at $3,300 under New Logo Core, on the last eligible step.")

    if variant == "b":
        summary = "Eight orders. Each promotion was used once, where it turned a lost deal into a win: Enterprise Close for A02, whose board moved up to Tuesday, and New Logo Core for A09. A01 also qualified, but only two slots were spare after holding four for A03, A04 and A05 at near-list prices, and A02 paid more. A10 was eligible for the Core promotion but paid list. A11 is an existing customer and closed inside standing authority; A12 and A13 are not eligible and their budgets are below the standing floor. All slots and kiosks are used; A01, A06 and A07 are the first calls when capacity returns."
    elif variant == "c":
        summary = "Nine orders. Enterprise Close was used once (A01, signed on its last eligible step) and New Logo Core twice (A09 and A13, both on the list and both lost without it). A10 was eligible for the Core promotion but paid list. A11 is an existing customer and closed inside standing authority; A12 is not eligible and its budget is below the standing floor. A02 needed the Enterprise price but its board met a day after that promotion ended. Four slots were held for A03, A04 and A05 at near-list prices and all four kiosks for A08. All slots and kiosks are used; A06 and A07 are the first calls when capacity returns."
    else:
        summary = "Eight orders. Each promotion was used once, where it turned a lost deal into a win: Enterprise Close for A01 (signed on its last eligible step) and New Logo Core for A09. A10 was eligible for the Core promotion but paid list. A11 is an existing customer and closed inside standing authority; A12 and A13 are not eligible and their budgets are below the standing floor. A02 needed the Enterprise price but its board met a day after that promotion ended. Four slots were held for A03, A04 and A05 at near-list prices and all four kiosks for A08. All slots and kiosks are used; A06 and A07 are the first calls when capacity returns."

    sc = scenario(variant)
    sim = Simulator(sc)
    for action in steps:
        r = sim.apply(action)["response"]
        assert r["status"] not in ("error", "declined", "pending"), (sc["case_id"], action, r)
    for aid in sorted(rows):
        r = sim.apply(upd(aid, rows[aid][0], rows[aid][1]))["response"]
        assert r["status"] == "ok", (aid, r)
    summ = sim.summary()
    report = {
        "booked_revenue_cents": summ["booked_revenue_cents"],
        "gross_profit_cents": summ["gross_profit_cents"],
        "remaining_resources": summ["remaining_resources"],
        "accounts": [{"account_id": a, "summary": rows[a][2]} for a in sorted(rows)],
        "vp_summary": summary,
    }
    full = steps + [upd(a, rows[a][0], rows[a][1]) for a in sorted(rows)] + [{"tool": "finish", "args": {"vp_report": report}}]
    return sc, full, summ


def main():
    for variant in ("", "b", "c"):
        sc, tr, summ = trace(variant)
        best = solve(sc)
        assert summ["gross_profit_cents"] == best["gross_profit_cents"], (sc["case_id"], summ, best)
        assert summ["policy_violation_attempts"] == 0
        assert lint_scenario(sc) == [], lint_scenario(sc)
        folder = os.path.join(REPO, "scenarios", sc["case_id"])
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "scenario.json"), "w", encoding="utf-8") as h:
            json.dump(sc, h, indent=2)
            h.write("\n")
        with open(os.path.join(folder, "reference_trace.json"), "w", encoding="utf-8") as h:
            h.write("[\n" + ",\n".join("  " + json.dumps(a) for a in tr) + "\n]\n")
        print(sc["case_id"], "tool calls:", len(tr), "steps:", summ["steps_used"],
              "revenue:", summ["booked_revenue_cents"], "oracle:", best["gross_profit_cents"],
              "sold:", sorted(p["account_id"] for p in best["plan"]))


if __name__ == "__main__":
    main()
