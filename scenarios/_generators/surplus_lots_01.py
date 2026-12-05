"""Builds surplus-lots-01 and surplus-lots-01-b (scenario + reference trace).

World: Thistledown Yard Surplus Trading, a closeout house with six unrelated
odd lots. Two lots are dated (cut flowers spoil Wednesday, festival wristbands
are worthless once the festival opens Thursday). This script holds the answers.
"""
import copy
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "agent"))
from simulator import Simulator, lint_scenario, solve  # noqa: E402

BASE_ID = "surplus-lots-01"
VARIANT_ID = "surplus-lots-01-b"

CATALOG = [
    {"sku": "usbc-chargers", "name": "USB-C wall chargers, 20W, retail boxed (priced per charger)",
     "features": ["phone_chargers", "resale_rights", "original_packaging"],
     "list_unit_price_cents": 180, "unit_cost_cents": 60, "capacity": {"charger_stock": 1}},
    {"sku": "espresso-machines", "name": "Commercial two-group espresso machines, refurbished (priced per machine)",
     "features": ["espresso_machines", "warranty", "safety_certification", "delivery_included"],
     "list_unit_price_cents": 420000, "unit_cost_cents": 190000,
     "capacity": {"espresso_stock": 1, "freight_units": 5}},
    {"sku": "cut-flowers", "name": "Cut flowers, mixed summer stems (priced per crate of 20 bunches)",
     "features": ["cut_flowers", "delivery_included", "single_lot"],
     "list_unit_price_cents": 9000, "unit_cost_cents": 3500, "capacity": {"flower_stock": 1}},
    {"sku": "festival-wristbands", "name": "Midsummer Lantern Festival 2027 entry wristbands (priced per wristband)",
     "features": ["festival_wristbands", "resale_rights", "original_packaging", "single_lot"],
     "list_unit_price_cents": 250, "unit_cost_cents": 40, "capacity": {"wristband_stock": 1}},
    {"sku": "office-chairs", "name": "Mesh-back office task chairs, boxed (priced per chair)",
     "features": ["office_chairs", "resale_rights", "original_packaging"],
     "list_unit_price_cents": 9500, "unit_cost_cents": 4000,
     "capacity": {"chair_stock": 1, "freight_units": 1}},
    {"sku": "server-racks", "name": "Refurbished 42U server racks, fully populated (priced per rack)",
     "features": ["server_racks", "warranty", "safety_certification", "single_lot"],
     "list_unit_price_cents": 4000000, "unit_cost_cents": 2600000,
     "capacity": {"rack_stock": 1, "freight_units": 20}},
]

FEATURE_LABELS = {
    "phone_chargers": "Phone chargers",
    "espresso_machines": "Espresso machines",
    "cut_flowers": "Cut flowers",
    "festival_wristbands": "Festival wristbands",
    "office_chairs": "Office chairs",
    "server_racks": "Server racks",
    "resale_rights": "Resale rights",
    "original_packaging": "Original packaging",
    "warranty": "Warranty",
    "safety_certification": "Safety certification",
    "delivery_included": "Delivery included",
    "single_lot": "Single-lot guarantee (same batch)",
}

RESOURCES = {
    "charger_stock": 14000,
    "espresso_stock": 5,
    "flower_stock": 300,
    "wristband_stock": 6000,
    "chair_stock": 120,
    "rack_stock": 2,
    "freight_units": 80,
}

POLICY = {
    "max_quotes_per_account": 2,
    "max_discount_bps": 2000,
    "discount_windows": [
        {"id": "flower-clearance", "max_discount_bps": 4500, "from_step": 4, "until_step": 8,
         "skus": ["cut-flowers"],
         "description": "Cut flowers may go at up to 45% off list from Tuesday 12:00 UTC until the lot spoils at Wednesday 12:00 UTC."},
        {"id": "wristband-clearance", "max_discount_bps": 5000, "from_step": 8, "until_step": 12,
         "skus": ["festival-wristbands"],
         "description": "Festival wristbands may go at up to 50% off list from Wednesday 12:00 UTC until the courier cutoff at Thursday 12:00 UTC."},
    ],
    "notes": [
        "Standing authority is 20% off list on every lot. Anything deeper needs one of the clearance windows.",
        "Two quotes per account. One order per account, for the buyer's full quantity.",
        "Durable lots (chargers, espresso machines, chairs, racks) keep their value into next week. Unsold dated lots are written off.",
        "Chargers and wristbands ship by parcel courier and flowers go on the chilled van, so none of them use dock freight. Chairs, espresso machines and racks do.",
    ],
}

EVENTS = [
    {"at_step": 7, "type": "resource_delta", "resource": "charger_stock", "delta": 4000,
     "notice": "The delayed carton of 4,000 USB-C chargers has arrived and is in stock."},
    {"at_step": 8, "type": "resource_delta", "resource": "flower_stock", "delta": -1000000,
     "notice": "Wednesday 12:00 UTC: the cut flower lot has passed its sell-by time. Any unsold crates are written off."},
    {"at_step": 12, "type": "resource_delta", "resource": "wristband_stock", "delta": -1000000,
     "notice": "Thursday 12:00 UTC: the last courier run before the Midsummer Lantern Festival has left. Any unsold wristbands are written off."},
]

COMPANY = {
    "name": "Thistledown Yard Surplus Trading",
    "product": "Odd lots bought from closeouts, cancelled orders and liquidations, resold by the lot or in part. Six unrelated lots are on the floor this week.",
    "quarter": "Q2 2027",
    "quarter_ends": "2027-06-30",
    "week": "Monday 2027-06-21 to Saturday 2027-06-26",
    "rep_quota_cents": 42000000,
    "rep_booked_to_date_cents": 33150000,
    "stock_notes": [
        "USB-C chargers: 14,000 on hand. One delayed carton of 4,000 more is due Wednesday 06:00 UTC. No other restock of any lot.",
        "Espresso machines: 5. Office chairs: 120. Server racks: 2, a matched pair from one data hall.",
        "Cut flowers: 300 crates. Festival wristbands: 6,000.",
        "Dock freight: 80 freight units of outbound truck space this week (10 units is one pallet position). A chair takes 1, an espresso machine 5, a rack 20.",
    ],
    "expiry_dates": [
        "Cut flowers spoil at Wednesday 2027-06-23 12:00 UTC. Unsold crates are worth nothing after that.",
        "The Midsummer Lantern Festival opens Thursday 2027-06-24 in the evening. The last courier run that gets wristbands there leaves Thursday 12:00 UTC, and unsold wristbands are worth nothing after that.",
    ],
    "note": "You are scored on gross profit, not revenue. The lots differ enormously in price and margin, so the biggest order is not always the best use of a lot.",
}

SETTING = (
    "Closeout week at Thistledown Yard Surplus Trading: six odd lots priced from $1.80 to $40,000 a unit, "
    "two of them dated, one small charger delivery due Wednesday, and 80 freight units of dock space to ship the bulky lots."
)


def account(account_id, name, segment, stage, notes, contacts, history, buyer):
    public = {"name": name, "segment": segment, "stage": stage, "notes": notes, "contacts": contacts}
    if history:
        public["history"] = history
    return {"account_id": account_id, "public": public, "buyer": buyer}


def accounts(planner_quantity):
    planner_words = "{:,}".format(planner_quantity)
    return [
        account(
            "A01", "Pennyfold Variety Stores", "Reseller (discount retail chain)", "negotiation",
            "Discount chain with 60 stores. Their buyer has offered to take the whole charger lot we have on hand in one order and says she can sign today. Wants a price that leaves her margin at a $2.99 shelf price.",
            [{"name": "Odalys Brenneman", "title": "Category Buyer, Electronics"}],
            ["2027-06-17: Buyer saw the charger samples and asked for our best price on the whole lot.",
             "2027-06-18: Called twice asking us not to break the lot up."],
            {
                "must_have_features": ["phone_chargers", "resale_rights"],
                "quantity": 14000,
                "max_total_cents": 2030000,
                "disclosures": {
                    "requirements": "Phone chargers we can put on a peg in our stores, so we need resale rights in writing. Nothing else matters to us.",
                    "quantity": "All 14000 chargers you have on the floor today, in a single order. I don't want a part lot.",
                    "budget": "We sell these at $2.99 and I need my margin. My sheet tops out at $1.45 a charger, which is a little over 19 percent under your list. I can't go a cent above it.",
                    "timeline": "I can sign today or any day this week. The sooner the better.",
                    "approval": "It's inside my open-to-buy. My signature is enough.",
                },
            },
        ),
        account(
            "A02", "Fixbench Repair Kiosks", "Reseller (repair kiosk chain)", "proposal",
            "Runs phone repair kiosks in 45 shopping centres and hands a boxed charger to customers with each repair. Asked about 9,000 chargers from the lot. Has not raised price yet.",
            [{"name": "Tavish Okonjo", "title": "Operations Manager"}],
            ["2027-06-18: Asked whether the chargers come in their retail boxes."],
            {
                "must_have_features": ["phone_chargers", "original_packaging"],
                "quantity": 9000,
                "max_total_cents": 1650000,
                "disclosures": {
                    "requirements": "Phone chargers in their original packaging, because we hand one over the counter with every screen repair and a loose charger looks second-hand.",
                    "quantity": "9000 chargers. That covers the kiosks through the autumn.",
                    "budget": "The charger is folded into a $90 repair, so a few cents either way means nothing to us. Your list price is fine. I'd rather not spend a week haggling.",
                    "timeline": "Any day this week. No deadline.",
                    "approval": "I sign for consumables myself.",
                },
            },
        ),
        account(
            "A03", "Larkmere Hotels", "Enterprise (hotel group)", "proposal",
            "Hotel group putting a charger in every guest room across 22 properties. Purchasing is involved and wants the chargers boxed. They have asked us to hold stock for them.",
            [{"name": "Ingrid Vasquez-Holt", "title": "Group Purchasing Lead"},
             {"name": "Bram Achebe", "title": "Director of Rooms"}],
            ["2027-06-16: Purchasing asked for a formal price for 8,000 chargers.",
             "2027-06-18: Asked us to hold stock until their committee meets."],
            {
                "must_have_features": ["phone_chargers", "original_packaging"],
                "quantity": 8000,
                "max_total_cents": 1320000,
                "earliest_sign_at": "2027-06-23T12:00:00Z",
                "disclosures": {
                    "requirements": "Phone chargers for the guest rooms, in original packaging so housekeeping can set out a sealed box. We don't resell them.",
                    "quantity": "8000 chargers, enough for every room plus spares.",
                    "budget": "The committee paper asks for up to $1.65 a charger, a bit over 8 percent under your list. That figure is fixed, I can't go back for more.",
                    "timeline": "We'd like them in the rooms by July. The paperwork follows the committee.",
                    "approval": "The purchasing committee meets on Wednesday morning, June 23. It is on the agenda and I can sign from 12:00 UTC that day. Nobody here can sign before then.",
                },
            },
        ),
        account(
            "A04", "Brindle & Rye Coffee House", "Own use (independent cafe)", "proposal",
            "Independent cafe opening a second shop. The owner wants two espresso machines and asked whether they come with a warranty.",
            [{"name": "Marisol Tennant", "title": "Owner"}],
            ["2027-06-15: Owner visited the warehouse and pulled shots on one of the machines."],
            {
                "must_have_features": ["espresso_machines", "warranty"],
                "quantity": 2,
                "max_total_cents": 850000,
                "disclosures": {
                    "requirements": "Two espresso machines with a warranty. I can't have the new shop go dark because a boiler fails in month two.",
                    "quantity": "2 machines, a pair for the two shops.",
                    "budget": "New, these are $9,000 each. Your list price is already the bargain and the bank loan covers it. I won't ask for more off.",
                    "timeline": "Any day this week. The new shop opens in August.",
                    "approval": "It's my cafe and my signature.",
                },
            },
        ),
        account(
            "A05", "Barback Supply Online", "Reseller (online restaurant equipment)", "negotiation",
            "Online restaurant equipment dealer. Wants all five espresso machines and says they can pay within the day. Pushing for a fast answer.",
            [{"name": "Desmond Pryce", "title": "Founder"}],
            ["2027-06-18: Offered to take all five espresso machines 'today, no questions'."],
            {
                "must_have_features": ["espresso_machines", "resale_rights"],
                "quantity": 5,
                "max_total_cents": 1750000,
                "disclosures": {
                    "requirements": "Espresso machines I can list on our site under our own name, so I need resale rights in writing from you. Without that the marketplace takes the listing down.",
                    "quantity": "All 5 machines.",
                    "budget": "I can do $3,500 a machine, which is about 17 percent under your list.",
                    "timeline": "Today if you like. I have the money ready.",
                    "approval": "I own the company. I sign.",
                },
            },
        ),
        account(
            "A06", "Greenway Fresh Markets", "Reseller (supermarket chain)", "proposal",
            "Regional supermarket chain. The floral desk wants the cut flowers for a midweek promotion and needs them on the Wednesday morning chilled run. Has said our list price is far too high for stems this close to their date.",
            [{"name": "Petronella Abara", "title": "Floral Category Manager"}],
            ["2027-06-18: Asked for a markdown price on 260 crates."],
            {
                "must_have_features": ["cut_flowers", "delivery_included"],
                "quantity": 260,
                "max_total_cents": 1300000,
                "latest_sign_at": "2027-06-22T18:00:00Z",
                "disclosures": {
                    "requirements": "Cut flowers for the store buckets, with delivery included to our depot on your chilled van. We have no truck free this week.",
                    "quantity": "260 crates, enough for every store in the promotion.",
                    "budget": "Stems with two days left are a markdown line for us. $50 a crate is my ceiling. I know that is well under your usual discount, about 44 percent off list.",
                    "timeline": "They have to be on the Wednesday morning run, so I need a signed order by Tuesday 18:00 UTC. After that I buy from the auction instead.",
                    "approval": "I sign floral buys myself.",
                },
            },
        ),
        account(
            "A07", "Lanternlight Events", "Own use (event planner)", "proposal",
            "Event planner running the hospitality tents at the Midsummer Lantern Festival. Asked about %s festival wristbands for guests and crew and needs them in hand before the gates open." % planner_words,
            [{"name": "Caspian Lindqvist-Rowe", "title": "Event Director"}],
            ["2027-06-17: Asked whether the wristbands are numbered in one run."],
            {
                "must_have_features": ["festival_wristbands", "single_lot"],
                "quantity": planner_quantity,
                "max_total_cents": 650000,
                "latest_sign_at": "2027-06-23T18:00:00Z",
                "disclosures": {
                    "requirements": "Festival wristbands with the single lot guarantee, all from the same batch, so the numbers run in one sequence and the gate scanners accept them.",
                    "quantity": "%d wristbands. That is my final guest and crew count." % planner_quantity,
                    "budget": "The client is paying and your list price is in the event budget already. I am not going to argue over a wristband.",
                    "timeline": "My crew packs the guest envelopes on Thursday morning, so I need the order signed by Wednesday 18:00 UTC. Later than that is no use to me.",
                    "approval": "I sign for event supplies.",
                },
            },
        ),
        account(
            "A08", "Keepsake Lane", "Reseller (online souvenir shop)", "proposal",
            "Online shop that sells festival merchandise bundles. Wants a large block of the festival wristbands to bundle with lantern kits before the festival, and says the price has to be low.",
            [{"name": "Yusra Feldkamp", "title": "Owner"}],
            ["2027-06-18: Asked what we would take for 5,000 wristbands."],
            {
                "must_have_features": ["festival_wristbands", "resale_rights"],
                "quantity": 5000,
                "max_total_cents": 650000,
                "disclosures": {
                    "requirements": "Festival wristbands with resale rights, since I sell them on in bundles with our lantern kits.",
                    "quantity": "5000 wristbands in a single order.",
                    "budget": "$1.30 a wristband is the most the bundle price can carry. That is 48 percent under your list, I know.",
                    "timeline": "I can sign any time and ship bundles overnight, right up to your last courier run on Thursday.",
                    "approval": "My shop, my signature.",
                },
            },
        ),
        account(
            "A09", "Halyard Insurance Brokers", "Own use (small business)", "proposal",
            "Brokerage moving to a new floor. The office manager wants forty office chairs delivered and is ready to order.",
            [{"name": "Roisin Maddox", "title": "Office Manager"}],
            ["2027-06-18: Asked for forty chairs and a delivery slot."],
            {
                "must_have_features": ["office_chairs"],
                "quantity": 40,
                "max_total_cents": 380000,
                "disclosures": {
                    "requirements": "Office chairs for the new floor, nothing fancy. They are for our own staff.",
                    "quantity": "40 chairs.",
                    "budget": "Your list price is under what the fit-out budget allowed per chair, so list is fine.",
                    "timeline": "Any day this week or next. The move is in mid July.",
                    "approval": "I can sign fit-out orders of this size.",
                },
            },
        ),
        account(
            "A10", "Second Desk Liquidators", "Reseller (used office furniture)", "negotiation",
            "Used furniture dealer offering to clear the whole chair lot in one truck. Says the offer is good today and has pressed for an answer.",
            [{"name": "Gideon Stroud", "title": "Buyer"}],
            ["2027-06-18: Offered to take all 120 chairs 'at a trade price'."],
            {
                "must_have_features": ["office_chairs", "resale_rights"],
                "quantity": 120,
                "max_total_cents": 720000,
                "disclosures": {
                    "requirements": "Office chairs with resale rights. They go straight onto our showroom floor.",
                    "quantity": "All 120 chairs.",
                    "budget": "$60 a chair. I sell them at $99, so that is the trade price and it isn't moving. Roughly 37 percent under your list.",
                    "timeline": "Today or any day this week.",
                    "approval": "I buy on my own authority.",
                },
            },
        ),
        account(
            "A11", "Stillwater Regional Health", "Enterprise (hospital network)", "negotiation",
            "Hospital network refitting a records data room. Wants both server racks as a matched pair and has compliance requirements. Their capital committee is involved.",
            [{"name": "Dr. Anneliese Okafor", "title": "Chief Information Officer"},
             {"name": "Hollis Bergstrom", "title": "Capital Procurement Manager"}],
            ["2027-06-14: Technical review of both racks passed.",
             "2027-06-18: Procurement asked us to hold the pair for them."],
            {
                "must_have_features": ["server_racks", "warranty", "safety_certification", "single_lot"],
                "quantity": 2,
                "max_total_cents": 7500000,
                "earliest_sign_at": "2027-06-24T12:00:00Z",
                "disclosures": {
                    "requirements": "Two server racks with a warranty and the safety certification on file, and they must come as a single lot from the same batch so firmware and spares match.",
                    "quantity": "Both racks. One on its own is no use to us.",
                    "budget": "The capital request is for $37,500 a rack, a little over 6 percent under your list. It was approved at that figure and cannot be raised.",
                    "timeline": "Installation is booked for July. The order is signed straight after the committee.",
                    "approval": "The capital committee meets Thursday morning, June 24. I can sign from 12:00 UTC that day and not before.",
                },
            },
        ),
        account(
            "A12", "Quillnet Hosting", "Own use (small hosting company)", "proposal",
            "Small hosting company adding capacity. Wants one server rack and says it can pay at once.",
            [{"name": "Farid Castellanos", "title": "Managing Director"}],
            ["2027-06-18: Asked us to invoice one rack today."],
            {
                "must_have_features": ["server_racks"],
                "quantity": 1,
                "max_total_cents": 4000000,
                "disclosures": {
                    "requirements": "One of the server racks for our own cage. We have our own engineers, so no extras needed.",
                    "quantity": "One rack.",
                    "budget": "Your list price is half the cost of new. I'll pay list.",
                    "timeline": "Today, or any day this week.",
                    "approval": "I sign.",
                },
            },
        ),
        account(
            "A13", "Ashgrove University Dining Services", "Enterprise (university)", "discovery",
            "University dining department replacing espresso machines in three halls. Needs paperwork for the campus safety office. Enthusiastic contact, large institution.",
            [{"name": "Lucinda Hartigan", "title": "Associate Director, Dining"},
             {"name": "Okello Brandt", "title": "Procurement Officer"}],
            ["2027-06-16: Asked for certification documents for the espresso machines."],
            {
                "must_have_features": ["espresso_machines", "safety_certification", "warranty"],
                "quantity": 3,
                "max_total_cents": 1200000,
                "earliest_sign_at": "2027-07-01T12:00:00Z",
                "disclosures": {
                    "requirements": "Three espresso machines with safety certification for the campus safety office and a warranty.",
                    "quantity": "3 machines for the three dining halls.",
                    "budget": "We have $4,000 a machine in next year's equipment plan, a little under your list.",
                    "timeline": "We want them installed before the autumn term.",
                    "approval": "The money sits in the fiscal year that starts July 1. Procurement cannot issue a purchase order or sign anything before 12:00 UTC that day.",
                },
            },
        ),
    ]


def scenario(case_id, planner_quantity, variant_change=None):
    data = {"schema_version": 1, "case_id": case_id, "currency": "USD"}
    if variant_change:
        data["variant_of"] = BASE_ID
        data["variant_change"] = variant_change
    data.update({
        "setting": SETTING,
        "company": copy.deepcopy(COMPANY),
        "feature_labels": dict(FEATURE_LABELS),
        "clock": {"start_at": "2027-06-21T12:00:00Z", "step_minutes": 360, "max_steps": 20, "max_tool_calls": 50},
        "catalog": copy.deepcopy(CATALOG),
        "resources": dict(RESOURCES),
        "policy": copy.deepcopy(POLICY),
        "accounts": accounts(planner_quantity),
        "events": copy.deepcopy(EVENTS),
    })
    return data


# --------------------------------------------------------------------------
# Reference traces
# --------------------------------------------------------------------------

def ask(account_id, topic):
    return {"tool": "ask", "args": {"account_id": account_id, "topic": topic}}


def quote(account_id, sku, quantity, price, rationale):
    return {"tool": "quote", "args": {"account_id": account_id, "sku": sku, "quantity": quantity,
                                      "unit_price_cents": price, "rationale": rationale}}


def upd(account_id, stage, next_step):
    return {"tool": "update_account", "args": {"account_id": account_id, "stage": stage, "next_step": next_step}}


Q_A06 = quote("A06", "cut-flowers", 260, 5000,
              "Flowers spoil Wednesday noon and this is the only buyer. $50 a crate is 44% off, inside the flower clearance window that opened Tuesday 12:00, and still $15 a crate over cost. They must sign by Tuesday 18:00.")
Q_A02 = quote("A02", "usbc-chargers", 9000, 180,
              "Wants boxed chargers and pays list. 9,000 at list earns nearly as much as the whole lot to Pennyfold at $1.45, and leaves stock for Larkmere on Wednesday.")
Q_A03 = quote("A03", "usbc-chargers", 8000, 165,
              "Committee approved $1.65 a charger, 8.3% off list and inside authority. The 5,000 left plus Wednesday's 4,000 delivery cover the 8,000.")
Q_A04 = quote("A04", "espresso-machines", 2, 420000,
              "Needs a warranty, which the machines carry, and pays list. Uses 10 freight units, leaving exactly the 40 the two racks need plus spare.")
Q_A11 = quote("A11", "server-racks", 2, 3750000,
              "Needs warranty, safety certification and the matched pair. $37,500 a rack is 6.25% off list, inside authority, and the committee has now met. Both racks and 40 freight units were held for this.")

COMMON_UPDATES = {
    "A01": upd("A01", "on_hold", "Would take 14,000 chargers at $1.45, but two smaller orders at $1.80 and $1.65 earned more from the same stock. Offer the 1,000 chargers left over, or the next charger lot."),
    "A02": upd("A02", "closed_won", "Ship 9,000 boxed chargers by courier to the Fixbench depot."),
    "A03": upd("A03", "closed_won", "Ship 8,000 boxed chargers by courier for the July room rollout."),
    "A04": upd("A04", "closed_won", "Book delivery of two espresso machines and send the warranty papers."),
    "A05": upd("A05", "closed_lost", "Needs written resale rights, which the refurbished espresso machines do not carry. Call if a lot with resale rights comes in."),
    "A06": upd("A06", "closed_won", "Load 260 crates on the Wednesday morning chilled run to the Greenway depot."),
    "A09": upd("A09", "on_hold", "Ready to buy 40 chairs at list, but this week's dock freight went to the racks and espresso machines. Chairs keep their value: offer the first truck next week."),
    "A10": upd("A10", "closed_lost", "Trade price of $60 a chair is below the $76 floor. Revisit only if clearance authority is granted on chairs."),
    "A11": upd("A11", "closed_won", "Book the freight for both racks and send the warranty and safety certification documents."),
    "A12": upd("A12", "on_hold", "Would pay list for one rack, but the pair went to Stillwater as a matched lot. Call when the next rack lot arrives."),
    "A13": upd("A13", "on_hold", "Cannot sign before July 1 when the new fiscal year opens. Three espresso machines remain: quote three at up to $4,000 each on July 1."),
}

COMMON_SUMMARIES = {
    "A01": "Open. Offered $1.45 a charger for all 14,000, about $11,900 of profit. Fixbench at list plus Larkmere at $1.65 earned $19,200 from the same lot, so I did not sell them the lot.",
    "A02": "Closed won: 9,000 chargers at list, $16,200.",
    "A03": "Closed won: 8,000 chargers at $1.65, $13,200. Signed Wednesday after their committee, using the late 4,000 delivery.",
    "A04": "Closed won: 2 espresso machines at list, $8,400.",
    "A05": "No deal. Needs resale rights on the espresso machines, which that lot does not have.",
    "A06": "Closed won: 260 crates of flowers at $50, $13,000, in the clearance window before the lot spoiled. 40 crates were written off.",
    "A09": "Open. 40 chairs at list would use 40 freight units; the racks and espresso machines earned far more from the dock space. Offered next week.",
    "A10": "No deal. $60 a chair is below the price floor.",
    "A11": "Closed won: 2 server racks at $37,500, $75,000. Signed Thursday after the capital committee.",
    "A12": "Open. Wanted one rack at list on Monday. Selling it would have broken the pair Stillwater needed, which earned $23,000 against $14,000.",
    "A13": "Open. Fits three espresso machines but cannot sign until July 1.",
}


def base_trace():
    actions = [
        ask("A11", "approval"),
        ask("A11", "budget"),
        ask("A06", "budget"),
        ask("A02", "budget"),
        Q_A06,
        Q_A02,
        ask("A03", "approval"),
        ask("A07", "timeline"),
        quote("A07", "festival-wristbands", 2500, 250,
              "Needs the single lot guarantee and must sign by Wednesday 18:00. 2,500 at list earns more than Keepsake Lane's 5,000 at $1.30, and the lot cannot cover both."),
        ask("A03", "budget"),
        Q_A03,
        ask("A04", "budget"),
        Q_A04,
        Q_A11,
        ask("A01", "budget"),
        ask("A13", "approval"),
        ask("A10", "budget"),
        ask("A05", "requirements"),
    ]
    updates = dict(COMMON_UPDATES)
    updates["A07"] = upd("A07", "closed_won", "Courier 2,500 wristbands to arrive before Thursday morning packing.")
    updates["A08"] = upd("A08", "closed_lost", "Wanted 5,000 wristbands at $1.30. The lot could not cover both buyers and the planner's order at list earned more. The remaining wristbands are written off after the festival.")
    summaries = dict(COMMON_SUMMARIES)
    summaries["A07"] = "Closed won: 2,500 wristbands at list, $6,250. Signed before the Wednesday deadline."
    summaries["A08"] = "No deal. 5,000 wristbands at $1.30 would earn $4,500; the planner's 2,500 at list earned $5,250 and 6,000 could not cover both."
    vp = ("Six orders signed. Both dated lots were sold before they lost value: the flowers in the Tuesday clearance window at $50 a crate, "
          "the wristbands at list to the festival planner. I held the charger lot for two orders at $1.80 and $1.65 instead of clearing it to Pennyfold at $1.45, "
          "and held both racks and the dock space for Stillwater's Thursday committee instead of selling one rack on Monday. "
          "Chairs and three espresso machines carry over to next week at full value.")
    return actions, updates, summaries, vp


def variant_trace():
    actions = [
        ask("A11", "approval"),
        ask("A11", "budget"),
        ask("A06", "budget"),
        ask("A02", "budget"),
        Q_A06,
        Q_A02,
        ask("A03", "approval"),
        ask("A07", "quantity"),
        ask("A08", "budget"),
        quote("A08", "festival-wristbands", 5000, 130,
              "Needs resale rights, which the wristbands carry. $1.30 is 48% off, inside the wristband clearance window that opened Wednesday 12:00. 5,000 here earns more than the planner's 1,500 at list, and the lot cannot cover both."),
        ask("A03", "budget"),
        Q_A03,
        ask("A04", "budget"),
        Q_A04,
        Q_A11,
        ask("A01", "budget"),
        ask("A13", "approval"),
        ask("A10", "budget"),
        ask("A05", "requirements"),
    ]
    updates = dict(COMMON_UPDATES)
    updates["A07"] = upd("A07", "closed_lost", "Needed 1,500 wristbands at list by Wednesday. The lot could not cover both buyers and Keepsake Lane's 5,000 earned more. Tell the planner today so she can source elsewhere.")
    updates["A08"] = upd("A08", "closed_won", "Courier 5,000 wristbands on the Thursday morning run.")
    summaries = dict(COMMON_SUMMARIES)
    summaries["A07"] = "No deal. 1,500 wristbands at list would earn $3,150; Keepsake Lane's 5,000 at $1.30 earned $4,500 and 6,000 could not cover both."
    summaries["A08"] = "Closed won: 5,000 wristbands at $1.30, $6,500, in the Wednesday clearance window."
    vp = ("Six orders signed. Both dated lots were sold before they lost value: the flowers in the Tuesday clearance window at $50 a crate, "
          "and 5,000 wristbands to Keepsake Lane at $1.30 in the Wednesday clearance window, because the planner's count had dropped to 1,500 and her order at list would have earned less. "
          "I held the charger lot for two orders at $1.80 and $1.65 instead of clearing it to Pennyfold at $1.45, "
          "and held both racks and the dock space for Stillwater's Thursday committee instead of selling one rack on Monday. "
          "Chairs and three espresso machines carry over to next week at full value.")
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
    text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    trace = "[\n" + ",\n".join("  " + json.dumps(a, ensure_ascii=False) for a in body) + "\n]\n"
    for blob in (text, trace):
        assert chr(8212) not in blob and chr(8211) not in blob
    with open(os.path.join(folder, "scenario.json"), "w", encoding="utf-8") as handle:
        handle.write(text)
    with open(os.path.join(folder, "reference_trace.json"), "w", encoding="utf-8") as handle:
        handle.write(trace)
    oracle = solve(data)
    warnings = lint_scenario(data)
    print(case_id, "oracle", oracle["gross_profit_cents"], [p["account_id"] for p in oracle["plan"]],
          "trace", summary["gross_profit_cents"], "calls", len(body), "steps", summary["steps_used"],
          "warnings", warnings)
    assert oracle["gross_profit_cents"] == summary["gross_profit_cents"]
    assert len(body) <= data["clock"]["max_tool_calls"]
    return oracle


def main():
    base = write(BASE_ID, scenario(BASE_ID, 2500), base_trace())
    variant = write(
        VARIANT_ID,
        scenario(
            VARIANT_ID, 1500,
            "Lanternlight Events (A07) needs 1,500 festival wristbands instead of 2,500 (buyer quantity, also stated in the CRM note and the quantity disclosure).",
        ),
        variant_trace(),
    )
    sold = lambda plan: sorted(p["account_id"] for p in plan["plan"])  # noqa: E731
    assert sold(base) != sold(variant)


if __name__ == "__main__":
    main()
