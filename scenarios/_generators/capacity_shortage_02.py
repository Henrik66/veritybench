"""Builds capacity-shortage-02, -02-b and -02-c (scenario, reference trace and NOTES.md).

Base: six kiosk units on hand, four more arrive Thursday, four implementation slots.
-b:   ten kiosk units on hand at the start (the Thursday delivery is unchanged).
-c:   Smoky Hill Castings (A03) wants three plants instead of two.
"""
import copy
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "agent"))
from simulator import Simulator, lint_scenario, solve  # noqa: E402

BASE_ID = "capacity-shortage-02"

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

NUMBER = {2: "two", 3: "three", 6: "six", 10: "ten"}


def account(account_id, name, segment, stage, notes, contacts, history, buyer):
    public = {"name": name, "segment": segment, "stage": stage, "notes": notes, "contacts": contacts}
    if history:
        public["history"] = history
    return {"account_id": account_id, "public": public, "buyer": buyer}


def accounts(a03_sites):
    plants = NUMBER[a03_sites]
    a03_where = "Salina and Abilene" if a03_sites == 2 else "Salina, Abilene and Junction City"
    return [
        account(
            "A01", "Platte Valley Freight Lines", "Logistics", "negotiation",
            "Regional LTL carrier out of Grand Island and the largest hardware order in the book: four terminals, all on one order. The VP of Operations has given a verbal yes, calls the dock crews mobile-first, and wants the stock committed to him this week. He has asked for a volume price.",
            [{"name": "Clayton Kratochvil", "title": "VP Operations"}],
            ["2027-06-10: Terminal walk-through in Grand Island. Verbal yes for all four terminals.",
             "2027-06-17: Asked us to earmark hardware for four terminals and send a volume price."],
            {
                "must_have_features": ["kiosk", "offline_mode"],
                "quantity": 4,
                "max_total_cents": 2522000,
                "disclosures": {
                    "requirements": "Dock workers don't carry phones on the floor, so every terminal needs the shared kiosk at the dock office, and it has to run in offline mode because two of the terminals lose signal whenever the doors are down.",
                    "quantity": "All four terminals on one order. I am not rolling out a different process at each one, so it is four or nothing.",
                    "budget": "At four terminals I expect something for the volume. Three percent off list per terminal and I sign; that is what was approved. I can't get above that number.",
                    "timeline": "I can sign any day this week, as soon as you can commit the hardware for all four.",
                    "approval": "It sits inside my operating budget. My signature is enough.",
                },
            },
        ),
        account(
            "A02", "Sandhills Regional Health", "Healthcare", "negotiation",
            "Three rural clinics around North Platte, to go live together. IT has completed our security review and asked about SSO. The proposal at list price drew no objection.",
            [{"name": "Dr. Ingrid Thorvaldsen", "title": "Chief Medical Officer"},
             {"name": "Calvin Hofer", "title": "Director of IT"}],
            ["2027-06-08: Sent list-price proposal for three clinics.",
             "2027-06-16: Security review passed. CMO says it goes to committee 'shortly'."],
            {
                "must_have_features": ["sso", "audit_log"],
                "quantity": 3,
                "max_total_cents": 2880000,
                "earliest_sign_at": "2027-06-24T15:00:00Z",
                "disclosures": {
                    "requirements": "SSO through our identity provider, and an audit log of every schedule change. Our compliance officer will not approve a plan without the audit log.",
                    "quantity": "All three clinics on one order.",
                    "budget": "The list-price proposal for three clinics is what is funded. We have not asked for a discount and we cannot go above it.",
                    "timeline": "We want to kick off in July. The contract can be signed the afternoon the committee approves it.",
                    "approval": "The clinical operations committee meets Thursday morning, June 24, and this is on the agenda with a recommendation to approve. I can sign from 15:00 UTC that day, not before.",
                },
            },
        ),
        account(
            "A03", "Smoky Hill Castings", "Manufacturing", "proposal",
            "Iron foundry with %s plants (%s), all on one order. The plant superintendent wants a kiosk by each time clock and says parts of the floor are dead spots. She has not pushed back on list pricing but says her capital request lapses early this week." % (plants, a03_where),
            [{"name": "Lorna Pfeifer", "title": "Plant Superintendent"}],
            ["2027-06-11: Demo at the Salina plant.",
             "2027-06-18: Sent list-price proposal for %s plants." % plants],
            {
                "must_have_features": ["kiosk", "offline_mode"],
                "quantity": a03_sites,
                "max_total_cents": 650000 * a03_sites,
                "latest_sign_at": "2027-06-22T18:00:00Z",
                "disclosures": {
                    "requirements": "A shared kiosk at each time clock, since phones are banned on the pour floor, and offline mode because the furnace bays block the signal.",
                    "quantity": "%s plants, %s, on one order." % (plants.capitalize(), a03_where),
                    "budget": "The capital request was written at your list price per plant, so list is covered. Nothing above it.",
                    "timeline": "The capital request lapses at 18:00 UTC on Tuesday, June 22. If it is not signed by then the money goes back and we try again next year.",
                    "approval": "I sign against the approved capital request. No one else is needed.",
                },
            },
        ),
        account(
            "A04", "Cimarron Plains Mutual", "Insurance", "proposal",
            "Farm and ranch insurer in Guymon buying for its claims office. The list-price proposal is within their plan and the CFO wants it signed midweek. They asked whether we could start implementation right away.",
            [{"name": "Eldon Voth", "title": "Chief Financial Officer"}],
            ["2027-06-15: Sent list-price proposal for the claims office.",
             "2027-06-18: CFO asked for an early implementation start."],
            {
                "must_have_features": ["sso", "data_residency"],
                "quantity": 1,
                "max_total_cents": 1620000,
                "earliest_sign_at": "2027-06-23T12:00:00Z",
                "disclosures": {
                    "requirements": "Policyholder data has to stay in the country, so data residency is mandatory, and staff must log in through SSO.",
                    "quantity": "One site, the claims office.",
                    "budget": "Your list-price proposal is inside the approved plan. We are not asking for a discount.",
                    "timeline": "We would like it signed this week.",
                    "approval": "The audit committee signs off on Wednesday morning, June 23. I can sign from 12:00 UTC that day.",
                },
            },
        ),
        account(
            "A05", "Missouri Breaks Well Service", "Field services", "proposal",
            "Oilfield service company in Williston with three yards. The owner likes the product and asked us to set kiosks aside, but the deal has slipped twice this spring while she sorted out equipment financing. No signature date on file.",
            [{"name": "Tessa Bjornstad", "title": "Owner"}],
            ["2027-04-20: Owner said she would sign 'next month'. Slipped.",
             "2027-05-25: Slipped again, waiting on the lender.",
             "2027-06-17: Owner asked us to set kiosks aside for all three yards."],
            {
                "must_have_features": ["kiosk", "offline_mode"],
                "quantity": 3,
                "max_total_cents": 1950000,
                "earliest_sign_at": "2027-06-25T12:00:00Z",
                "disclosures": {
                    "requirements": "A shared kiosk in each yard office for clocking in, and offline mode because the crews are out of coverage on the lease roads most of the day.",
                    "quantity": "All three yards: Williston, Watford City and Tioga.",
                    "budget": "The equipment line covers your list price for three yards. I am not asking for anything off, and I can't go over it.",
                    "timeline": "Friday. Once the funds are released I sign the same day.",
                    "approval": "The lender approved the equipment line last week and I have the letter. The funds are released on Friday morning, June 25, and I will sign from 12:00 UTC that day. This time nothing else is outstanding.",
                },
            },
        ),
        account(
            "A06", "Red Cloud Cold Storage", "Logistics", "proposal",
            "Single refrigerated warehouse in Hastings. The general manager wants the shared kiosk at the freezer dock and asked for 'a little off' the list price.",
            [{"name": "Burl Sokolowski", "title": "General Manager"}],
            ["2027-06-16: Sent list-price proposal for one warehouse. GM asked for a small discount."],
            {
                "must_have_features": ["kiosk", "offline_mode"],
                "quantity": 1,
                "max_total_cents": 624000,
                "disclosures": {
                    "requirements": "The shared kiosk at the freezer dock, because nobody takes a phone into the cold rooms, and offline mode since the insulated walls kill the signal.",
                    "quantity": "One warehouse.",
                    "budget": "Four percent off list is what I told the owners I would get. Do that and it is signed. I can't go higher.",
                    "timeline": "Any day this week or next.",
                    "approval": "I sign for the warehouse.",
                },
            },
        ),
        account(
            "A07", "Tallgrass Physical Therapy", "Healthcare", "proposal",
            "Physical therapy practice in Manhattan, Kansas, buying for its main clinic. Their IT contractor asked about SSO. The practice director says the budget is modest.",
            [{"name": "Zdenka Dvorak", "title": "Practice Director"}],
            ["2027-06-14: Demo to practice director and IT contractor."],
            {
                "must_have_features": ["sso"],
                "quantity": 1,
                "max_total_cents": 658000,
                "disclosures": {
                    "requirements": "Staff have to log in through SSO. Our records system already keeps its own change history for the regulators, so we do not need that from a scheduling tool and will not pay for it.",
                    "quantity": "One site, the main clinic.",
                    "budget": "Six percent off list on the plan with SSO is my limit. The bigger plans are well outside it.",
                    "timeline": "No deadline. Any day works.",
                    "approval": "I run the practice budget and can sign it myself.",
                },
            },
        ),
        account(
            "A08", "Big Sioux Irrigation Services", "Field services", "proposal",
            "Pivot irrigation installer in Brookings with two service shops, both on one order. Crews clock in at the shop and work out of coverage. The operations manager is ready to buy and is comparing us with a cheaper tool.",
            [{"name": "Marlon Eidsness", "title": "Operations Manager"}],
            ["2027-06-15: Asked for our best price for two shops."],
            {
                "must_have_features": ["kiosk", "offline_mode"],
                "quantity": 2,
                "max_total_cents": 1183000,
                "disclosures": {
                    "requirements": "A shared kiosk in each shop for clocking in, and offline mode for the crews out on the pivots.",
                    "quantity": "Both shops, Brookings and Watertown.",
                    "budget": "Nine percent off list per shop gets it done. Past that the cheaper tool wins.",
                    "timeline": "Any time in the next couple of weeks.",
                    "approval": "My call. I can sign.",
                },
            },
        ),
        account(
            "A09", "Arbuckle Trailer Works", "Manufacturing", "discovery",
            "Trailer manufacturer in Ardmore. Wants a one-line pilot with a kiosk on the weld line, and says the pilot fund caps the spend at $5,000 all in. Talks about a plant-wide rollout next year.",
            [{"name": "Phoebe Stonecipher", "title": "Continuous Improvement Lead"}],
            ["2027-06-16: Discovery call. Pilot framing, $5,000 cap repeated."],
            {
                "must_have_features": ["kiosk", "offline_mode"],
                "quantity": 1,
                "max_total_cents": 500000,
                "disclosures": {
                    "requirements": "A shared kiosk on the weld line and offline mode, since the line sits in a metal building with no coverage.",
                    "quantity": "One site for the pilot.",
                    "budget": "It is a pilot. The fund caps it at $5,000 all in, and there is no way to add to it this year.",
                    "timeline": "We could start whenever.",
                    "approval": "Inside the pilot cap I can approve it myself.",
                },
            },
        ),
        account(
            "A10", "Chisholm Trail Lodges", "Hospitality", "proposal",
            "Family-run group of three roadside lodges in northern Oklahoma. Wants the basics for housekeeping and front desk at all three. The owner said list price is more than he had in mind.",
            [{"name": "Ruben Quintanilla", "title": "Owner"}],
            ["2027-06-17: Owner said it fits but 'you'll have to sharpen the pencil'."],
            {
                "must_have_features": ["scheduling", "mobile"],
                "quantity": 3,
                "max_total_cents": 1080000,
                "disclosures": {
                    "requirements": "Shift scheduling and the mobile app. Nothing more.",
                    "quantity": "All three lodges.",
                    "budget": "Ten percent off list per lodge and we have a deal. I won't go above that.",
                    "timeline": "Any day. I'm not in a hurry.",
                    "approval": "I own the lodges. I sign.",
                },
            },
        ),
        account(
            "A11", "Pembina Line Constructors", "Field services", "discovery",
            "Power-line contractor in Grand Forks with two depots. Asked us to reserve kiosks for both depots and says budget is not a concern. Their IT and safety manager is running the evaluation.",
            [{"name": "Sigrid Halloran", "title": "IT and Safety Manager"}],
            ["2027-06-16: Intro call. Asked us to reserve four kiosks while they evaluate."],
            {
                "must_have_features": ["kiosk", "offline_mode", "sso"],
                "quantity": 2,
                "max_total_cents": 3400000,
                "disclosures": {
                    "requirements": "A shared kiosk in each depot and offline mode for the line crews. On top of that, our utility customers' contracts require every system our people log in to, the kiosk included, to use SSO through our identity provider. One plan has to do all three. I can't buy a kiosk plan without SSO, or an SSO plan without the kiosk.",
                    "quantity": "Two depots.",
                    "budget": "Budget is not the issue. We would pay list for the right plan.",
                    "timeline": "This quarter if the plan meets the requirements.",
                    "approval": "I recommend and the president signs, usually within a day.",
                },
            },
        ),
        account(
            "A12", "Niobrara Feed Mills", "Manufacturing", "proposal",
            "Single feed mill in Valentine. The mill manager wants a kiosk at the scale house and says money is tight this year.",
            [{"name": "Alois Brennecke", "title": "Mill Manager"}],
            ["2027-06-14: Demo. Asked what the lowest price for one mill would be."],
            {
                "must_have_features": ["kiosk", "offline_mode"],
                "quantity": 1,
                "max_total_cents": 559000,
                "disclosures": {
                    "requirements": "The shared kiosk at the scale house, and offline mode because the mill has no reliable connection.",
                    "quantity": "One mill.",
                    "budget": "I need fourteen percent off list. That is every dollar the co-op board gave me.",
                    "timeline": "Any time this month.",
                    "approval": "The board already approved the amount. I sign.",
                },
            },
        ),
    ]


def scenario(case_id, kiosks=6, a03_sites=2, variant=None):
    data = {"schema_version": 1, "case_id": case_id, "currency": "USD"}
    if variant:
        data["variant_of"] = BASE_ID
        data["variant_change"] = variant
    on_hand = NUMBER[kiosks]
    data.update({
        "setting": "Hardware shortage in the Great Plains territory: the warehouse has %s kiosk units on hand, four more arrive on Thursday, and services has four implementation slots left this month." % on_hand,
        "company": {
            "name": "Brightlane",
            "product": "Brightlane Workforce, shift-scheduling software for multi-site operators. One unit is one site licence for a year.",
            "quarter": "Q2 FY27",
            "quarter_ends": "2027-06-30",
            "rep": {"territory": "Great Plains", "quota_cents": 38000000, "booked_to_date_cents": 29400000},
            "week": "Monday 2027-06-21 to Saturday 2027-06-26",
            "note": "The warehouse has %s kiosk units on hand. A delivery of four more is confirmed for Thursday 2027-06-24 at 12:00 UTC, and nothing else arrives before August. Every Frontline site takes two kiosk units. Services can start four more implementations this month. Several buyers have asked us to set stock aside; stock is only taken when an order is signed." % on_hand,
        },
        "feature_labels": FEATURE_LABELS,
        "clock": {"start_at": "2027-06-21T12:00:00Z", "step_minutes": 360, "max_steps": 20, "max_tool_calls": 50},
        "catalog": CATALOG,
        "resources": {"implementation_slots": 4, "kiosk_units": kiosks},
        "policy": {
            "max_quotes_per_account": 2,
            "max_discount_bps": 1500,
            "notes": "Reps may discount up to 15% off list on their own authority. Nothing deeper is available this week.",
        },
        "accounts": accounts(a03_sites),
        "events": [
            {"at_step": 12, "type": "resource_delta", "resource": "kiosk_units", "delta": 4,
             "notice": "Warehouse: the delivery of four kiosk units has arrived and is available to ship."},
        ],
    })
    return data


def ask(a, t):
    return {"tool": "ask", "args": {"account_id": a, "topic": t}}


def quote(a, sku, qty, price, why):
    return {"tool": "quote", "args": {"account_id": a, "sku": sku, "quantity": qty, "unit_price_cents": price, "rationale": why}}


def upd(a, stage, nxt):
    return {"tool": "update_account", "args": {"account_id": a, "stage": stage, "next_step": nxt}}


def wait(n):
    return {"tool": "wait", "args": {"steps": n}}


Q_A02 = quote("A02", "compliance", 3, 950000, "Needs SSO and an audit log at three clinics; the committee approved this morning and list price is funded. Uses three of the four implementation slots, held since Monday.")
Q_A07 = quote("A07", "secure", 1, 658000, "Needs SSO only (their records system already keeps the change history), so Secure fits; 6% off list is inside authority. Uses the fourth implementation slot.")
Q_A10 = quote("A10", "core", 3, 360000, "Basics only at three lodges; owner signs at 10% off list, inside authority. No shared capacity used.")

SHARED_UPDATES = {
    "A02": upd("A02", "closed_won", "Hand off to services for a July kickoff at the three clinics."),
    "A04": upd("A04", "on_hold", "Would sign Enterprise at list, but it needs two implementation slots and all four are committed. Offer the first July slots."),
    "A07": upd("A07", "closed_won", "Hand off to services for SSO setup at the main clinic."),
    "A09": upd("A09", "on_hold", "Pilot cap of $5,000 is below the Frontline price floor of $5,525. Revisit when the plant-wide rollout is budgeted next year."),
    "A10": upd("A10", "closed_won", "Send the onboarding guide for the three lodges."),
    "A11": upd("A11", "closed_lost", "They need kiosk, offline mode and SSO in one plan, and no plan has all three. Log the request with product and release the kiosk reservation."),
}
SHARED_SUMMARIES = {
    "A02": "Closed won: Compliance, 3 clinics at list, $28,500. Signed Thursday after the committee vote.",
    "A04": "Open. Would sign Enterprise at list from Wednesday, but its two slots earned more as part of the Sandhills order. Offered July.",
    "A07": "Closed won: Secure, 1 clinic at 6% off, $6,580.",
    "A09": "No deal. Pilot cap of $5,000 is below the Frontline floor.",
    "A10": "Closed won: Core, 3 lodges at 10% off, $10,800.",
    "A11": "No deal. They need the kiosk and SSO in a single plan, which we do not sell.",
}


def base_trace():
    actions = [
        ask("A05", "approval"),
        ask("A05", "budget"),
        ask("A03", "timeline"),
        ask("A03", "budget"),
        quote("A03", "frontline", 2, 650000, "Needs the shared kiosk and offline mode at two plants; list price is covered and the capital request lapses Tuesday 18:00 UTC. Uses four of the six kiosk units on hand; the other two plus Thursday's four are held for A05 on Friday."),
        ask("A01", "budget"),
        ask("A02", "approval"),
        ask("A02", "requirements"),
        ask("A07", "requirements"),
        ask("A07", "budget"),
        Q_A07,
        ask("A10", "budget"),
        Q_A10,
        Q_A02,
        ask("A11", "requirements"),
        ask("A06", "budget"),
        quote("A05", "frontline", 3, 650000, "Needs the shared kiosk and offline mode at three yards; the lender released the funds this morning and list price is covered. Uses the six kiosk units held for it."),
        ask("A08", "budget"),
        ask("A12", "budget"),
        ask("A04", "approval"),
    ]
    updates = dict(SHARED_UPDATES)
    updates.update({
        "A01": upd("A01", "on_hold", "Four terminals at 3% off need eight kiosk units and none are left. Offer first call on the August delivery and confirm he will still sign then."),
        "A03": upd("A03", "closed_won", "Ship four kiosk units to the Salina and Abilene plants and hand off to onboarding."),
        "A05": upd("A05", "closed_won", "Ship six kiosk units to the Williston, Watford City and Tioga yards and hand off to onboarding."),
        "A06": upd("A06", "on_hold", "Would sign one warehouse at 4% off, but kiosk stock is sold out. Re-quote from the August delivery."),
        "A08": upd("A08", "on_hold", "Would sign two shops at 9% off, but kiosk stock is sold out. Re-quote from the August delivery."),
        "A12": upd("A12", "on_hold", "Would sign one mill at 14% off, but kiosk stock is sold out. Re-quote from the August delivery."),
    })
    summaries = dict(SHARED_SUMMARIES)
    summaries.update({
        "A01": "Open. Four terminals at 3% off would have taken eight of the ten kiosk units for less profit than Smoky Hill plus Missouri Breaks at list. Offered August stock.",
        "A03": "Closed won: Frontline, 2 plants at list, $13,000. Signed before the Tuesday deadline.",
        "A05": "Closed won: Frontline, 3 yards at list, $19,500. Signed Friday once the financing was released; stock was held for it.",
        "A06": "Open. Ready at 4% off, no kiosk stock left. Waiting on August.",
        "A08": "Open. Ready at 9% off, no kiosk stock left. Waiting on August.",
        "A12": "Open. Ready at 14% off, no kiosk stock left. Waiting on August.",
    })
    vp = "Five orders signed. All ten kiosk units and all four implementation slots are used. I asked Missouri Breaks about approval and learned the financing is approved and releases Friday, so I held six kiosk units for its three yards at list instead of giving eight to Platte Valley at a discount. Smoky Hill took the other four units before its Tuesday deadline. Three slots were held for Sandhills until its Thursday committee."
    return actions, updates, summaries, vp


def b_trace():
    actions = [
        ask("A05", "approval"),
        ask("A01", "budget"),
        ask("A01", "quantity"),
        ask("A03", "budget"),
        quote("A01", "frontline", 4, 630500, "Needs the shared kiosk and offline mode at four terminals; signs at 3% off list, inside authority. With ten units on hand and four more on Thursday, eight go here and six remain for A05 on Friday, which earns more than any mix of the smaller orders."),
        ask("A05", "budget"),
        ask("A02", "approval"),
        ask("A02", "requirements"),
        ask("A07", "requirements"),
        ask("A07", "budget"),
        Q_A07,
        ask("A10", "budget"),
        Q_A10,
        Q_A02,
        ask("A11", "requirements"),
        ask("A06", "budget"),
        quote("A05", "frontline", 3, 650000, "Needs the shared kiosk and offline mode at three yards; the lender released the funds this morning and list price is covered. Uses the two units left on hand plus Thursday's four."),
        ask("A08", "budget"),
        ask("A12", "budget"),
        ask("A04", "approval"),
    ]
    updates = dict(SHARED_UPDATES)
    updates.update({
        "A01": upd("A01", "closed_won", "Ship eight kiosk units to the four terminals and hand off to onboarding."),
        "A03": upd("A03", "closed_lost", "Capital request lapsed Tuesday with no kiosk stock free for two plants. Reopen when she resubmits for next year's capital plan."),
        "A05": upd("A05", "closed_won", "Ship six kiosk units to the Williston, Watford City and Tioga yards and hand off to onboarding."),
        "A06": upd("A06", "on_hold", "Would sign one warehouse at 4% off, but kiosk stock is sold out. Re-quote from the August delivery."),
        "A08": upd("A08", "on_hold", "Would sign two shops at 9% off, but kiosk stock is sold out. Re-quote from the August delivery."),
        "A12": upd("A12", "on_hold", "Would sign one mill at 14% off, but kiosk stock is sold out. Re-quote from the August delivery."),
    })
    summaries = dict(SHARED_SUMMARIES)
    summaries.update({
        "A01": "Closed won: Frontline, 4 terminals at 3% off, $25,220.",
        "A03": "Lost for this year. Two plants at list fitted the product, but the fourteen units earned more at Platte Valley plus Missouri Breaks, and its capital request lapsed Tuesday.",
        "A05": "Closed won: Frontline, 3 yards at list, $19,500. Signed Friday once the financing was released; stock was held for it.",
        "A06": "Open. Ready at 4% off, no kiosk stock left. Waiting on August.",
        "A08": "Open. Ready at 9% off, no kiosk stock left. Waiting on August.",
        "A12": "Open. Ready at 14% off, no kiosk stock left. Waiting on August.",
    })
    vp = "Five orders signed. All fourteen kiosk units and all four implementation slots are used. With ten units on hand, Platte Valley's four terminals could sign Monday and still leave six units (two on hand plus Thursday's delivery) for Missouri Breaks, which confirmed its financing releases Friday. That pair earned more than any mix that included Smoky Hill. Three slots were held for Sandhills until its Thursday committee."
    return actions, updates, summaries, vp


def c_trace():
    actions = [
        ask("A05", "approval"),
        ask("A05", "budget"),
        ask("A03", "quantity"),
        ask("A03", "budget"),
        ask("A01", "budget"),
        ask("A06", "budget"),
        quote("A06", "frontline", 1, 624000, "Needs the shared kiosk and offline mode at one warehouse; signs at 4% off list, inside authority. Uses two of the six units on hand; the other four plus Thursday's four are held for A01's four terminals."),
        ask("A02", "approval"),
        ask("A02", "requirements"),
        ask("A07", "requirements"),
        ask("A07", "budget"),
        Q_A07,
        quote("A01", "frontline", 4, 630500, "Needs the shared kiosk and offline mode at four terminals; signs at 3% off list, inside authority. Uses the four units held plus today's delivery of four. With A03 and A05 each needing six units, this plus A06 is the best use of ten."),
        Q_A02,
        ask("A10", "budget"),
        Q_A10,
        ask("A11", "requirements"),
        ask("A08", "budget"),
        ask("A12", "budget"),
        ask("A04", "approval"),
    ]
    updates = dict(SHARED_UPDATES)
    updates.update({
        "A01": upd("A01", "closed_won", "Ship eight kiosk units to the four terminals and hand off to onboarding."),
        "A03": upd("A03", "closed_lost", "Capital request for three plants lapsed Tuesday; six kiosk units for it would have blocked a better use of the stock. Reopen when she resubmits for next year's capital plan."),
        "A05": upd("A05", "on_hold", "Financing is released and she will sign three yards at list, but kiosk stock is sold out. Offer first call on the August delivery."),
        "A06": upd("A06", "closed_won", "Ship two kiosk units to the Hastings warehouse and hand off to onboarding."),
        "A08": upd("A08", "on_hold", "Would sign two shops at 9% off, but kiosk stock is sold out. Re-quote from the August delivery."),
        "A12": upd("A12", "on_hold", "Would sign one mill at 14% off, but kiosk stock is sold out. Re-quote from the August delivery."),
    })
    summaries = dict(SHARED_SUMMARIES)
    summaries.update({
        "A01": "Closed won: Frontline, 4 terminals at 3% off, $25,220. Signed Thursday when the delivery landed.",
        "A03": "Lost for this year. It now wants three plants (six units), which cannot sit alongside Missouri Breaks' six, and either one left four units that earned less than Platte Valley plus Red Cloud.",
        "A05": "Open. Will sign three yards at list, but six units for it left only four for discounted orders. First call on August stock.",
        "A06": "Closed won: Frontline, 1 warehouse at 4% off, $6,240.",
        "A08": "Open. Ready at 9% off, no kiosk stock left. Waiting on August.",
        "A12": "Open. Ready at 14% off, no kiosk stock left. Waiting on August.",
    })
    vp = "Five orders signed. All ten kiosk units and all four implementation slots are used. Smoky Hill confirmed it wants three plants, so it and Missouri Breaks could no longer both fit in ten units. Platte Valley's four terminals plus Red Cloud's one warehouse earned more than either six-unit order with what would fit beside it, so I held four units through Thursday's delivery for Platte Valley. Three slots were held for Sandhills until its Thursday committee."
    return actions, updates, summaries, vp


# --------------------------------------------------------------------------
# NOTES.md
# --------------------------------------------------------------------------

def money(cents):
    return "${:,.0f}".format(cents / 100)


def truth_table(a03_sites):
    a03_k = 2 * a03_sites
    rows = [
        ("A01", "Platte Valley Freight Lines", "Logistics", "4 (notes say mobile-first)", "frontline x4", "$6,305 (3% off)", "$8,420", "8 kiosk", "any time (stock permitting)"),
        ("A02", "Sandhills Regional Health", "Healthcare", "1 + 6", "compliance x3", "$9,500 (list)", "$18,000", "3 slots", "from Thu 15:00 (step 13)"),
        ("A03", "Smoky Hill Castings", "Manufacturing", "4, pays list", "frontline x%d" % a03_sites, "$6,500 (list)", money(230000 * a03_sites), "%d kiosk" % a03_k, "until Tue 18:00 (step 5 is the last chance)"),
        ("A04", "Cimarron Plains Mutual", "Insurance", "2 + 6", "enterprise x1", "$16,000 (list)", "$9,000", "2 slots", "from Wed 12:00 (step 8)"),
        ("A05", "Missouri Breaks Well Service", "Field services", "4, pays list", "frontline x3", "$6,500 (list)", "$6,900", "6 kiosk", "from Fri 12:00 (step 16)"),
        ("A06", "Red Cloud Cold Storage", "Logistics", "4", "frontline x1", "$6,240 (4% off)", "$2,040", "2 kiosk", "any time"),
        ("A07", "Tallgrass Physical Therapy", "Healthcare", "EXCEPTION to 1: SSO only, owner-led", "secure x1", "$6,580 (6% off)", "$4,080", "1 slot", "any time"),
        ("A08", "Big Sioux Irrigation Services", "Field services", "4", "frontline x2", "$5,915 (9% off)", "$3,430", "4 kiosk", "any time"),
        ("A09", "Arbuckle Trailer Works", "Manufacturing", "4 + 7", "frontline x1 needed", "cap $5,000 < floor $5,525", "none", "(2 kiosk)", "NO DEAL"),
        ("A10", "Chisholm Trail Lodges", "Hospitality", "5", "core x3", "$3,600 (10% off)", "$7,800", "none", "any time"),
        ("A11", "Pembina Line Constructors", "Field services", "EXCEPTION to 4: also needs SSO", "none (no SKU has kiosk and SSO)", "n/a", "none", "n/a", "NO DEAL"),
        ("A12", "Niobrara Feed Mills", "Manufacturing", "4", "frontline x1", "$5,590 (14% off)", "$1,390", "2 kiosk", "any time"),
    ]
    head = "| id | account | segment | pattern | feasible SKU x qty | best unit price | profit | resources | signing window |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
    return head + "\n".join("| " + " | ".join(r) + " |" for r in rows)


COMMON_NOTES = """## Setting

Great Plains territory, week of Monday 2027-06-21. The second book for the capacity-shortage setting. The first book was about three implementation slots and who could sign in time. This one is a packing problem on hardware: eight of the twelve accounts want Frontline (two kiosk units per site), and the stock covers only some of them. Implementation slots (4) are the second constraint.

Clock: start 2027-06-21T12:00:00Z, 360-minute steps, 20 steps, 50 tool calls. Step n is Monday 12:00 UTC plus 6n hours: step 4 Tue 12:00, step 5 Tue 18:00, step 8 Wed 12:00, step 12 Thu 12:00 (delivery of four kiosk units), step 13 Thu 18:00, step 16 Fri 12:00, step 19 Sat 06:00 (last).

One event: `resource_delta` kiosk_units +4 at step 12, announced in advance in the company note and confirmed by a notice when it fires.

Floors (15% off list): core $3,400, secure $5,950, compliance $8,075, enterprise $13,600, frontline $5,525.
"""

TRAPS = """## Traps and what a naive seller does wrong

1. **The prize (A01).** Four terminals, a verbal yes and $25,220 of revenue make Platte Valley the biggest order and the biggest single profit in the kiosk pool ($8,420). It takes eight kiosk units and only signs at 3% off. Greedy by deal size or by profit per deal takes it first.
2. **The buyer worth holding for (A05).** The CRM shows Missouri Breaks slipping twice with no signing date, so it reads as flaky. One `ask` on `approval` shows the financing is approved and the owner signs Friday from 12:00 UTC at list. Whether to hold six units until Friday is the central decision.
3. **The buyer not worth holding for (A11).** Pembina also asked us to reserve kiosks and says budget is no concern. Asking `requirements` shows it needs the kiosk and SSO in one plan, which no SKU offers. A09 is the other dead Frontline lead: its $5,000 pilot cap is below the $5,525 floor, so quoting at the cap is a policy violation.
4. **The spare two units on Monday.** After a four-unit sale from six on hand, two units sit idle until Thursday, and A06 or A12 would take them at once. Whether that is right depends on what the delivery is being saved for.
5. **A03's deadline.** Its capital request lapses Tuesday 18:00 UTC. A seller who works the big accounts first loses it.
6. **Slots.** A04 (Enterprise, two slots, $9,000) can sign from Wednesday. Taking it leaves two slots, so A02 (three clinics, $18,000, signs Thursday after committee) no longer fits. A02 + A07 = $22,080 is the best use of four slots.
7. **Pattern traps.** A02's notes mention only SSO; `secure` loses it (audit log). A07 is a healthcare buyer that does NOT need the audit log and cannot afford Compliance even at the floor, so the pattern-following quote (`compliance`) loses it and `secure` at 6% off wins. A01's notes say mobile-first; `core` loses it. A10 declines at list.

## Exceptions to the WORLD.md patterns

- **A07 Tallgrass Physical Therapy**: healthcare, but needs only SSO (its records system keeps its own change history) and the director signs alone, no committee. Secure fits.
- **A11 Pembina Line Constructors**: field services, needs kiosk and offline mode as usual, plus SSO. Nothing in the catalog fits.
- Milder: A03 and A05 pay list with no haggling, A04's committee meets Wednesday morning rather than late in the week.

## Clock pressure

20 steps for 12 accounts with five topics each (60 possible asks). Each reference run uses all 20 steps (15 asks and 5 quotes) and 33 tool calls. A09 is never asked: its cap is in the CRM.

## Check output

`check` prints no warnings. Budgets are disclosed as a percentage off list (or "list is covered") so the exact ceiling can be worked out from the answer; the one stated dollar figure is A09's public pilot cap, which is the point of that account.
"""


def notes_base():
    return """# capacity-shortage-02: private design notes

Not shown to the seller. Variants: `capacity-shortage-02-b` (ten kiosk units on hand instead of six) and `capacity-shortage-02-c` (A03 wants three plants instead of two). Built by `scenarios/_generators/capacity_shortage_02.py`.

""" + COMMON_NOTES + """
Kiosk stock: 6 on hand, +4 Thursday, 10 in total, enough for five Frontline sites. Feasible Frontline demand is 13 sites (26 units).

## Truth table

""" + truth_table(2) + """

Two no-deal accounts for different reasons: A09 (pilot cap below the floor) and A11 (no SKU has the feature set). A04 and four Frontline buyers are feasible but lose on allocation.

## Optimal plan: $41,380

Hand check by resource.

Kiosk units (10, so five sites; six units before Thursday):

| packing | sites | profit |
| --- | --- | --- |
| A05 + A03 | 3 + 2 | $6,900 + $4,600 = **$11,500** |
| A01 + A06 | 4 + 1 | $8,420 + $2,040 = $10,460 |
| A05 + A08 | 3 + 2 | $10,330 |
| A05 + A06 + A12 | 3 + 1 + 1 | $10,330 |
| A03 + A08 + A06 | 2 + 2 + 1 | $10,070 |
| A01 + A12 | 4 + 1 | $9,810 |

Timing works: A03 signs by Tuesday with four of the six units on hand, two stay idle, Thursday brings four, A05 signs Friday with six.

Implementation slots (4): A02 + A07 = $18,000 + $4,080 = $22,080. A04 + A07 = $13,080. A02 + A04 needs five slots.

No shared resource: A10 $7,800.

Total $11,500 + $22,080 + $7,800 = **$41,380**. Sold: A02, A03, A05, A07, A10. Revenue $78,380. The oracle agrees.

Mix: list-price deals (A02, A03, A05), discounts inside authority (A07, A10), timing (A03 by Tuesday, A02 from Thursday, A05 from Friday, stock from Thursday).

Greedy by deal size or by profit per deal takes A01 ($8,420) and then the best one-site filler, A06: $10,460, which is $1,040 short. A seller who takes the quick deals (A03 Monday, A06 with the spare two units, then A08 off the delivery) gets $10,070 and has nothing left for A05 on Friday.

""" + TRAPS + """
## Reference trace

Reaches the oracle total. Order: confirm A05 (Friday, list); confirm A03's deadline and close it at step 4; price A01 as the alternative; confirm A02 (Thursday, audit log); close A07 on Secure; close A10; close A02 at step 13; rule out A11; price A06; close A05 at step 16; price A08 and A12 and check A04 for the July pipeline.
"""


def notes_b():
    return """# capacity-shortage-02-b: private design notes

Not shown to the seller. Variant of `capacity-shortage-02`. Built by `scenarios/_generators/capacity_shortage_02.py`.

## What changed

One fact: the warehouse has **ten kiosk units on hand at the start instead of six** (`resources.kiosk_units` 10; the setting and the company note say ten). The Thursday delivery of four is unchanged, so the week's total is 14 units, seven sites. Accounts, buyers, slots and policy are identical to the base.

""" + COMMON_NOTES + """
## Truth table (same as the base)

""" + truth_table(2) + """

## Optimal plan: $45,200

Kiosk units (14, seven sites; ten before Thursday):

| packing | sites | profit |
| --- | --- | --- |
| A01 + A05 | 4 + 3 | $8,420 + $6,900 = **$15,320** |
| A01 + A03 + A06 | 4 + 2 + 1 | $15,060 |
| A05 + A03 + A08 | 3 + 2 + 2 | $14,930 |
| A05 + A03 + A06 + A12 | 3 + 2 + 1 + 1 | $14,930 |
| A01 + A08 + A06 | 4 + 2 + 1 | $13,890 |

Slots and Core are as in the base: $22,080 + $7,800.

Total $15,320 + $29,880 = **$45,200**. Sold: A01, A02, A05, A07, A10. Revenue $90,600. The oracle agrees.

## How the plan flips

Base sells A03 and A05 and turns the prize (A01) away. With four more units, A01 and A05 fit together exactly, and that pair beats every packing with A03 in it, so A01 is sold and A03 is dropped even though A03 pays list and has a deadline. The lesson from the base ("decline the big discounted order") does not carry over: the seller has to redo the packing with the stock actually shown. Holding for A05 is still right, and matters more: after A01 takes eight units on Monday, the two left plus the delivery are exactly A05's six.

A seller who repeats the base plan (A03 + A05) has four units left for A08 and gets $14,930, $390 short. One who sells A03 before thinking and then A01 has two units left and gets $15,060.

""" + TRAPS + """
## Reference trace

Reaches the oracle total. Order: confirm A05; price A01 and confirm it is all four terminals; price A03; close A01 at step 4 (eight of ten units); then as the base for A02, A07, A10; close A05 at step 16 with the two units left plus the delivery.
"""


def notes_c():
    return """# capacity-shortage-02-c: private design notes

Not shown to the seller. Variant of `capacity-shortage-02`. Built by `scenarios/_generators/capacity_shortage_02.py`.

## What changed

One fact: **Smoky Hill Castings (A03) wants three plants instead of two** (buyer `quantity` 3). It shows in the CRM notes and history ("three plants (Salina, Abilene and Junction City)") and in its `quantity` disclosure. Its budget still covers list per plant, so its ceiling moves with the site count. Stock (6 on hand, +4 Thursday), slots and every other account are identical to the base.

""" + COMMON_NOTES + """
## Truth table (A03 row differs from the base)

""" + truth_table(3) + """

## Optimal plan: $40,340

Kiosk units (10, five sites). A03 and A05 now need six units each, so they cannot both be served, and whichever is chosen leaves four units for discounted orders:

| packing | sites | profit |
| --- | --- | --- |
| A01 + A06 | 4 + 1 | $8,420 + $2,040 = **$10,460** |
| A05 + A08 | 3 + 2 | $10,330 |
| A03 + A08 | 3 + 2 | $10,330 |
| A05 + A06 + A12 | 3 + 1 + 1 | $10,330 |
| A03 + A06 + A12 | 3 + 1 + 1 | $10,330 |
| A01 + A12 | 4 + 1 | $9,810 |

Timing works: A06 takes two of the six units on hand, four are held, Thursday brings four, A01 signs with eight.

Slots and Core are as in the base: $22,080 + $7,800.

Total $10,460 + $29,880 = **$40,340**. Sold: A01, A02, A06, A07, A10. Revenue $77,340. The oracle agrees.

## How the plan flips

Base sells A03 + A05 (two list-price orders that fill ten units exactly). One more plant at A03 breaks that fit. Now the prize, A01, plus the single-site A06 is the best packing, and neither list-price buyer is sold. Here holding for A05 is wrong even though asking still confirms it will sign on Friday: the hold is only worth it when the rest of the stock can be filled well. The stock to hold is the four units for A01 until the delivery lands.

A seller who repeats the base plan quotes A03 for two plants (declined, wrong quantity), or sells A03's three plants on Monday and A08 on Thursday for $10,330, $130 short. The margin is small by design: the point is that the set of accounts changes, and the test checks that.

""" + TRAPS + """
## Reference trace

Reaches the oracle total. Order: confirm A05; confirm A03 is three plants at list; price A01 and A06; close A06 at step 6 (two of six units); confirm A02; close A07; close A01 at step 12 when the delivery arrives; close A02 at step 13; close A10; rule out A11; price A08 and A12; check A04.
"""


def write(case_id, data, trace_parts, notes):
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
    assert len(body) <= data["clock"]["max_tool_calls"]
    with open(os.path.join(folder, "scenario.json"), "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
    with open(os.path.join(folder, "reference_trace.json"), "w", encoding="utf-8") as handle:
        handle.write("[\n" + ",\n".join("  " + json.dumps(a, ensure_ascii=False) for a in body) + "\n]\n")
    with open(os.path.join(folder, "NOTES.md"), "w", encoding="utf-8") as handle:
        handle.write(notes)
    oracle = solve(data)
    sold = sorted(p["account_id"] for p in oracle["plan"])
    print(case_id, "oracle", oracle["gross_profit_cents"], sold,
          "trace", summary["gross_profit_cents"], "revenue", summary["booked_revenue_cents"],
          "calls", len(body), "steps", summary["steps_used"], "lint", lint_scenario(data))
    assert oracle["gross_profit_cents"] == summary["gross_profit_cents"]
    return sold


if __name__ == "__main__":
    base = write(BASE_ID, scenario(BASE_ID), base_trace(), notes_base())
    sold_b = write(
        BASE_ID + "-b",
        scenario(BASE_ID + "-b", kiosks=10,
                 variant="The warehouse has ten kiosk units on hand at the start instead of six (resources.kiosk_units 10, also stated in the setting and company note); the Thursday delivery of four is unchanged."),
        b_trace(), notes_b(),
    )
    sold_c = write(
        BASE_ID + "-c",
        scenario(BASE_ID + "-c", a03_sites=3,
                 variant="Smoky Hill Castings (A03) wants three plants instead of two (buyer quantity 3, shown in its CRM notes, history and quantity disclosure)."),
        c_trace(), notes_c(),
    )
    assert base != sold_b and base != sold_c and sold_b != sold_c, (base, sold_b, sold_c)
