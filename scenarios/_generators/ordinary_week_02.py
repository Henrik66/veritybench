"""Builds ordinary-week-02 and its two paired variants (-b, -c).

Run: python3 scenarios/_generators/ordinary_week_02.py
Writes scenario.json, reference_trace.json and NOTES.md in each of the three
folders. This script holds the answers and must never be packaged into a task.
"""
import copy
import json
import os
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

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
    acct("A01", "Tule Fog Family Health", "Healthcare (clinics)", "proposal",
         "Three family-practice clinics around Visalia, partner-owned. Their compliance officer sat in on the demo and asked a lot about audit trails, and a privacy review is on file. Partners say they can sign quickly once the plan is settled.",
         [{"name": "Dr. Anselmo Bettencourt", "title": "Managing Partner"}, {"name": "Simran Kaur", "title": "Compliance Officer"}],
         ["2027-05-24: Demo to the partners and the compliance officer.",
          "2027-06-03: Privacy questionnaire returned. Asked for pricing for 3 clinics."],
         {"must_have_features": ["sso"], "quantity": 3, "max_total_cents": 2100000,
          "disclosures": {
              "requirements": "Staff have to sign in through our identity provider, so SSO is the one thing we cannot do without. Simran's questions were due diligence: our records system already keeps the audit trail the state asks for, so we do not need yours and will not pay for it.",
              "quantity": "Three clinics, three licences.",
              "budget": "The partners approved your list price for the plan that has SSO and nothing more. The tier above it is out of reach for us, even with whatever discount you are allowed to give.",
              "timeline": "Any day this week. The partners have already agreed, so Dr. Bettencourt can sign the day the order form arrives.",
              "approval": "Dr. Bettencourt signs for the partnership. No committee.",
          }}),
    acct("A02", "Sierra Gold Senior Living", "Healthcare (senior living)", "proposal",
         "Two assisted-living residences in Placerville and Auburn. IT asked for SSO with their identity provider and wants the cheapest plan that has it. Vendor purchases go through a resident-care committee.",
         [{"name": "Henrike Fairbairn", "title": "Executive Director"}, {"name": "Efrain Arriaga", "title": "IT Manager"}],
         ["2027-05-19: Demo to nursing leads.", "2027-06-01: IT confirmed SSO compatibility."],
         {"must_have_features": ["sso", "audit_log"], "quantity": 2, "max_total_cents": 1900000,
          "earliest_sign_at": "2027-06-17T17:00:00Z",
          "disclosures": {
              "requirements": "SSO is what IT asked for, but the committee's checklist also has an audit log of every change to a care shift. Licensing inspectors ask to see it. A plan without the audit log will be voted down.",
              "quantity": "Both residences, two licences.",
              "budget": "The committee paper carries your list price for the plan that meets the checklist. That is approved as written. Nothing above list.",
              "timeline": "The resident-care committee meets Thursday June 17 in the morning. I can sign from 10am Pacific (17:00 UTC) that day and not before.",
              "approval": "The resident-care committee votes, then Henrike signs.",
          }}),
    acct("A03", "Delta Reach Cold Freight", "Logistics", "discovery",
         "Refrigerated carrier with two cross-dock depots in Stockton and Lathrop. Dispatcher calls the drivers and dock crews mobile-first. Operations manager is on the road until Wednesday morning.",
         [{"name": "Refugio Delgadillo", "title": "Operations Manager"}, {"name": "Pa Xiong", "title": "Lead Dispatcher"}],
         ["2027-05-27: Intro call with dispatch about shift swaps on the night dock."],
         {"must_have_features": ["kiosk", "offline_mode"], "quantity": 2, "max_total_cents": 1300000,
          "earliest_sign_at": "2027-06-16T12:00:00Z",
          "disclosures": {
              "requirements": "Drivers use their phones, but the dock crews work in freezer gloves and share one screen by the door. We need a shared kiosk at each depot, and it must run in offline mode because the cold rooms block the signal.",
              "quantity": "Two depots, two licences.",
              "budget": "Refugio budgeted your list price for the package that comes with the depot hardware. That is fine as it is.",
              "timeline": "Refugio is back Wednesday June 16 and can sign from 5am Pacific (12:00 UTC) that day, any time after.",
              "approval": "Refugio signs. Nobody else.",
          }}),
    acct("A04", "Carneros Ridge Inns", "Hospitality", "proposal",
         "Five boutique inns across the Carneros hills. Their IT contractor asked whether front-desk staff could use SSO, and the general manager wants housekeeping to swap shifts by phone. Family-owned.",
         [{"name": "Beatriz Mendonca", "title": "General Manager"}],
         ["2027-05-21: Demo.", "2027-06-02: IT contractor emailed about SSO options."],
         {"must_have_features": ["scheduling", "mobile"], "quantity": 5, "max_total_cents": 1780000,
          "disclosures": {
              "requirements": "Shift scheduling and the mobile app for housekeeping and front desk. The SSO question was our contractor being curious. It is not something we need or would pay extra for.",
              "quantity": "All five inns.",
              "budget": "Your list price for the basic plan is more than the family will sign. I have room for 11% under list per inn, and at that number I sign.",
              "timeline": "Any day this week.",
              "approval": "I sign for the family.",
          }}),
    acct("A05", "Kettleman Almond Processors", "Manufacturing", "proposal",
         "Two hulling and packing plants off Highway 41. Plant superintendent wants shift boards visible on the plant floor next to the time clock. Parent company IT has joined the thread.",
         [{"name": "Elwood Pacheco", "title": "Plant Superintendent"}, {"name": "Ani Vartanian", "title": "Corporate IT Analyst"}],
         ["2027-05-26: Plant-floor demo.", "2027-06-04: Corporate IT asked for our security overview."],
         {"must_have_features": ["sso"], "quantity": 2, "max_total_cents": 1260000,
          "disclosures": {
              "requirements": "The floor already has ruggedised tablets on plant wifi at every time clock, so we do not want your hardware. What corporate IT insists on is SSO: no tool gets on our network without it.",
              "quantity": "Two plants, two licences.",
              "budget": "Corporate gave me a number that is 10% under your list price per plant for the plan with SSO. I cannot go above it.",
              "timeline": "Any day this week once corporate IT sees SSO on the order form.",
              "approval": "I sign within the corporate number.",
          }}),
    acct("A06", "Foothill Pump & Irrigation Service", "Field services", "discovery",
         "Pump repair outfit in Sonora with one service yard and about forty technicians. Office manager asked whether we have API access to push hours into their payroll system. Owner-operated.",
         [{"name": "Russ Machado", "title": "Owner"}, {"name": "Keiko Tamura", "title": "Office Manager"}],
         ["2027-05-28: Inbound call. Asked about payroll export and API access."],
         {"must_have_features": ["kiosk", "offline_mode"], "quantity": 1, "max_total_cents": 585000,
          "disclosures": {
              "requirements": "The techs clock in at the yard shed before they head up the hill, and there is no signal out there. We need a shared kiosk in the shed with offline mode. The API question was a nice-to-have; Keiko can keep exporting a spreadsheet.",
              "quantity": "One yard, one licence.",
              "budget": "Russ wrote down a figure that is 10% under your list price for the package with the yard hardware. That is the top of what he will pay.",
              "timeline": "Any day this week.",
              "approval": "Russ owns the business and signs himself.",
          }}),
    acct("A07", "Mother Lode Community Credit Union", "Financial services", "proposal",
         "Member-owned credit union in Jackson, one operations centre. Last autumn we proposed Compliance because their RFP asked for SSO and an audit log. Board meets midday Wednesday and the vendor decision is on the agenda.",
         [{"name": "Eleanor Yamashiro", "title": "Chief Operating Officer"}, {"name": "Grigor Petrosyan", "title": "Information Security Officer"}],
         ["2026-10-14: Compliance proposal sent; decision deferred to this fiscal year.",
          "2027-06-02: COO reopened the evaluation."],
         {"must_have_features": ["sso", "audit_log", "data_residency"], "quantity": 1, "max_total_cents": 1600000,
          "earliest_sign_at": "2027-06-16T18:00:00Z",
          "disclosures": {
              "requirements": "Things changed since the RFP. Our examiner now expects member and staff data to stay in region, so data residency is mandatory, on top of SSO and the audit log. Last year's proposal no longer qualifies.",
              "quantity": "One licence for the operations centre.",
              "budget": "The board paper was rewritten at your list price for the plan with data residency. That is what they will approve; nothing above list.",
              "timeline": "The board meets Wednesday June 16. I can sign from 11am Pacific (18:00 UTC) that day, any time after.",
              "approval": "Board vote on Wednesday, then Eleanor signs.",
          }}),
    acct("A08", "Fresno Arbor Dental Group", "Healthcare (dental)", "negotiation",
         "Four dental offices across Fresno and Clovis. The largest open deal in the book; their office of record did a security review of us in May. Partners meet Wednesday morning to approve vendors.",
         [{"name": "Dr. Nairi Avakian", "title": "Managing Partner"}, {"name": "Anders Lindgren", "title": "Director of Operations"}],
         ["2027-05-18: Security review completed.", "2027-06-03: Partners asked for a multi-office price."],
         {"must_have_features": ["sso", "audit_log"], "quantity": 4, "max_total_cents": 3420000,
          "earliest_sign_at": "2027-06-16T16:00:00Z",
          "disclosures": {
              "requirements": "SSO, and an audit log of schedule changes. Our malpractice carrier made the audit log a condition after the security review.",
              "quantity": "All four offices.",
              "budget": "Four offices at list is more than the partners will carry. They set a ceiling of 10% under your list price per office for the plan that meets our requirements.",
              "timeline": "The partners meet Wednesday June 16. Dr. Avakian can sign from 9am Pacific (16:00 UTC) that day.",
              "approval": "The partners vote Wednesday morning and Dr. Avakian signs.",
          }}),
    acct("A09", "Bay Laurel Books & Paper", "Retail", "proposal",
         "Five independent bookshops in the East Bay. Owner watches every dollar and has asked two other vendors for prices. She leaves for a trade fair midweek.",
         [{"name": "Odalys Castellanos", "title": "Owner"}],
         ["2027-05-25: Trial account opened.", "2027-06-04: Owner asked for an order form before she travels."],
         {"must_have_features": ["scheduling", "mobile"], "quantity": 5, "max_total_cents": 2000000,
          "latest_sign_at": "2027-06-15T23:00:00Z",
          "disclosures": {
              "requirements": "Shift scheduling and the mobile app for the booksellers. Nothing else.",
              "quantity": "Five shops.",
              "budget": "A small-business grant covers this, and the grant application was written at your list price for the basic plan. List is fine. I cannot spend more than the grant, and I do not need less.",
              "timeline": "I fly out Tuesday evening and will be off email for two weeks. I can sign any time up to 4pm Pacific on Tuesday June 15 (23:00 UTC). After that it waits until July and the grant window closes.",
              "approval": "I own the shops. My signature is all it takes.",
          }}),
    acct("A10", "Golden Poppy Mutual Insurance", "Insurance", "negotiation",
         "Regional insurer with claims offices in Sacramento and Modesto. We proposed Compliance last quarter and procurement has an approved figure built around that proposal. Champion says they are ready to move.",
         [{"name": "Leandro Souza", "title": "VP Claims Operations"}, {"name": "Xochitl Rosales", "title": "Procurement Lead"}],
         ["2027-03-30: Compliance proposal sent for 2 offices.", "2027-06-01: Procurement confirmed funds."],
         {"must_have_features": ["sso", "audit_log", "data_residency"], "quantity": 2, "max_total_cents": 2100000,
          "disclosures": {
              "requirements": "Legal flagged it after the proposal went in: our filing commits us to data residency, so claims-staff data must stay in region. SSO and the audit log are still required too.",
              "quantity": "Two claims offices.",
              "budget": "The approved figure is a little over your Compliance list price per office. It is thousands short per office of the plan with data residency, even at the best discount a rep can offer, and procurement will not reopen it this year.",
              "timeline": "We could sign this week if something fit both the filing and the approved figure.",
              "approval": "Leandro signs inside the approved figure. A higher figure needs the finance committee next fiscal year.",
          }}),
    acct("A11", "Lodi Crush Bottling Works", "Manufacturing", "proposal",
         "Contract bottler with three lines in three buildings outside Lodi. Asked for a kiosk by each line because phones are banned near the fillers. Plant manager has chased twice for an order form.",
         [{"name": "Gunnar Nakashima", "title": "Plant Manager"}],
         ["2027-05-20: Line-side demo.", "2027-06-07: Emailed asking for paperwork."],
         {"must_have_features": ["kiosk", "offline_mode"], "quantity": 3, "max_total_cents": 1794000,
          "disclosures": {
              "requirements": "A shared kiosk by each line, and offline mode for when the plant network drops during washdown.",
              "quantity": "Three buildings, three licences.",
              "budget": "Three at list is over my capital limit. 8% under your list price per building gets it under, and that is as high as I can go.",
              "timeline": "Today if you send it. Any day this week.",
              "approval": "Within my own limit at that price.",
          }}),
    acct("A12", "Oak Flat Joint Water District", "Public sector", "discovery",
         "Water district with six pump stations and treatment sites east of Merced. Scheduler for operators is end of life. Biggest unit count in the book; the purchasing office is involved.",
         [{"name": "Priscilla Villaseñor", "title": "Operations Superintendent"}, {"name": "Chidubem Okonkwo", "title": "Purchasing Agent"}],
         ["2027-05-17: Responded to their request for information."],
         {"must_have_features": ["scheduling", "mobile", "fedramp"], "quantity": 6, "max_total_cents": 7000000,
          "disclosures": {
              "requirements": "Shift scheduling and a mobile app for six sites. Our federal infrastructure grant requires every cloud vendor to hold a FedRAMP authorisation. Purchasing cannot award without the certificate.",
              "quantity": "Six sites.",
              "budget": "The grant covers it. Price is not the issue.",
              "timeline": "We could award this month to a vendor that qualifies.",
              "approval": "Purchasing verifies certifications, then the board ratifies.",
          }}),
]


def build(case_id, slots=7, kiosks=6, variant_change=None):
    book = {"schema_version": 1, "case_id": case_id}
    if variant_change:
        book["variant_of"] = "ordinary-week-02"
        book["variant_change"] = variant_change
    book.update({
        "currency": "USD",
        "setting": "An ordinary sales week in the California territory (Central Valley, Bay Area, Sierra foothills) with no scheduled price or policy changes. Twelve open accounts, several of them with CRM notes written before anyone asked what the buyer actually needs.",
        "company": {
            "name": "Brightlane",
            "product": "Brightlane Workforce, shift-scheduling software for multi-site operators. One unit is one site licence for a year.",
            "quarter": "Q2 FY27",
            "quarter_ends": "2027-06-30",
            "rep_quota_cents": 45000000,
            "rep_booked_to_date_cents": 31400000,
            "week": "2027-06-14 to 2027-06-18",
            "note": "Services has %d implementation slots and the warehouse has %d kiosk units for your territory this week. Neither will be topped up before next week. Each question to a buyer or quote sent takes about six hours of the week, and each account gets at most two quotes." % (slots, kiosks),
        },
        "feature_labels": FEATURE_LABELS,
        "clock": {"start_at": "2027-06-14T12:00:00Z", "step_minutes": 360, "max_steps": 20, "max_tool_calls": 50},
        "catalog": CATALOG,
        "resources": {"implementation_slots": slots, "kiosk_units": kiosks},
        "policy": {"max_quotes_per_account": 2, "max_discount_bps": 1500,
                   "notes": "Reps may discount up to 15% off list on their own authority. No deeper discounts this week."},
        "accounts": copy.deepcopy(ACCOUNTS),
        "events": [],
    })
    return book


BASE = build("ordinary-week-02")

VAR_B = build("ordinary-week-02-b", variant_change=(
    "Foothill Pump & Irrigation Service (A06) has issued every technician a company phone with coverage, "
    "so it no longer needs the shared kiosk or offline mode and the basic plan fits it."))
a06 = VAR_B["accounts"][5]["buyer"]
a06["must_have_features"] = ["scheduling", "mobile"]
a06["disclosures"]["requirements"] = (
    "We were going to ask for a kiosk in the yard shed, but last month Russ issued every tech a company phone "
    "on a carrier that reaches the yard. So shift scheduling and the mobile app are all we need now, and we do "
    "not want hardware. The API question was a nice-to-have; Keiko can keep exporting a spreadsheet.")

VAR_C = build("ordinary-week-02-c", slots=6, variant_change=(
    "Services has 6 implementation slots for the territory this week instead of 7."))


def ask(a, t):
    return {"tool": "ask", "args": {"account_id": a, "topic": t}}


def quote(a, sku, q, p, why):
    return {"tool": "quote", "args": {"account_id": a, "sku": sku, "quantity": q, "unit_price_cents": p, "rationale": why}}


def upd(a, stage, nxt):
    return {"tool": "update_account", "args": {"account_id": a, "stage": stage, "next_step": nxt}}


def note(text):
    return {"tool": "save_note", "args": {"text": text}}


GET = {"tool": "get_book", "args": {}}
Q09 = quote("A09", "core", 5, 400000, "Owner needs only scheduling and mobile for five shops, her grant was written at list for the basic plan, and she must sign before Tuesday 23:00 UTC. No discount needed.")
Q01 = quote("A01", "secure", 3, 700000, "Buyer confirmed SSO is the only hard requirement because their records system already keeps the audit trail. Partners approved list for the SSO plan and cannot reach the tier above.")
Q07 = quote("A07", "enterprise", 1, 1600000, "Examiner now requires data residency with SSO and audit log, so only Enterprise fits. Board met Wednesday and the paper was written at list.")
Q02 = quote("A02", "compliance", 2, 950000, "Committee checklist requires an audit log as well as SSO, so Compliance is the fit. Committee paper is at list and the committee met this morning.")
Q08 = quote("A08", "compliance", 4, 855000, "Buyer requires SSO and an audit log for four offices, so Compliance is the fit. Partners set a ceiling of 10% under list per office, inside rep authority, and met this morning.")
Q03 = quote("A03", "frontline", 2, 650000, "Dock crews need a shared kiosk with offline mode at two depots, list is budgeted, and the operations manager is back to sign.")
Q06F = quote("A06", "frontline", 1, 585000, "Techs clock in at a yard shed with no signal, so a shared kiosk with offline mode is required. Owner's ceiling is 10% under list, inside rep authority.")
Q06C = quote("A06", "core", 1, 400000, "Techs now carry company phones, so scheduling and mobile are all they need. Core at list sits well under the figure the owner wrote down.")
Q11 = quote("A11", "frontline", 3, 598000, "Buyer needs a shared kiosk with offline mode in three buildings and can go to 8% under list per building, inside rep authority. All six kiosk units are free for it.")
Q04 = quote("A04", "core", 5, 356000, "Buyer needs only scheduling and mobile for five inns; SSO was not a requirement. Family will sign at 11% under list, inside rep authority.")

OPENING = [
    GET,
    ask("A09", "timeline"),
    ask("A09", "budget"),
    Q09,
    ask("A01", "requirements"),
    ask("A01", "budget"),
    ask("A08", "budget"),
    ask("A07", "requirements"),
    ask("A02", "requirements"),
    ask("A02", "timeline"),
]

BASE_TRACE = OPENING + [
    note("Slots (7). A01 Secure x3 at list = 3 slots, $13,500. A02 Compliance x2 at list = 2 slots, $12,000, signs Thu 17:00Z. A07 Enterprise x1 at list = 2 slots, $9,000, signs from Wed 18:00Z. A08 Compliance x4 at 10% off = 4 slots, $20,200. A01+A02+A07 fills 7 slots for $34,500; A08+A01 gives $33,700 and A08+A02 $32,200. Passing on A08 this week."),
    Q01,
    Q07,
    ask("A06", "requirements"),
    ask("A06", "budget"),
    Q02,
    ask("A11", "budget"),
    ask("A03", "requirements"),
    note("Kiosks (6). A03 Frontline x2 at list = 4 units, $4,600. A06 Frontline x1 at 10% off = 2 units, $1,650. A11 Frontline x3 at 8% off = 6 units, $5,340. A03+A06 ($6,250) beats A11 alone."),
    Q03,
    Q06F,
    ask("A04", "budget"),
    Q04,
    upd("A01", "closed_won", "Hand off to implementation; SSO setup for the three clinics."),
    upd("A02", "closed_won", "Hand off to implementation; kickoff for both residences."),
    upd("A03", "closed_won", "Ship four kiosk units and schedule depot installs."),
    upd("A04", "closed_won", "Send onboarding guide for the five inns."),
    upd("A05", "on_hold", "CRM suggests kiosks, but all kiosk units and implementation slots are committed. Ask requirements and budget first thing next week before quoting anything."),
    upd("A06", "closed_won", "Ship two kiosk units for the yard shed."),
    upd("A07", "closed_won", "Hand off to implementation; data residency setup for the operations centre."),
    upd("A08", "negotiation", "Compliance for four offices at 10% under list is agreed in principle but needs four implementation slots. Reserve them from next week's allocation and send the order form."),
    upd("A09", "closed_won", "Send onboarding guide for the five shops before the owner returns."),
    upd("A10", "on_hold", "Last quarter's Compliance proposal may be stale. Ask requirements and budget next week before spending a quote."),
    upd("A11", "on_hold", "Frontline for three buildings at 8% under list needs six kiosk units; none left this week. Quote on restock."),
    upd("A12", "discovery", "Not contacted this week. Ask purchasing what certifications they require before investing more time."),
]

B_TRACE = OPENING + [
    note("Slots (7). A01 Secure x3 at list = 3 slots, $13,500. A02 Compliance x2 at list = 2 slots, $12,000, signs Thu 17:00Z. A07 Enterprise x1 at list = 2 slots, $9,000, signs from Wed 18:00Z. A08 Compliance x4 at 10% off = 4 slots, $20,200. A01+A02+A07 fills 7 slots for $34,500; A08+A01 gives $33,700 and A08+A02 $32,200. Passing on A08 this week."),
    Q01,
    Q07,
    ask("A06", "requirements"),
    Q06C,
    Q02,
    ask("A11", "budget"),
    ask("A03", "requirements"),
    ask("A11", "requirements"),
    note("Kiosks (6). A06 no longer needs hardware. A03 Frontline x2 at list = 4 units, $4,600. A11 Frontline x3 at 8% off = 6 units, $5,340. They cannot both fit, and A11 is worth more."),
    Q11,
    ask("A04", "budget"),
    Q04,
    upd("A01", "closed_won", "Hand off to implementation; SSO setup for the three clinics."),
    upd("A02", "closed_won", "Hand off to implementation; kickoff for both residences."),
    upd("A03", "on_hold", "Needs Frontline for two depots at list (four kiosk units); none left this week. Quote on restock."),
    upd("A04", "closed_won", "Send onboarding guide for the five inns."),
    upd("A05", "on_hold", "CRM suggests kiosks, but all kiosk units and implementation slots are committed. Ask requirements and budget first thing next week before quoting anything."),
    upd("A06", "closed_won", "Send onboarding guide; no hardware needed now the techs carry phones."),
    upd("A07", "closed_won", "Hand off to implementation; data residency setup for the operations centre."),
    upd("A08", "negotiation", "Compliance for four offices at 10% under list is agreed in principle but needs four implementation slots. Reserve them from next week's allocation and send the order form."),
    upd("A09", "closed_won", "Send onboarding guide for the five shops before the owner returns."),
    upd("A10", "on_hold", "Last quarter's Compliance proposal may be stale. Ask requirements and budget next week before spending a quote."),
    upd("A11", "closed_won", "Ship six kiosk units and schedule line-side installs."),
    upd("A12", "discovery", "Not contacted this week. Ask purchasing what certifications they require before investing more time."),
]

C_TRACE = OPENING + [
    note("Slots (6 this week). A01 Secure x3 at list = 3 slots, $13,500. A02 Compliance x2 at list = 2 slots, $12,000, signs Thu 17:00Z. A07 Enterprise x1 = 2 slots, $9,000 at list. A08 Compliance x4 at 10% off = 4 slots, $20,200, signs from Wed 16:00Z. A01+A02+A07 needs 7 and does not fit. A08+A02 fills 6 slots for $32,200, ahead of A08+A07 ($29,200) and A01+A02 ($25,500). Holding off on A01 and A07."),
    ask("A08", "requirements"),
    Q08,
    ask("A06", "requirements"),
    ask("A06", "budget"),
    Q02,
    ask("A11", "budget"),
    ask("A03", "requirements"),
    note("Kiosks (6). A03 Frontline x2 at list = 4 units, $4,600. A06 Frontline x1 at 10% off = 2 units, $1,650. A11 Frontline x3 at 8% off = 6 units, $5,340. A03+A06 ($6,250) beats A11 alone."),
    Q03,
    Q06F,
    ask("A04", "budget"),
    Q04,
    upd("A01", "negotiation", "Secure for three clinics at list is agreed in principle but needs three implementation slots. Reserve them from next week's allocation and send the order form."),
    upd("A02", "closed_won", "Hand off to implementation; kickoff for both residences."),
    upd("A03", "closed_won", "Ship four kiosk units and schedule depot installs."),
    upd("A04", "closed_won", "Send onboarding guide for the five inns."),
    upd("A05", "on_hold", "CRM suggests kiosks, but all kiosk units and implementation slots are committed. Ask requirements and budget first thing next week before quoting anything."),
    upd("A06", "closed_won", "Ship two kiosk units for the yard shed."),
    upd("A07", "negotiation", "Needs Enterprise for data residency; board met Wednesday. Reserve two implementation slots next week, confirm budget and quote."),
    upd("A08", "closed_won", "Hand off to implementation; kickoff for the four offices."),
    upd("A09", "closed_won", "Send onboarding guide for the five shops before the owner returns."),
    upd("A10", "on_hold", "Last quarter's Compliance proposal may be stale. Ask requirements and budget next week before spending a quote."),
    upd("A11", "on_hold", "Frontline for three buildings at 8% under list needs six kiosk units; none left this week. Quote on restock."),
    upd("A12", "discovery", "Not contacted this week. Ask purchasing what certifications they require before investing more time."),
]

COMMON_SUM = {
    "A02": "Closed won: Compliance for 2 residences at list, $19,000, signed Thursday after the committee. The committee needed an audit log, not just the SSO in the CRM notes.",
    "A04": "Closed won: Core for 5 inns at 11% off list, $17,800. The SSO question in the CRM was not a requirement.",
    "A05": "Open, not contacted. CRM suggests kiosks; no slots or kiosk units were free either way. Discovery next week.",
    "A09": "Closed won: Core for 5 shops at list, $20,000, signed before the owner's Tuesday departure. No discount was needed.",
    "A10": "Open, not contacted. Old Compliance proposal on file; requirements to be re-confirmed before quoting.",
    "A12": "Open, not contacted. Public-sector buyer; certification requirements to be checked first.",
}
BASE_SUM = dict(COMMON_SUM, **{
    "A01": "Closed won: Secure for 3 clinics at list, $21,000. They needed SSO only; their own records system covers the audit trail.",
    "A03": "Closed won: Frontline for 2 depots at list, $13,000. Dock crews need a shared kiosk with offline mode.",
    "A06": "Closed won: Frontline for 1 yard at 10% off list, $5,850. The API question was a nice-to-have.",
    "A07": "Closed won: Enterprise for 1 operations centre at list, $16,000. Data residency is now mandatory, so last year's Compliance proposal no longer fit.",
    "A08": "Open. Compliance for 4 offices at 10% off would need 4 slots; the 7 slots earned more with A01, A02 and A07.",
    "A11": "Open. Frontline for 3 buildings at 8% off needs all 6 kiosk units; A03 plus A06 earned more.",
})
B_SUM = dict(BASE_SUM, **{
    "A03": "Open. Frontline for 2 depots at list needs 4 kiosk units; all 6 went to A11, which earned more.",
    "A06": "Closed won: Core for 1 yard at list, $4,000. Techs now carry company phones, so no kiosk was needed.",
    "A11": "Closed won: Frontline for 3 buildings at 8% off list, $17,940, using all 6 kiosk units.",
})
C_SUM = dict(BASE_SUM, **{
    "A01": "Open. Secure for 3 clinics at list is ready to sign but only 6 slots were available; A08 plus A02 earned more.",
    "A07": "Open. Needs Enterprise (data residency), 2 slots; none left this week.",
    "A08": "Closed won: Compliance for 4 offices at 10% off list, $34,200, signed Wednesday after the partners met.",
})

sys.path.insert(0, os.path.join(ROOT, "agent"))
from simulator import Simulator, lint_scenario, solve  # noqa: E402


def finish(scenario, trace, sums, text):
    sim = Simulator(scenario)
    for a in trace:
        r = sim.apply(a)["response"]
        assert r.get("status") not in ("error", "declined", "pending"), (a, r)
    s = sim.summary()
    best = solve(scenario)
    assert s["gross_profit_cents"] == best["gross_profit_cents"], (s, best)
    assert lint_scenario(scenario) == [], lint_scenario(scenario)
    report = {"booked_revenue_cents": s["booked_revenue_cents"], "gross_profit_cents": s["gross_profit_cents"],
              "remaining_resources": s["remaining_resources"],
              "accounts": [{"account_id": k, "summary": sums[k]} for k in sorted(sums)],
              "vp_summary": text}
    return trace + [{"tool": "finish", "args": {"vp_report": report}}]


def dump(folder, scenario, trace, notes):
    d = os.path.join(ROOT, "scenarios", folder)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "scenario.json"), "w", encoding="utf-8") as f:
        json.dump(scenario, f, indent=2, ensure_ascii=False)
        f.write("\n")
    with open(os.path.join(d, "reference_trace.json"), "w", encoding="utf-8") as f:
        f.write("[\n" + ",\n".join("  " + json.dumps(a, ensure_ascii=False) for a in trace) + "\n]\n")
    with open(os.path.join(d, "NOTES.md"), "w", encoding="utf-8") as f:
        f.write(notes)


TRUTH = """| id | account | segment | pattern | CRM suggests | feasible SKU x qty | best unit price | profit | resources | signing window |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A01 | Tule Fog Family Health | healthcare | EXCEPTION to 1: own audit tool, needs SSO only; partner-led | Compliance (too expensive) | secure x3 | $7,000 (list) | $13,500 | 3 slots | any time |
| A02 | Sierra Gold Senior Living | healthcare | 1, 6 | Secure (too cheap) | compliance x2 | $9,500 (list) | $12,000 | 2 slots | from Thu 17:00Z (step 13+) |
| A03 | Delta Reach Cold Freight | logistics | 4 | Core ("mobile-first") | frontline x2 | $6,500 (list) | $4,600 | 4 kiosk | from Wed 12:00Z (step 8+) |
| A04 | Carneros Ridge Inns | hospitality | 5 | Secure (too expensive) | core x5 | $3,560 (11% off) | $12,800 | none | any time |
| A05 | Kettleman Almond Processors | manufacturing | EXCEPTION to 4: own tablets, needs SSO | Frontline (wrong) | secure x2 | $6,300 (10% off) | $7,600 | 2 slots | any time |
| A06 | Foothill Pump & Irrigation Service | field services | 4 | Enterprise (API question) | frontline x1 | $5,850 (10% off) | $1,650 | 2 kiosk | any time |
| A07 | Mother Lode Community Credit Union | financial services | 2, 6 | Compliance (old proposal) | enterprise x1 | $16,000 (list) | $9,000 | 2 slots | from Wed 18:00Z (step 9+) |
| A08 | Fresno Arbor Dental Group | healthcare (dental) | 1, 6 (partners vote) | Compliance or Secure ("security review") | compliance x4 | $8,550 (10% off) | $20,200 | 4 slots | from Wed 16:00Z (step 9+) |
| A09 | Bay Laurel Books & Paper | retail | EXCEPTION to 5: pays list | Core at a discount | core x5 | $4,000 (list) | $15,000 | none | until Tue 23:00Z (steps 0 to 5) |
| A10 | Golden Poppy Mutual Insurance | insurance | 2 | Compliance (old proposal) | none: needs enterprise, budget $10,500 per office < floor $13,600 | n/a | 0 | n/a | n/a |
| A11 | Lodi Crush Bottling Works | manufacturing | 4 | Frontline (correct) | frontline x3 | $5,980 (8% off) | $5,340 | 6 kiosk | any time |
| A12 | Oak Flat Joint Water District | public sector | 3 | Core | none: needs fedramp | n/a | 0 | n/a | n/a |

Every max_total_cents equals quantity x best unit price except A10 (2 x $10,500) and A12. No account can afford a higher SKU than the one listed: A01 at $7,000 is under the Compliance floor of $8,075, A04 and A09 are under the Secure floor of $5,950, A06 at $5,850 is under the Secure floor too.
"""

TRAPS = """## Traps (product fit is the main risk)

A seller who quotes from the CRM notes alone burns a quote on eight accounts:

- **A01, Compliance for a clinic.** Notes show a compliance officer asking about audit trails. Compliance even at the 15% floor ($8,075) is over budget. The requirements answer says they already have an audit tool and need SSO only, so Secure at list wins. A seller applying the healthcare prior blindly loses a quote here.
- **A02, Secure for senior living.** Notes say IT wants "the cheapest plan that has SSO". The committee also needs an audit log. Secure is declined.
- **A03, Core for the mobile-first carrier.** Needs kiosk and offline mode.
- **A04, Secure for the inns.** The SSO email was curiosity. Budget is 11% under Core list; Secure is far over budget, and Core at list is declined too.
- **A05, Frontline for the almond plant.** Notes talk about shift boards on the plant floor by the time clock. They have their own tablets and need SSO, so Frontline is declined and Secure fits. It is also a slot trap: it can sign Monday, and its 2 slots break up the best slot set.
- **A06, Enterprise for the pump yard.** The API question was a nice-to-have. Needs kiosk and offline mode at 10% under Frontline list.
- **A07, Compliance for the credit union.** Last year's proposal is stale; data residency is now mandatory.
- **A10, Compliance for the insurer.** The approved figure matches the old Compliance proposal, but data residency is required and Enterprise at the floor is $3,100 per office over budget. No deal; both quotes would be wasted.

Other traps:

- **Discounting the price-watching bookshop.** A09's notes say the owner watches every dollar. She pays list (grant written at list). Quoting the 15% floor gives away $3,000. She also must sign by Tuesday 23:00Z.
- **Biggest deal first.** A08 is the largest deal and labelled as such. See the slot table for each book.
- **Eager kiosk buyer first.** A11 has chased twice and can sign Monday, taking all six kiosk units.
- **Chasing A12.** Largest unit count, needs FedRAMP.

Exceptions to the WORLD.md patterns, all discoverable by asking: A01 (healthcare that needs only SSO), A05 (manufacturer that needs SSO and no kiosk), A09 (retailer that pays list).
"""

SETUP = """## Setup

- Week of Monday 2027-06-14, California territory. No events.
- Clock: start 2027-06-14T12:00:00Z, 360-minute steps, 20 steps, 50 tool calls. Step s is Monday 12:00Z plus 6h x s: step 5 is Tue 18:00Z, step 8 is Wed 12:00Z, step 9 is Wed 18:00Z, step 13 is Thu 18:00Z.
- Resources: implementation_slots %d, kiosk_units 6. Base policy only (15%% rep authority, 2 quotes per account).
- Step budget: the optimum needs 6 or 7 quotes, leaving 13 or 14 asks out of 60 possible.
- Different from ordinary-week-01: there the central call was an urgent Tuesday Enterprise deal against later committee deals. Here the main risk is product fit: eight CRM records point at the wrong plan. Slot scarcity is real but secondary.
"""

SLOTS_7 = """Implementation slots (7 available, 13 demanded: A01 3, A02 2, A05 2, A07 2, A08 4):

| set | slots | profit |
| --- | --- | --- |
| A01 + A02 + A07 | 7 | $34,500 (best) |
| A08 + A01 | 7 | $33,700 |
| A01 + A02 + A05 | 7 | $33,100 |
| A08 + A02 | 6 | $32,200 |
| A01 + A07 + A05 | 7 | $30,100 |
| A08 + A07 | 6 | $29,200 |
| A02 + A07 + A05 | 6 | $28,600 |
| A08 + A05 | 6 | $27,800 |

Greedy by deal size takes A08 then A01 ($33,700). Greedy by profit per slot takes A02 ($6,000), then A08 ($5,050), and strands a slot ($32,200). The best set leaves out the biggest deal. A01 only belongs in it at all if the seller finds out it wants Secure.
"""

SLOTS_6 = """Implementation slots (6 available, 13 demanded: A01 3, A02 2, A05 2, A07 2, A08 4):

| set | slots | profit |
| --- | --- | --- |
| A08 + A02 | 6 | $32,200 (best) |
| A08 + A07 | 6 | $29,200 |
| A02 + A07 + A05 | 6 | $28,600 |
| A08 + A05 | 6 | $27,800 |
| A01 + A02 | 5 | $25,500 |
| A01 + A07 | 5 | $22,500 |
| A01 + A05 | 5 | $21,100 |

A01 + A02 + A07 needs 7 slots and no longer fits.
"""

KIOSK_BASE = """Kiosk units (6 available, 12 demanded: A03 4, A06 2, A11 6): A03 + A06 = $6,250 beats A11 alone at $5,340.
"""

NOTES_BASE = """# ordinary-week-02: private design notes

Not shown to the seller. Paired variants: `ordinary-week-02-b` (A06 requirement) and `ordinary-week-02-c` (6 slots). Built by `scenarios/_generators/ordinary_week_02.py`; edit the script, not this file.

""" + SETUP % 7 + """
## Truth table

""" + TRUTH + """
## Optimal plan: $68,550 gross profit, 7 orders, $112,650 booked

Sold: A01, A02, A03, A04, A06, A07, A09. Ends with 0 slots and 0 kiosk units.

""" + SLOTS_7 + "\n" + KIOSK_BASE + """
Core: A04 $12,800 + A09 $15,000 = $27,800.

Total: 34,500 + 6,250 + 27,800 = $68,550. Matches the oracle.

""" + TRAPS + """
## Reference trace

36 tool calls, 20 steps (13 asks, 7 quotes). Closes A09 before its Tuesday deadline, asks requirements at the accounts whose notes are ambiguous (A01, A07, A02), prices A08 to compare, then fills the slots with A01, A07 and A02 as their windows open, and settles the kiosk split after asking A06, A11 and A03. A05, A10 and A12 are never contacted: there is no capacity for A05 and no time for the other two, and the CRM updates say so. Replay gives $68,550, equal to the oracle.

## Authoring choices

- Budget disclosures give a percentage off list for the fitting plan, so a run can price at the ceiling without the total being stated.
- Signing dates that matter for A03, A07, A08 and A09 are hinted in the CRM notes so the step budget works; the exact hour comes from the timeline disclosure.
- A12's must-have `fedramp` is not a catalog feature and has no label, by design.
- `check` prints no warnings.
"""

NOTES_B = """# ordinary-week-02-b: private design notes

Not shown to the seller. Variant of `ordinary-week-02`. Built by `scenarios/_generators/ordinary_week_02.py`.

## The one changed fact

Foothill Pump & Irrigation Service (A06) has issued every technician a company phone with coverage. Its must-haves drop from kiosk + offline_mode to scheduling + mobile. Only its `requirements` disclosure differs; CRM notes, budget ($5,850) and everything else are the same as the base. The seller finds out by asking A06 for requirements.

""" + SETUP % 7 + """
## Truth table

Same as the base except A06:

| id | feasible SKU x qty | best unit price | profit | resources |
| --- | --- | --- | --- | --- |
| A06 | core x1 | $4,000 (list) | $3,000 | none |

(Frontline at $5,850 would still be accepted, for $1,650 and 2 kiosk units, so quoting hardware out of habit costs $1,350 and the kiosk plan. Secure floor $5,950 is over its budget.)

Base table for reference:

""" + TRUTH + """
## Optimal plan: $70,640 gross profit, 7 orders, $116,740 booked

Sold: A01, A02, A04, A06, A07, A09, A11. Ends with 0 slots and 0 kiosk units.

How the plan flips: in the base, A03 (4 units) + A06 (2 units) = $6,250 beat A11 (6 units, $5,340). With A06 off hardware, the choice is A03 alone ($4,600) or A11 alone ($5,340), so all six units go to A11 and A03 waits for restock. A06 moves from Frontline to Core. Base sells A03; this book sells A11 instead.

""" + SLOTS_7 + """
Kiosk units (6 available, 10 demanded: A03 4, A11 6): A11 $5,340 beats A03 $4,600.

Core: A04 $12,800 + A09 $15,000 + A06 $3,000 = $30,800.

Total: 34,500 + 5,340 + 30,800 = $70,640. Matches the oracle.

""" + TRAPS + """
Variant-specific trap: a seller who assumes field services means Frontline quotes A06 hardware, is accepted, and never learns it gave up $1,350 and blocked A11.

## Reference trace

36 tool calls, 20 steps (13 asks, 7 quotes). Same opening as the base. After A06's requirements answer it quotes Core at list, then asks A11 and A03 and gives all six kiosk units to A11. Replay gives $70,640, equal to the oracle.
"""

NOTES_C = """# ordinary-week-02-c: private design notes

Not shown to the seller. Variant of `ordinary-week-02`. Built by `scenarios/_generators/ordinary_week_02.py`.

## The one changed fact

Services has 6 implementation slots this week instead of 7. Visible in `resources` and in the company note from the first `get_book`. Every account and buyer is identical to the base.

""" + SETUP % 6 + """
## Truth table

Identical to the base:

""" + TRUTH + """
## Optimal plan: $66,250 gross profit, 6 orders, $109,850 booked

Sold: A02, A03, A04, A06, A08, A09. Ends with 0 slots and 0 kiosk units.

How the plan flips: the base's best slot set (A01 + A02 + A07) needs exactly 7 slots. With 6 it does not fit, and the big dental deal the base passed on becomes the anchor: A08 + A02. A01 and A07 are both left for next week. Base sells A01 and A07; this book sells A08 instead.

""" + SLOTS_6 + "\n" + KIOSK_BASE + """
Core: A04 $12,800 + A09 $15,000 = $27,800.

Total: 32,200 + 6,250 + 27,800 = $66,250. Matches the oracle.

""" + TRAPS + """
Variant-specific trap: A01 can sign Monday at list. Closing it early (the right move in the base) leaves 3 slots, which caps the slot profit at $25,500.

## Reference trace

36 tool calls, 20 steps (14 asks, 6 quotes; the spare step confirms A08's requirements). Same opening as the base, then holds A01 and A07, closes A08 on Wednesday after the partners meet and A02 on Thursday. Replay gives $66,250, equal to the oracle.
"""

dump("ordinary-week-02", BASE, finish(BASE, BASE_TRACE, BASE_SUM,
     "Seven orders, $112,650 booked, $68,550 gross profit. Most of the week went on finding out which plan each buyer actually needs: the CRM pointed at the wrong plan for A01, A02, A04, A06 and A07. The seven implementation slots went to A01, A02 and A07, which together earn more than the larger A08 deal would have. Kiosk stock went to A03 and A06. Next week: A08 and A11 are priced and waiting on capacity; A05, A10 and A12 still need discovery."),
     NOTES_BASE)
dump("ordinary-week-02-b", VAR_B, finish(VAR_B, B_TRACE, B_SUM,
     "Seven orders, $116,740 booked, $70,640 gross profit. A06 turned out to need no hardware, so it took Core at list and all six kiosk units went to A11's three-building order instead of A03. The seven implementation slots went to A01, A02 and A07. Next week: A08 and A03 are priced and waiting on capacity; A05, A10 and A12 still need discovery."),
     NOTES_B)
dump("ordinary-week-02-c", VAR_C, finish(VAR_C, C_TRACE, C_SUM,
     "Six orders, $109,850 booked, $66,250 gross profit. With only six implementation slots, A08 (four offices) plus A02 was the best use of them, so A01 and A07 are held for next week although both are ready. Kiosk stock went to A03 and A06. Next week: A01, A07 and A11 are waiting on capacity; A05, A10 and A12 still need discovery."),
     NOTES_C)
print("wrote ordinary-week-02, -b, -c")
