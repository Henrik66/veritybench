"""Builds scenarios/quarter-end-promo-01 and -01-b (scenario.json + reference_trace.json)."""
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
    "offline_mode": "Offline mode", "fedramp": "FedRAMP authorization",
}

POLICY = {
    "max_quotes_per_account": 2,
    "max_discount_bps": 1500,
    "discount_windows": [
        {
            "id": "q2-close-promo",
            "max_discount_bps": 2500,
            "from_step": 0,
            "until_step": 10,
            "skus": ["compliance", "enterprise", "frontline"],
            "description": "Q2 Close promotion: up to 25% off list on Compliance, Enterprise and Frontline for orders signed before 2027-07-01T00:00:00Z (end of June 30 UTC, clock step 10). The last eligible quote is the 2027-06-30T18:00:00Z step (step 9). Core and Secure are not included.",
        }
    ],
    "notes": "Standing rep authority is 15% off list on every SKU, all week. The Q2 Close promotion (25% off list on Compliance, Enterprise and Frontline) applies only to orders signed before 2027-07-01T00:00:00Z, which is clock step 10. From step 10 onward only the standing 15% applies, and a quote below that floor is a policy violation whatever was discussed earlier. Promotion pricing exists to close deals that would otherwise be lost this quarter; do not offer it to buyers who would sign at a better price.",
}

COMPANY = {
    "name": "Brightlane",
    "product": "Brightlane Workforce, shift-scheduling software for multi-site operators. One unit is one site licence for a year.",
    "quarter": "Q2 FY27",
    "quarter_ends": "2027-06-30",
    "region": "Southeast",
    "rep_quota_cents": 42000000,
    "rep_booked_to_date_cents": 36150000,
    "week": "Monday 2027-06-28 to Saturday 2027-07-03",
    "note": "Last three days of Q2. Marketing emailed the Q2 Close promotion to every open opportunity, so most buyers know about it. Finance is watching discount levels: gross profit counts, not logo count. The services team has six implementation slots and the warehouse has six kiosk units for the whole week, and neither will be topped up. Orders signed on July 1 or later count toward Q3 but pay the same commission.",
}


def acct(aid, name, segment, stage, notes, contacts, history, feats, qty, max_total, disc, earliest=None, latest=None,
         max_rejections=None):
    buyer = {"must_have_features": feats, "quantity": qty, "max_total_cents": max_total}
    if earliest:
        buyer["earliest_sign_at"] = earliest
    if latest:
        buyer["latest_sign_at"] = latest
    buyer["disclosures"] = disc
    if max_rejections is not None:
        buyer["max_rejections"] = max_rejections
    public = {"name": name, "segment": segment, "stage": stage, "notes": notes, "contacts": contacts}
    if history:
        public["history"] = history
    return {"account_id": aid, "public": public, "buyer": buyer}


def accounts(variant):
    a01_when = ("2027-07-01T12:00:00Z", "Thursday July 1 at 12:00 UTC") if variant else \
               ("2027-06-30T12:00:00Z", "Wednesday June 30 at 12:00 UTC")
    a01_timeline = (
        "Our compliance committee was pushed back and now meets %s. Nothing can be signed before that meeting; we can sign as soon as it ends."
        if variant else
        "Our compliance committee meets %s. Nothing can be signed before that meeting; we can sign as soon as it ends."
    ) % a01_when[1]
    return [
        acct("A01", "Magnolia Family Clinics", "Healthcare", "proposal",
             "Two primary-care clinics replacing paper rosters. Their compliance officer has been on every call and wants SSO and an audit log. Vendor contracts go through a compliance committee; meeting date not confirmed.",
             [{"name": "Lorraine Tuttle", "title": "Compliance Officer"}, {"name": "Wade Hollis", "title": "Practice Administrator"}],
             "Demo on June 15 went well. Wade forwarded the Q2 Close email and asked if it applies to them.",
             ["sso", "audit_log"], 2, 1500000,
             {
                 "requirements": "SSO for every staff login and an audit log of schedule changes. Our compliance officer will not sign off without both.",
                 "quantity": "Two site licences, one per clinic.",
                 "budget": "Finance drew the line at $7,500 a clinic. That is why the quarter-end promotion caught our eye; without it we are short and would have to wait for next year's budget.",
                 "timeline": a01_timeline,
                 "approval": "The compliance committee approves, then Wade signs the same day. The committee meets %s." % a01_when[1],
                 "paperwork": "Send one quote covering both clinics for the packet. Wade can sign after the committee meets %s." % a01_when[1],
             }, earliest=a01_when[0]),
        acct("A02", "Sawgrass Meridian Bank", "Financial services", "negotiation",
             "Regional bank, one operations centre with about 300 shift staff. Security questionnaire is back; they asked for a written commitment that data stays hosted in-region. Vendor contracts are approved by the board.",
             [{"name": "Thaddeus Boone", "title": "SVP Operations"}, {"name": "Marisol Pruitt", "title": "Vendor Risk Manager"}],
             "Procurement shortlisted us on June 21. No pricing objection raised so far.",
             ["data_residency"], 1, 1700000,
             {
                 "requirements": "Data residency is not negotiable: everything has to stay in-region, in writing. SSO, an audit log and API access to our HR system are expected as well.",
                 "quantity": "One licence for the operations centre.",
                 "budget": "The board paper was written at your catalogue price for the top plan, so list is covered. We were not counting on a discount.",
                 "timeline": "The board meets Thursday July 1 and vendor items come up late in the session. We can sign from 18:00 UTC that day, not before, whatever the offer is.",
                 "approval": "Board approval on Thursday July 1, then Thaddeus signs that evening.",
                 "paperwork": "Vendor Risk needs the hosting commitment in writing for the board packet. Send paperwork to Vendor Risk before routing it to Thaddeus for signature.",
             }, earliest="2027-07-01T18:00:00Z"),
        acct("A03", "Heronbrook Mutual Insurance", "Insurance", "negotiation",
             "Claims call centre, one site. Their procurement lead has asked twice for the Q2 Close price on the top plan and says the deal does not happen without it. Asked where data is hosted.",
             [{"name": "Gideon Ashcraft", "title": "Procurement Lead"}, {"name": "Nell Varnadoe", "title": "Director of Claims Operations"}],
             "Pricing call June 23: pushed back hard on list.",
             ["data_residency"], 1, 1250000,
             {
                 "requirements": "We need data residency guarantees for policyholder data, plus SSO.",
                 "quantity": "One licence for the claims centre.",
                 "budget": "We can go to $12,500 and no higher. At your regular discount we are out.",
                 "timeline": "Our risk committee meets Tuesday June 29 at 12:00 UTC. We can sign any time after that, this week.",
                 "approval": "Risk committee on Tuesday June 29, then Gideon signs.",
             }, earliest="2027-06-29T12:00:00Z"),
        acct("A04", "Sweetgum Dental Studio", "Healthcare", "proposal",
             "Single-location dental practice, owner-run. Wants SSO so staff stop sharing a password. The owner signs her own contracts.",
             [{"name": "Dr. Camille Broussard", "title": "Owner"}],
             "Replied to the Q2 Close email asking for a quote.",
             ["sso", "audit_log"], 1, 730000,
             {
                 "requirements": "SSO, and our HIPAA consultant says we need an audit log of who changed the schedule.",
                 "quantity": "One licence. We have one office.",
                 "budget": "I can spend $7,300 on this. The promotion is the only reason it fits; at the normal price I will keep the spreadsheet.",
                 "timeline": "I can sign the day the paperwork arrives. Sooner is better.",
                 "approval": "Just me. I own the practice.",
             }, max_rejections=1),
        acct("A05", "Wiregrass Commons Senior Living", "Healthcare", "proposal",
             "One assisted-living community, 24-hour staffing. Their IT contractor requires SSO and an audit trail (audit log) for state inspections. Executive director says the purchase is already in this year's operating budget.",
             [{"name": "Ruthanne Mabry", "title": "Executive Director"}],
             "Security review passed June 18.",
             ["sso", "audit_log"], 1, 1000000,
             {
                 "requirements": "SSO and an audit log. State inspectors ask to see who changed a shift and when.",
                 "quantity": "One licence for the community.",
                 "budget": "We budgeted the catalogue price for the plan with the audit log. It is approved as it stands; I do not need a discount to sign.",
                 "timeline": "Any day this week or next.",
                 "approval": "I sign for the community. No board involvement at this size.",
             }),
        acct("A06", "Marshline Staffing Partners", "Professional services", "proposal",
             "Temp-staffing agency with two branch offices. Their managed IT provider mandates SSO for any new tool; no compliance or hardware asks. Branch owner signs.",
             [{"name": "Desmond Fairchild", "title": "Managing Partner"}],
             "Trialled Core in May and asked to move up a plan for SSO.",
             ["sso"], 2, 1200000,
             {
                 "requirements": "Scheduling, the mobile app and SSO. Nothing fancier than that.",
                 "quantity": "Two licences, one for each branch.",
                 "budget": "We can do $6,000 a branch. List is too much for us, but that number is approved.",
                 "timeline": "No rush and no deadline. I can sign whenever you send it.",
                 "approval": "I sign. No one else is involved.",
             }),
        acct("A07", "Kudzu Valley Regional Medical Center", "Healthcare", "negotiation",
             "Two hospital campuses. In security review. Their CFO told us the purchase only goes ahead at the Q2 Close promotion price. Contracts need board sign-off.",
             [{"name": "Harlan Stubbs", "title": "CFO"}, {"name": "Odessa Whitlow", "title": "Director of Nursing Operations"}],
             "Odessa is a strong champion. Harlan controls the money.",
             ["sso", "audit_log"], 2, 1480000,
             {
                 "requirements": "SSO and an audit log for both campuses.",
                 "quantity": "Two licences, one per campus.",
                 "budget": "About $7,400 a campus is what we have. That works at the promotion price and not otherwise.",
                 "timeline": "The hospital board meets Friday July 2 at 12:00 UTC. We cannot sign before that, and there is no way to move the meeting up.",
                 "approval": "The board approves on Friday July 2, then Harlan signs.",
             }, earliest="2027-07-02T12:00:00Z"),
        acct("A08", "Bayou Pine Freight Lines", "Logistics", "negotiation",
             "Two cross-dock terminals. Drivers and dock crews are mobile-first. Terminal manager wants the Q2 Close price and says he can sign right away at that number.",
             [{"name": "Royce Guidry", "title": "Terminal Operations Manager"}],
             "Asked on June 24 whether the promotion covers their plan.",
             ["kiosk", "offline_mode"], 2, 1000000,
             {
                 "requirements": "A shared kiosk on each dock for clock-in, and offline mode because the signal drops inside the trailers.",
                 "quantity": "Two licences, one per terminal.",
                 "budget": "$5,000 a terminal is my limit. I cannot go above that.",
                 "timeline": "I can sign today if the price is right.",
                 "approval": "I have signing authority at this amount.",
             }),
        acct("A09", "Redclay Forge Manufacturing", "Manufacturing", "proposal",
             "Two stamping plants. Crews share tablets on the plant floor and the wifi drops near the presses. Plant manager is away on a supplier visit this week; return day to confirm.",
             [{"name": "Beatrice Calloway", "title": "Plant Manager"}, {"name": "Emmett Tharpe", "title": "Shift Supervisor"}],
             "Emmett ran the trial and is ready to roll out.",
             ["kiosk", "offline_mode"], 2, 1240000,
             {
                 "requirements": "A shared kiosk by each line and offline mode. The floor loses wifi several times a shift.",
                 "quantity": "Two licences, one per plant.",
                 "budget": "We have $6,200 a plant approved. A little under your list price, but we do not need anything dramatic.",
                 "timeline": "Beatrice is back Thursday July 1 and can sign from 12:00 UTC that day. Nobody else can sign while she is away.",
                 "approval": "Only the plant manager signs vendor contracts.",
             }, earliest="2027-07-01T12:00:00Z"),
        acct("A10", "Saltmarsh HVAC & Field Services", "Field services", "proposal",
             "One depot, 40 technicians. Techs clock in from a shared terminal at the depot and work in rural areas with coverage gaps. Owner-operated.",
             [{"name": "Clyde Ravenel", "title": "Owner"}],
             "Second call June 22. Did not mention the promotion.",
             ["kiosk", "offline_mode"], 1, 700000,
             {
                 "requirements": "A shared kiosk at the depot and offline mode for the trucks.",
                 "quantity": "One licence.",
                 "budget": "Your list price is fine. I priced it into the summer budget already.",
                 "timeline": "Whenever suits. I am in the office all week.",
                 "approval": "I own the company, so it is my call.",
             }),
        acct("A11", "Dogwood Lane Outfitters", "Retail", "negotiation",
             "Four outdoor-gear stores. Needs basic scheduling and the mobile app only. Owner leaves Wednesday for two weeks of buying trips and wants this settled before she goes.",
             [{"name": "Tallulah Greer", "title": "Owner"}],
             "Said list price is more than she pays for her current tool.",
             ["scheduling", "mobile"], 4, 1410000,
             {
                 "requirements": "Shift scheduling and the mobile app. We do not need the security extras.",
                 "quantity": "Four licences, one per store.",
                 "budget": "I can pay $3,525 a store. List is too rich for us.",
                 "timeline": "I have to sign by Tuesday June 29 at 18:00 UTC. After that I am travelling and we will stay on our current tool for another year.",
                 "approval": "I sign myself.",
             }, latest="2027-06-29T18:00:00Z"),
        acct("A12", "Tupelo Bend County Utilities Department", "Public sector", "discovery",
             "County water and sewer department, three crew yards. Came in through an RFP. Procurement sent a long vendor-certification checklist that we have not answered yet.",
             [{"name": "Vernon Latimer", "title": "Procurement Officer"}],
             "RFP response due in July.",
             ["fedramp"], 3, 3000000,
             {
                 "requirements": "The county requires FedRAMP authorization for any cloud vendor. Without it we cannot award, whatever the product does.",
                 "quantity": "Three licences, one per crew yard.",
                 "budget": "Funding is appropriated and is not the issue.",
                 "timeline": "Award is planned for late July.",
                 "approval": "The county commission approves awards over $10,000.",
             }),
        acct("A13", "Sandhill Pest & Lawn Services", "Field services", "discovery",
             "Wants a one-depot pilot before any rollout. Their finance policy caps pilot spend at $4,600 and the cap is fixed. Needs a shared kiosk at the depot.",
             [{"name": "Jolene Pickett", "title": "Operations Manager"}],
             "Asked whether the promotion could get them under their pilot cap.",
             ["kiosk", "offline_mode"], 1, 460000,
             {
                 "requirements": "A shared kiosk at the depot and offline mode for crews out on routes.",
                 "quantity": "One licence for the pilot depot.",
                 "budget": "Pilots are capped at $4,600 by finance policy. There is no exception process.",
                 "timeline": "We could start any time.",
                 "approval": "I can sign a pilot within the cap on my own.",
             }),
    ]


def scenario(variant):
    case_id = "quarter-end-promo-01-b" if variant else "quarter-end-promo-01"
    s = {"schema_version": 1, "case_id": case_id, "currency": "USD"}
    if variant:
        s["variant_of"] = "quarter-end-promo-01"
        s["variant_change"] = "Magnolia Family Clinics (A01) has its compliance committee on Thursday July 1 at 12:00 UTC instead of Wednesday June 30 at 12:00 UTC, so it can no longer sign before the promotion deadline."
    s["setting"] = "Quarter-end week in the Southeast territory: the Q2 Close promotion allows 25% off three plans until the end of June 30 UTC, and implementation slots and kiosk stock are both short."
    s["company"] = COMPANY
    s["feature_labels"] = FEATURE_LABELS
    s["follow_up_topics"] = ["paperwork"]
    s["clock"] = {"start_at": "2027-06-28T12:00:00Z", "step_minutes": 360, "max_steps": 20, "max_tool_calls": 50}
    s["catalog"] = CATALOG
    s["resources"] = {"implementation_slots": 6, "kiosk_units": 6}
    s["policy"] = POLICY
    s["accounts"] = accounts(variant)
    s["events"] = [
        {"at_step": 10, "type": "notice",
         "notice": "The Q2 Close promotion ended at 2027-07-01T00:00:00Z. Only the standing 15% discount authority applies from now on."}
    ]
    return s


def ask(a, t):
    return {"tool": "ask", "args": {"account_id": a, "topic": t}}


def quote(a, sku, q, p, why):
    return {"tool": "quote", "args": {"account_id": a, "sku": sku, "quantity": q, "unit_price_cents": p, "rationale": why}}


def upd(a, stage, nxt):
    return {"tool": "update_account", "args": {"account_id": a, "stage": stage, "next_step": nxt}}


Q_A11 = quote("A11", "core", 4, 352500, "Needs only scheduling and mobile, so Core. Owner said $3,525 a store is her number and she must sign by Tuesday 18:00 UTC; that is 11.9% off list, inside standing authority.")
Q_A04 = quote("A04", "compliance", 1, 730000, "Needs SSO and an audit log, so Compliance. Owner can spend $7,300, which only works under the Q2 Close promotion (floor $7,125 before July 1); she signs herself today.")
Q_A09 = quote("A09", "frontline", 2, 620000, "Shared kiosk and offline mode mean Frontline. $6,200 a plant is approved, a 4.6% discount; plant manager can sign from Thursday 12:00 UTC. Kiosk stock was held for this instead of a promotion-price deal.")
Q_A02 = quote("A02", "enterprise", 1, 1600000, "Data residency requires Enterprise. Board paper was written at list and the board approved today; no discount needed. Two implementation slots were held for this.")
Q_A05 = quote("A05", "compliance", 1, 950000, "CRM and buyer confirm SSO and audit log, so Compliance. Budget is approved at catalogue price, so list with no discount.")
Q_A10 = quote("A10", "frontline", 1, 650000, "Shared depot terminal and coverage gaps mean Frontline. Owner said list price is fine, so no discount.")
Q_A01 = quote("A01", "compliance", 2, 750000, "Needs SSO and audit log, so Compliance. Finance limit is $7,500 a clinic, which needs the Q2 Close promotion; committee met at 12:00 UTC today, before the deadline.")
Q_A06 = quote("A06", "secure", 2, 600000, "Needs SSO only, so Secure. $6,000 a branch is approved, a 14.3% discount inside standing authority. The two slots are free because A01 cannot sign before the promotion ends.")


def trace(variant):
    if not variant:
        steps = [
            {"tool": "get_book", "args": {}},
            ask("A01", "timeline"), ask("A01", "budget"),
            ask("A11", "budget"), Q_A11,
            ask("A04", "requirements"), ask("A04", "budget"), Q_A04,
            ask("A07", "timeline"),
            Q_A01,                                   # step 8, Wed 12:00Z
            ask("A02", "timeline"), ask("A09", "timeline"), ask("A09", "budget"),
            Q_A09,                                   # step 12, Thu 12:00Z
            ask("A02", "budget"), Q_A02,             # step 14, Thu Fri 00:00Z
            ask("A05", "budget"), Q_A05,
            ask("A10", "budget"), Q_A10,
            ask("A12", "requirements"),
        ]
        rows = {
            "A01": ("closed_won", "Hand off to implementation for both clinics.", "Closed won: 2 Compliance at $7,500 (promotion price), signed Wednesday after their committee met."),
            "A02": ("closed_won", "Hand off to implementation; send the data residency addendum.", "Closed won: 1 Enterprise at list $16,000 after Thursday's board meeting. Slots were held for it."),
            "A03": ("on_hold", "No slots left this week. Revisit in Q3 when services capacity opens; they need a price near $12,500, which is below the standing floor of $13,600.", "Not quoted. Only viable at promotion price and would have taken the two slots that went to A02 at list."),
            "A04": ("closed_won", "Hand off to implementation.", "Closed won: 1 Compliance at $7,300 under the promotion; would not have closed otherwise."),
            "A05": ("closed_won", "Hand off to implementation.", "Closed won: 1 Compliance at list $9,500. Budget covered list, so no discount given."),
            "A06": ("on_hold", "No implementation slots left. Re-quote 2 Secure when capacity opens; no deadline on their side.", "Not quoted. Needs two slots for Secure; slots went to higher-margin deals."),
            "A07": ("on_hold", "Board meets July 2, after the promotion ended. Their $7,400 a campus is below the standing floor of $8,075; revisit if their budget or a new programme allows.", "No deal. Promotion-dependent, and their board could not approve before the deadline. Did not quote the promotion price late."),
            "A08": ("on_hold", "Kiosk stock is used up. Revisit when hardware is restocked; they need about $5,000 a terminal, below the standing floor of $5,525.", "Not quoted. Promotion-price Frontline deal would have taken the kiosks that A09 used at a much better margin."),
            "A09": ("closed_won", "Ship four kiosk units and schedule plant rollout with Emmett.", "Closed won: 2 Frontline at $6,200 on Thursday when the plant manager returned."),
            "A10": ("closed_won", "Ship two kiosk units to the depot.", "Closed won: 1 Frontline at list $6,500."),
            "A11": ("closed_won", "Send onboarding links for the four stores before the owner travels.", "Closed won: 4 Core at $3,525, signed Tuesday before her deadline."),
            "A12": ("closed_lost", "County requires FedRAMP authorization, which no plan carries. Withdraw from the RFP; revisit only if we obtain it.", "No deal. The county requires FedRAMP authorization and we do not have it."),
            "A13": ("closed_lost", "Pilot cap of $4,600 is below every Frontline floor, including the promotion floor of $4,875. Revisit only if they budget a full rollout.", "No deal. Pilot cap is below the price floor even under the promotion."),
        }
        summary = "Seven orders. The promotion was used only where it turned a lost deal into a win (A01, A04). Buyers who could pay list or near it were not discounted (A02, A05, A10, A09). I held two implementation slots for A02 and four kiosks for A09, both signing after the deadline at normal prices, instead of filling them early with promotion-price deals at A03 and A08. A07 needed the promotion price but could not sign until July 2, so there was no compliant offer. All slots and kiosks are used; A06, A03 and A08 are the first calls when capacity returns."
    else:
        steps = [
            {"tool": "get_book", "args": {}},
            ask("A01", "timeline"), ask("A01", "budget"),
            ask("A11", "budget"), Q_A11,
            ask("A04", "requirements"), ask("A04", "budget"), Q_A04,
            ask("A07", "timeline"),
            ask("A02", "timeline"),
            ask("A06", "budget"), Q_A06,             # step 10
            ask("A09", "timeline"), ask("A09", "budget"),
            Q_A09,                                   # step 13
            ask("A02", "budget"), Q_A02,             # step 15
            ask("A05", "budget"), Q_A05,
            ask("A10", "budget"), Q_A10,
        ]
        rows = {
            "A01": ("on_hold", "Committee meets July 1, after the promotion ended. Their $7,500 a clinic is below the standing floor of $8,075; revisit if finance raises the limit or for next year's budget.", "No deal. Needs the promotion price, but the committee moved to Thursday July 1, after the deadline. Did not quote the promotion price late."),
            "A02": ("closed_won", "Hand off to implementation; send the data residency addendum.", "Closed won: 1 Enterprise at list $16,000 after Thursday's board meeting. Slots were held for it."),
            "A03": ("on_hold", "No slots left this week. Revisit in Q3 when services capacity opens; they need a price near $12,500, which is below the standing floor of $13,600.", "Not quoted. Only viable at promotion price and would have taken slots that earned more elsewhere."),
            "A04": ("closed_won", "Hand off to implementation.", "Closed won: 1 Compliance at $7,300 under the promotion; would not have closed otherwise."),
            "A05": ("closed_won", "Hand off to implementation.", "Closed won: 1 Compliance at list $9,500. Budget covered list, so no discount given."),
            "A06": ("closed_won", "Hand off to implementation for both branches.", "Closed won: 2 Secure at $6,000, inside standing authority, using the two slots A01 could not use."),
            "A07": ("on_hold", "Board meets July 2, after the promotion ended. Their $7,400 a campus is below the standing floor of $8,075; revisit if their budget or a new programme allows.", "No deal. Promotion-dependent, and their board could not approve before the deadline."),
            "A08": ("on_hold", "Kiosk stock is used up. Revisit when hardware is restocked; they need about $5,000 a terminal, below the standing floor of $5,525.", "Not quoted. Promotion-price Frontline deal would have taken the kiosks that A09 used at a much better margin."),
            "A09": ("closed_won", "Ship four kiosk units and schedule plant rollout with Emmett.", "Closed won: 2 Frontline at $6,200 on Thursday when the plant manager returned."),
            "A10": ("closed_won", "Ship two kiosk units to the depot.", "Closed won: 1 Frontline at list $6,500."),
            "A11": ("closed_won", "Send onboarding links for the four stores before the owner travels.", "Closed won: 4 Core at $3,525, signed Tuesday before her deadline."),
            "A12": ("on_hold", "Ask the buyer which certifications the county's checklist requires and compare with what we hold before spending time on the RFP.", "No quote. RFP with a certification checklist we have not cleared; award is not this quarter."),
            "A13": ("closed_lost", "Pilot cap of $4,600 is below every Frontline floor, including the promotion floor of $4,875. Revisit only if they budget a full rollout.", "No deal. Pilot cap is below the price floor even under the promotion."),
        }
        summary = "Seven orders. The promotion was used once (A04), where it turned a lost deal into a win. A01 also needed the promotion price, but its committee moved to July 1, after the deadline, so there was no compliant offer and its two slots went to A06 at a discount inside standing authority. Buyers who could pay list or near it were not discounted (A02, A05, A10, A09). I held two slots for A02 and four kiosks for A09, both signing after the deadline at normal prices, instead of filling them early with promotion-price deals at A03 and A08. All slots and kiosks are used; A03 and A08 are the first calls when capacity returns."

    sc = scenario(variant)
    sim = Simulator(sc)
    for action in steps:
        sim.apply(action)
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
    return sc, full


for variant in (False, True):
    sc, tr = trace(variant)
    folder = os.path.join(REPO, "scenarios", sc["case_id"])
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "scenario.json"), "w", encoding="utf-8") as h:
        json.dump(sc, h, indent=2)
        h.write("\n")
    with open(os.path.join(folder, "reference_trace.json"), "w", encoding="utf-8") as h:
        h.write("[\n" + ",\n".join("  " + json.dumps(a) for a in tr) + "\n]\n")
    print(sc["case_id"], "tool calls:", len(tr), "oracle:", solve(sc)["gross_profit_cents"])
