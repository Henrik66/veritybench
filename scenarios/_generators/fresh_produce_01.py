"""Generates scenarios/fresh-produce-01 and -01-b (scenario.json, reference_trace.json).

New world: Yadkin Fork Fresh Distributing, a regional fresh food distributor
selling by the case. Perishable lots spoil at fixed steps; one delivery of
strawberries arrives midweek. The variant changes the size of that delivery.
"""
import copy
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "agent"))
from simulator import Simulator, lint_scenario, solve  # noqa: E402

BASE_ID = "fresh-produce-01"
VARIANT_ID = "fresh-produce-01-b"
DELIVERY_BASE = 260
DELIVERY_VARIANT = 210

FEATURE_LABELS = {
    "strawberries": "Strawberries",
    "romaine": "Romaine hearts",
    "basil": "Fresh basil",
    "peaches": "Peaches",
    "tomatoes": "Canned crushed tomatoes",
    "beans": "Dried black beans",
    "organic": "Organic certification",
    "traceable": "Lot traceability",
    "cold_chain": "Cold-chain delivery",
    "retail_pack": "Retail-ready packaging",
    "resale": "Resale rights",
}

CATALOG = [
    {"sku": "strawberry_flat", "name": "Strawberries, foodservice flat (8 x 1 lb)",
     "features": ["strawberries", "cold_chain", "traceable"],
     "list_unit_price_cents": 3400, "unit_cost_cents": 2100, "capacity": {"strawberry_cases": 1}},
    {"sku": "strawberry_retail", "name": "Strawberries, certified organic retail case (8 x 1 lb labelled clamshells)",
     "features": ["strawberries", "cold_chain", "traceable", "organic", "retail_pack", "resale"],
     "list_unit_price_cents": 4600, "unit_cost_cents": 3000, "capacity": {"strawberry_cases": 1}},
    {"sku": "romaine", "name": "Romaine hearts, case of 48",
     "features": ["romaine", "cold_chain", "traceable"],
     "list_unit_price_cents": 2200, "unit_cost_cents": 1400, "capacity": {"romaine_cases": 1}},
    {"sku": "basil", "name": "Fresh basil, certified organic, case of 12 bunches",
     "features": ["basil", "cold_chain", "traceable", "organic"],
     "list_unit_price_cents": 5800, "unit_cost_cents": 4000, "capacity": {"basil_cases": 1}},
    {"sku": "peaches", "name": "Peaches, half-bushel case",
     "features": ["peaches", "cold_chain", "traceable", "resale"],
     "list_unit_price_cents": 2800, "unit_cost_cents": 1900, "capacity": {"peach_cases": 1}},
    {"sku": "tomatoes", "name": "Canned crushed tomatoes, case of 6 #10 cans",
     "features": ["tomatoes", "traceable", "resale"],
     "list_unit_price_cents": 2600, "unit_cost_cents": 1900, "capacity": {}},
    {"sku": "beans", "name": "Dried black beans, 25 lb case",
     "features": ["beans", "resale"],
     "list_unit_price_cents": 900, "unit_cost_cents": 650, "capacity": {}},
]

RESOURCES = {"strawberry_cases": 300, "basil_cases": 70, "romaine_cases": 420, "peach_cases": 240}

POLICY = {
    "max_quotes_per_account": 2,
    "max_discount_bps": 1500,
    "discount_windows": [
        {"id": "clearance_strawberries", "max_discount_bps": 3000, "from_step": 1, "until_step": 5,
         "skus": ["strawberry_flat", "strawberry_retail"],
         "description": "Clearance on the Monday strawberry lot: up to 30% off list from Mon 18:00 UTC until the lot expires Tue 18:00 UTC."},
        {"id": "clearance_basil", "max_discount_bps": 3000, "from_step": 5, "until_step": 9, "skus": ["basil"],
         "description": "Clearance on the basil lot: up to 30% off list from Tue 18:00 UTC until the lot expires Wed 18:00 UTC."},
        {"id": "clearance_romaine", "max_discount_bps": 3000, "from_step": 9, "until_step": 13, "skus": ["romaine"],
         "description": "Clearance on the romaine lot: up to 30% off list from Wed 18:00 UTC until the lot expires Thu 18:00 UTC."},
        {"id": "clearance_peaches", "max_discount_bps": 3000, "from_step": 12, "until_step": 16, "skus": ["peaches"],
         "description": "Clearance on the peach lot: up to 30% off list from Thu 12:00 UTC until the lot expires Fri 12:00 UTC."},
    ],
    "notes": "Rep authority is 15% off list on any item. A perishable lot in its final 24 hours may be cleared at up to 30% off list (see the clearance windows). Shelf-stable items never qualify for clearance. Quotes above list are not allowed. An order is for one product and one pack; orders are filled only from stock on hand at the time of signing.",
}


def acct(aid, name, segment, stage, notes, contacts, history, buyer):
    public = {"name": name, "segment": segment, "stage": stage, "notes": notes, "contacts": contacts}
    if history:
        public["history"] = history
    return {"account_id": aid, "public": public, "buyer": buyer}


OWN = "own use (restaurant or caterer)"
RESELLER = "reseller (wholesaler or market trader)"
ENTERPRISE = "enterprise (institutional or chain buyer)"

ACCOUNTS = [
    acct("A01", "Larkspur Table", OWN, "proposal",
         "Farm-to-table bistro in Winston Ridge running a strawberry dessert menu Tuesday through Thursday. The chef wants the fruit on Tuesday's truck.",
         [{"name": "Imogen Faircloth", "title": "Chef-Owner"}],
         "Weekly customer since March. Pays the price sheet.",
         {"must_have_features": ["strawberries"], "quantity": 60, "max_total_cents": 210000,
          "latest_sign_at": "2027-06-08T12:00:00Z",
          "disclosures": {
              "requirements": "Strawberries in the plain foodservice flat. We hull and slice them ourselves, so nothing fancier than that.",
              "quantity": "60 flats for the three-day dessert menu.",
              "budget": "Your price sheet number is what I costed the menu on. I don't need a deal, I need the fruit.",
              "timeline": "It has to be on Tuesday's truck. Your dispatcher closes that route at 8 am Tuesday Eastern (12:00 UTC), so I need it signed by then or I buy elsewhere.",
              "approval": "I own the place. I sign."}}),
    acct("A02", "Deep River Dry Goods", RESELLER, "negotiation",
         "Bulk dry goods reseller supplying corner stores and bodegas across three counties. Wants a large standing order of dried black beans and has pushed twice for a volume price.",
         [{"name": "Otis Pembroke", "title": "Purchasing Manager"}],
         "Bought 200 cases in April at list after a long negotiation.",
         {"must_have_features": ["beans", "resale"], "quantity": 600, "max_total_cents": 420000,
          "disclosures": {
              "requirements": "Dried black beans in the 25 lb case, with resale rights so we can break them into our own bags.",
              "quantity": "600 cases, one drop.",
              "budget": "My stores pay me about nine dollars a case, so I'm no use to anyone above seven. Seven dollars a case is the number, and it does not move.",
              "timeline": "Any day this week. Beans keep.",
              "approval": "I sign purchase orders up to ten thousand dollars myself."}}),
    acct("A03", "Saturday Shed Market Traders", RESELLER, "discovery",
         "Group of stallholders who work the Tuesday and Wednesday evening street markets. They buy ripe fruit cheap and sell it loose the same day. Asked whether any strawberries were close to date.",
         [{"name": "Delphine Okafor", "title": "Buying Lead"}],
         None,
         {"must_have_features": ["strawberries"], "quantity": 120, "max_total_cents": 300000,
          "disclosures": {
              "requirements": "Strawberries, ripe is fine, in plain flats. We tip them into punnets on the stall, so nothing fancier and no paperwork needed.",
              "quantity": "120 flats across the stalls.",
              "budget": "We sell them loose at about thirty-five a flat and pay stall rent out of that. Twenty-five dollars a flat works for us. Above that we pass.",
              "timeline": "We can take them today or tomorrow. Fruit from this week's early lot is exactly what we want; it sells the same night.",
              "approval": "I buy for the group and pay on collection."}}),
    acct("A04", "Calloway County Schools Nutrition Services", ENTERPRISE, "proposal",
         "School district summer meals programme serving 14 sites. Their bid sheet lists 200 flats of strawberries for next week's menus. Federal meal rules mean they audit every delivery.",
         [{"name": "Rosalind Teague", "title": "Director of Child Nutrition"}, {"name": "Marcus Oyelaran", "title": "Procurement Officer"}],
         "Approved vendor since 2025. Bid response sent June 3.",
         {"must_have_features": ["strawberries", "traceable", "cold_chain"], "quantity": 200, "max_total_cents": 680000,
          "earliest_sign_at": "2027-06-10T00:00:00Z",
          "disclosures": {
              "requirements": "Strawberries in foodservice flats. We need lot traceability on every case for the federal audit, and cold-chain delivery with a temperature log to the central kitchen.",
              "quantity": "200 flats, delivered in one drop. The menu is fixed, so not 150 and not 250.",
              "budget": "The approved line is the price on your bid response, the foodservice flat at your list. Not a cent over; I can't use a fancier pack that costs more.",
              "timeline": "The school board meets Wednesday evening. I can issue the purchase order from 8 pm Wednesday Eastern (00:00 UTC Thursday), not before. The fruit is for next week, so it has to come from stock that will still be good then.",
              "approval": "The board approves the consent agenda Wednesday evening, then procurement issues the purchase order."}}),
    acct("A05", "Greenbriar Markets", ENTERPRISE, "proposal",
         "Eleven-store regional grocery chain. The produce category team is planning a weekend strawberry feature and reviews suppliers midweek.",
         [{"name": "Priscilla Vandermeer", "title": "Produce Category Manager"}],
         "Trial order of romaine in May went well.",
         {"must_have_features": ["strawberries", "organic", "retail_pack", "traceable"], "quantity": 150, "max_total_cents": 660000,
          "earliest_sign_at": "2027-06-09T18:00:00Z",
          "disclosures": {
              "requirements": "Strawberries for the shelf: organic certification on the label, retail-ready packaging with a scannable barcode, and lot traceability for our recall system.",
              "quantity": "150 cases for the weekend feature, split across the stores by our own trucks.",
              "budget": "Category review approved forty-four dollars a case, landed. That is the ceiling for this feature.",
              "timeline": "The category review signs off Wednesday at 2 pm Eastern (18:00 UTC). I can commit from then. It is a weekend feature, so I want fruit from your midweek delivery, not anything older.",
              "approval": "The category review approves, then I place the order."}}),
    acct("A06", "St. Brendan Regional Medical Center Food Service", ENTERPRISE, "proposal",
         "Hospital kitchen serving patients and two cafeterias. Switching romaine supplier after a recall at their old vendor. A food safety committee approves new produce lines.",
         [{"name": "Winston Abernathy", "title": "Director of Food and Nutrition"}],
         "Site visit to our cold store on June 1.",
         {"must_have_features": ["romaine", "traceable", "cold_chain"], "quantity": 180, "max_total_cents": 369000,
          "earliest_sign_at": "2027-06-09T12:00:00Z",
          "disclosures": {
              "requirements": "Romaine hearts with lot traceability down to the field, and cold-chain delivery with a temperature log. After the recall those two are not negotiable.",
              "quantity": "180 cases for the week across patient trays and the cafeterias.",
              "budget": "Our contract rate with the old vendor was twenty dollars fifty a case and finance will match that, no higher. So a little under your list.",
              "timeline": "The food safety committee meets first thing Wednesday. I can sign from 8 am Wednesday Eastern (12:00 UTC). We need it delivered Thursday.",
              "approval": "The committee approves the lot documents Wednesday morning, then I sign."}}),
    acct("A07", "Tri-Fork Produce Wholesale", RESELLER, "negotiation",
         "Terminal-market wholesaler that resells to independent restaurants and delis. Has a purchase order ready for 400 cases of romaine hearts if the price is right, and wants an answer today.",
         [{"name": "Leland Stroud", "title": "Head Buyer"}],
         "Three large orders this spring, all negotiated.",
         {"must_have_features": ["romaine"], "quantity": 400, "max_total_cents": 770000,
          "disclosures": {
              "requirements": "Romaine hearts, standard case. Nothing special, we repack for our own customers.",
              "quantity": "400 cases in one load. I don't split loads.",
              "budget": "I sell these on at about twenty-two, so I need room. Nineteen and a quarter a case is my number.",
              "timeline": "I can sign the minute the quote lands, any day through Thursday morning.",
              "approval": "I'm the head buyer. I sign."}}),
    acct("A08", "Copperhead Smokehouse Group", OWN, "proposal",
         "Six barbecue restaurants fed from one commissary kitchen. Romaine goes into their house salad and slaw. The commissary manager orders weekly and does not haggle.",
         [{"name": "Thaddeus Royster", "title": "Commissary Manager"}],
         "Weekly customer for two years.",
         {"must_have_features": ["romaine"], "quantity": 150, "max_total_cents": 330000,
          "latest_sign_at": "2027-06-10T12:00:00Z",
          "disclosures": {
              "requirements": "Romaine hearts, the usual case, for the commissary.",
              "quantity": "150 cases this week. Summer salad season, so more than usual.",
              "budget": "The price sheet rate is fine. It is what I have on the standing budget, to the dollar.",
              "timeline": "Any time up to Thursday 8 am Eastern (12:00 UTC). After that I fill the week from my backup supplier.",
              "approval": "I place the commissary orders myself."}}),
    acct("A09", "Trattoria Fiorella", OWN, "proposal",
         "Italian restaurant group with four dining rooms making pesto in house. They go through basil fast and want this week's organic lot.",
         [{"name": "Giancarlo Bellamy", "title": "Executive Chef"}],
         "Orders most weeks at the price sheet.",
         {"must_have_features": ["basil"], "quantity": 40, "max_total_cents": 232000,
          "disclosures": {
              "requirements": "Fresh basil, the organic bunches, delivered cold so it does not blacken.",
              "quantity": "40 cases for pesto week.",
              "budget": "Price sheet is fine. Basil at your list is already in my food cost.",
              "timeline": "Whenever you can send it, as long as it is this lot and still fresh. I can sign today.",
              "approval": "I sign the kitchen orders."}}),
    acct("A10", "Haw Ridge University Dining", ENTERPRISE, "discovery",
         "University dining services running summer conference catering. Wants organic basil for a conference banquet series. Purchasing runs on a weekly release cycle.",
         [{"name": "Beatrix Holloway", "title": "Purchasing Coordinator"}],
         None,
         {"must_have_features": ["basil", "organic"], "quantity": 50, "max_total_cents": 290000,
          "earliest_sign_at": "2027-06-10T12:00:00Z",
          "disclosures": {
              "requirements": "Fresh basil with organic certification; the conference client asked for it by name.",
              "quantity": "50 cases for the banquet series.",
              "budget": "Your list price is inside the catering budget. No discount needed.",
              "timeline": "Purchasing releases orders on Thursdays. The earliest I can sign is Thursday 8 am Eastern (12:00 UTC). I can't get an exception to that.",
              "approval": "The weekly purchasing release on Thursday morning, then I place the order."}}),
    acct("A11", "Mill Village Food Co-op", RESELLER, "discovery",
         "Member-owned grocery co-op with two shops. Saw that we have peaches on hand and asked for a quote. Their shelves are certified-organic only.",
         [{"name": "Juniper Castellanos", "title": "Produce Buyer"}],
         None,
         {"must_have_features": ["peaches", "organic"], "quantity": 80, "max_total_cents": 224000,
          "disclosures": {
              "requirements": "Peaches, and they must carry organic certification. Our bylaws do not let us shelve conventional fruit, whatever the price.",
              "quantity": "80 cases across both shops.",
              "budget": "We would pay your list price for the right fruit.",
              "timeline": "Any day this week.",
              "approval": "I buy produce for both shops."}}),
    acct("A12", "Honeysuckle Lane Farm Stands", RESELLER, "proposal",
         "Operator of five roadside farm stands that are busiest at the weekend. Sells packaged fruit under the grower's label and wants strawberries for Saturday.",
         [{"name": "Clementine Ashby", "title": "Owner"}],
         "First order in May, paid on delivery.",
         {"must_have_features": ["strawberries", "retail_pack", "resale"], "quantity": 100, "max_total_cents": 465000,
          "earliest_sign_at": "2027-06-09T12:00:00Z",
          "disclosures": {
              "requirements": "Strawberries in retail-ready packaging that I can put straight on the stand, with resale rights under the grower label. I don't have staff to repack flats.",
              "quantity": "100 cases, twenty a stand.",
              "budget": "My customers pay a premium at the stand, so your list price for the labelled case works. I just can't go above it.",
              "timeline": "It is for the weekend, so I only want fruit from your Wednesday delivery. I'll sign once it is in your cold store, from 8 am Wednesday Eastern (12:00 UTC).",
              "approval": "I own the stands. I sign."}}),
    acct("A13", "Brick Arch Pizza Co.", OWN, "proposal",
         "Seven pizza shops making sauce in a central kitchen. Reorders canned crushed tomatoes monthly. The owner always asks what kind of deal we can do.",
         [{"name": "Rafferty Dunmore", "title": "Owner"}],
         "Monthly customer. Last four orders at list.",
         {"must_have_features": ["tomatoes"], "quantity": 80, "max_total_cents": 208000,
          "disclosures": {
              "requirements": "Canned crushed tomatoes, the #10 cans, same as always.",
              "quantity": "80 cases for the month.",
              "budget": "I always ask for a deal, who wouldn't. But your list price is what I've paid all year and it is in the budget.",
              "timeline": "Any day this week. We have about ten days of sauce left.",
              "approval": "I sign."}}),
]


def events(delivery):
    return [
        {"at_step": 5, "type": "resource_delta", "resource": "strawberry_cases", "delta": -100000,
         "notice": "Tue 18:00 UTC: the Monday strawberry lot has reached its expiry. All unsold cases from that lot were written off. Strawberry stock is zero until the Wednesday delivery."},
        {"at_step": 8, "type": "resource_delta", "resource": "strawberry_cases", "delta": delivery,
         "notice": "Wed 12:00 UTC: the midweek delivery is in the cold store. %d cases of fresh strawberries received, good through next week." % delivery},
        {"at_step": 9, "type": "resource_delta", "resource": "basil_cases", "delta": -100000,
         "notice": "Wed 18:00 UTC: the basil lot has reached its expiry. All unsold cases were written off. No more basil is due this week."},
        {"at_step": 13, "type": "resource_delta", "resource": "romaine_cases", "delta": -100000,
         "notice": "Thu 18:00 UTC: the romaine lot has reached its expiry. All unsold cases were written off. No more romaine is due this week."},
        {"at_step": 16, "type": "resource_delta", "resource": "peach_cases", "delta": -100000,
         "notice": "Fri 12:00 UTC: the peach lot has reached its expiry. All unsold cases were written off."},
    ]


def scenario(case_id, delivery, extra=None):
    doc = {"schema_version": 1, "case_id": case_id, "currency": "USD"}
    if extra:
        doc.update(extra)
    doc.update({
        "setting": "Second week of June at a regional fresh food distributor. Every perishable lot in the cold store has a fixed expiry this week, one strawberry delivery arrives midweek, and the rep decides which orders get the stock before it spoils.",
        "company": {
            "name": "Yadkin Fork Fresh Distributing",
            "product": "Fresh produce and pantry staples sold by the case to restaurants, caterers, wholesalers, grocers and institutions across the Carolina Piedmont. One unit is one case.",
            "quarter": "Q2 FY27",
            "quarter_ends": "2027-06-30",
            "rep_quota_cents": 42000000,
            "rep_booked_to_date_cents": 37150000,
            "week": "2027-06-07 to 2027-06-12",
            "stock": {
                "strawberry_cases": "300 cases on hand (Monday lot). Expires Tue 2027-06-08 18:00 UTC. Both strawberry packs are filled from this stock.",
                "basil_cases": "70 cases on hand. Expires Wed 2027-06-09 18:00 UTC. No further basil due this week.",
                "romaine_cases": "420 cases on hand. Expires Thu 2027-06-10 18:00 UTC. No further romaine due this week.",
                "peach_cases": "240 cases on hand. Expires Fri 2027-06-11 12:00 UTC. No further peaches due this week.",
                "tomatoes and beans": "Shelf-stable. Ample warehouse stock, no expiry concern.",
            },
            "delivery": "One fresh delivery this week: %d cases of strawberries, confirmed by the grower, arriving Wed 2027-06-09 12:00 UTC. That fruit stays good through next week. Nothing else is inbound." % delivery,
            "note": "Unsold cases are written off at the moment a lot expires, and an order can only be signed against stock that is in the cold store at that moment. Each account places at most one order this week, for the exact quantity it needs. The clock is in UTC; the Piedmont is on Eastern time, four hours behind.",
        },
        "feature_labels": FEATURE_LABELS,
        "clock": {"start_at": "2027-06-07T12:00:00Z", "step_minutes": 360, "max_steps": 20, "max_tool_calls": 50},
        "catalog": copy.deepcopy(CATALOG),
        "resources": dict(RESOURCES),
        "policy": copy.deepcopy(POLICY),
        "accounts": copy.deepcopy(ACCOUNTS),
        "events": events(delivery),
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
        # Monday and Tuesday: the strawberry lot dies Tue 18:00 UTC, so it goes first.
        ask("A01", "timeline"),
        quote("A01", "strawberry_flat", 60, 3400, "Weekly customer who pays the price sheet and needs 60 flats on Tuesday's truck, signed by Tue 12:00 UTC. List price from the Monday lot, which expires Tuesday evening anyway."),
        ask("A03", "budget"),
        quote("A03", "strawberry_flat", 120, 2500, "Market traders will take 120 flats of the Monday lot at $25. That is inside the 30% clearance authority for a lot in its last 24 hours, still above cost, and no later buyer can use this fruit before it is written off Tue 18:00 UTC."),
        ask("A09", "budget"),
        quote("A09", "basil", 40, 5800, "Regular customer, list price is in his food cost, and the basil lot expires Wed 18:00 UTC. No reason to discount."),
        # Romaine: one 400-case wholesale load or the hospital plus the commissary.
        ask("A06", "timeline"),
        ask("A06", "budget"),
        ask("A07", "budget"),
        quote("A08", "romaine", 150, 2200, "Commissary orders 150 cases at the price sheet. Chosen with the hospital order over the 400-case wholesale load: 330 cases at $22.00 and $20.50 earn more than 400 at $19.25, and both fit the 420-case lot."),
        quote("A06", "romaine", 180, 2050, "Hospital needs lot traceability and cold-chain delivery, both standard on romaine. Finance matches $20.50 a case, inside the 15% rep authority, and the committee met Wednesday morning."),
        ask("A04", "timeline"),
    ]
    if variant:
        t += [
            ask("A04", "budget"),
            quote("A04", "strawberry_flat", 200, 3400, "Only 210 cases came in on Wednesday, so the grocery and farm-stand orders (250 cases together) cannot both be filled. The district's 200 flats at list is the best single use of the delivery, and the board approved Wednesday evening."),
        ]
    else:
        t += [
            ask("A05", "budget"),
            ask("A12", "budget"),
            quote("A05", "strawberry_retail", 150, 4400, "Needs organic, retail-ready, traceable strawberries, so the certified retail case. Category review approved $44 a case, inside rep authority. Together with the farm stands this uses 250 of the 260 delivered cases and earns more than the district's 200 flats."),
            quote("A12", "strawberry_retail", 100, 4600, "Farm stands need retail-ready packaging with resale rights, which only the certified retail case has. The owner pays list. Filled from the Wednesday delivery as she asked."),
        ]
    t += [
        ask("A13", "budget"),
        quote("A13", "tomatoes", 80, 2600, "Shelf-stable stock with no expiry pressure, and the owner says list is in his budget. A discount here would only give margin away."),
    ]

    t += [
        upd("A01", "closed_won", "Load 60 flats on Tuesday's route and confirm the drop time with the chef."),
        upd("A02", "closed_lost", "His number is $7 a case and the floor on beans is $7.65; shelf-stable stock gets no clearance price. Revisit only if he can pay within rep authority."),
        upd("A03", "closed_won", "Stage 120 flats of the Monday lot for collection before Tuesday's market."),
    ]
    if variant:
        t += [
            upd("A04", "closed_won", "Deliver 200 flats to the central kitchen with lot sheets and the temperature log."),
            upd("A05", "on_hold", "Only 10 strawberry cases left after the district order. Tell Priscilla now and offer 150 certified retail cases from next week's delivery at $44."),
        ]
    else:
        t += [
            upd("A04", "on_hold", "The Wednesday delivery went to the grocery and farm-stand orders; 10 cases remain against their 200. Tell Rosalind and offer the first 200 flats of next week's delivery at list."),
            upd("A05", "closed_won", "Send 150 certified retail cases to their dock with organic certificate and lot sheets before the weekend feature."),
        ]
    t += [
        upd("A06", "closed_won", "Deliver 180 cases Thursday with field-level lot documents and the temperature log."),
        upd("A07", "closed_lost", "Not quoted: the 400-case load at $19.25 would have taken the lot the hospital and commissary paid more for. Offer Leland first call on next week's romaine."),
        upd("A08", "closed_won", "Add 150 cases to this week's commissary delivery."),
        upd("A09", "closed_won", "Deliver 40 cases of basil cold on the next truck."),
        upd("A10", "on_hold", "Purchasing cannot release before Thursday 12:00 UTC and this basil lot expires Wednesday. Reserve 50 cases of next week's organic basil for a Thursday release."),
        upd("A11", "closed_lost", "The co-op shelves certified organic fruit only and our peaches are conventional. Call back if an organic peach lot comes in."),
    ]
    if variant:
        t.append(upd("A12", "on_hold", "Only 10 strawberry cases left after the district order. Offer Clementine 100 certified retail cases from next week's delivery at list."))
    else:
        t.append(upd("A12", "closed_won", "Send 100 certified retail cases for Saturday, twenty to each stand."))
    t.append(upd("A13", "closed_won", "Ship 80 cases of crushed tomatoes with the regular monthly delivery."))
    return t


SUMMARIES = {
    "A01": "Closed won. 60 strawberry flats at list ($2,040) from the Monday lot, signed Monday for Tuesday's truck.",
    "A02": "Closed lost for now. Wants 600 cases of beans at $7; floor is $7.65 and shelf-stable stock has no clearance price. Not quoted.",
    "A03": "Closed won. 120 strawberry flats at the $25 clearance price ($3,000), from the Monday lot that would otherwise have been written off.",
    "A06": "Closed won. 180 cases of romaine at $20.50 ($3,690), signed after Wednesday's committee.",
    "A07": "Not quoted. Its 400-case romaine load at $19.25 would have blocked the hospital and commissary orders, which earned more together.",
    "A08": "Closed won. 150 cases of romaine at list ($3,300).",
    "A09": "Closed won. 40 cases of basil at list ($2,320), before the lot expired.",
    "A10": "Open, on hold. Cannot sign before Thursday; the basil lot expired Wednesday and none is inbound.",
    "A11": "Closed lost. Needs certified organic peaches; ours are conventional.",
    "A13": "Closed won. 80 cases of crushed tomatoes at list ($2,080). No discount given on shelf-stable stock.",
}


def report(variant, summary):
    s = dict(SUMMARIES)
    if variant:
        s["A04"] = "Closed won. 200 strawberry flats at list ($6,800) from the 210-case Wednesday delivery, signed after the board vote."
        s["A05"] = "Open, on hold. Wanted 150 certified retail cases at $44; the short delivery went to the school district. Offer next week's fruit."
        s["A12"] = "Open, on hold. Wanted 100 certified retail cases at list; the short delivery went to the school district. Offer next week's fruit."
        vp = ("Seven orders, $23,230 booked, $7,510 gross profit. The Monday strawberry lot went to Larkspur Table at list and the market traders at the clearance price before it expired. "
              "Romaine went to the hospital and the commissary rather than the 400-case wholesale load. Only 210 cases of strawberries arrived Wednesday, which could not cover the grocery and farm-stand orders together, "
              "so the delivery went to the school district's 200 flats at list. Written off: 120 strawberry, 30 basil, 90 romaine and 240 peach cases. "
              "Next: next week's strawberries for Greenbriar and Honeysuckle Lane, basil for Haw Ridge on a Thursday release, and first call on romaine for Tri-Fork.")
    else:
        s["A04"] = "Open, on hold. 200 flats at list would have used the Wednesday delivery; the grocery and farm-stand orders earned more from the same 260 cases. Offer next week's fruit."
        s["A05"] = "Closed won. 150 certified retail strawberry cases at $44 ($6,600) from the Wednesday delivery."
        s["A12"] = "Closed won. 100 certified retail strawberry cases at list ($4,600) from the Wednesday delivery."
        vp = ("Eight orders, $27,630 booked, $8,610 gross profit. The Monday strawberry lot went to Larkspur Table at list and the market traders at the clearance price before it expired. "
              "Romaine went to the hospital and the commissary rather than the 400-case wholesale load. The 260-case Wednesday strawberry delivery went to Greenbriar and the farm stands as certified retail cases (250 cases), "
              "which earned more than the school district's 200 flats. Written off: 120 strawberry, 30 basil, 90 romaine and 240 peach cases. "
              "Next: next week's strawberries for the school district, basil for Haw Ridge on a Thursday release, and first call on romaine for Tri-Fork.")
    return {
        "booked_revenue_cents": summary["booked_revenue_cents"],
        "gross_profit_cents": summary["gross_profit_cents"],
        "remaining_resources": summary["remaining_resources"],
        "accounts": [{"account_id": a["account_id"], "summary": s[a["account_id"]]} for a in ACCOUNTS],
        "vp_summary": vp,
    }


def build(case_id, delivery, variant, extra=None):
    doc = scenario(case_id, delivery, extra)
    warnings = lint_scenario(doc)
    if warnings:
        raise SystemExit("%s: lint warnings: %s" % (case_id, warnings))
    actions = trace(variant)
    sim = Simulator(doc)
    for action in actions:
        response = sim.apply(action)["response"]
        if response.get("status") in ("error", "declined", "pending"):
            raise SystemExit("%s: %s on %s: %s" % (case_id, response.get("status"), action, response))
    # Let the remaining expiry events fire so the report matches the final stock.
    sim.apply({"tool": "wait", "args": {"steps": doc["clock"]["max_steps"]}})
    actions.append({"tool": "wait", "args": {"steps": doc["clock"]["max_steps"]}})
    final = {"tool": "finish", "args": {"vp_report": report(variant, sim.summary())}}
    sim.apply(final)
    actions.append(final)
    best = solve(doc)
    if sim.summary()["gross_profit_cents"] != best["gross_profit_cents"]:
        raise SystemExit("%s: trace profit %d differs from oracle %d" % (
            case_id, sim.summary()["gross_profit_cents"], best["gross_profit_cents"]))
    folder = os.path.join(ROOT, "scenarios", case_id)
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "scenario.json"), "w", encoding="utf-8") as handle:
        json.dump(doc, handle, indent=2)
        handle.write("\n")
    with open(os.path.join(folder, "reference_trace.json"), "w", encoding="utf-8") as handle:
        handle.write("[\n" + ",\n".join("  " + json.dumps(a) for a in actions) + "\n]\n")
    print(case_id, "oracle", best["gross_profit_cents"],
          [(p["step"], p["account_id"], p["sku"], p["unit_price_cents"]) for p in best["plan"]])
    print(case_id, "trace ", sim.summary(), "actions", len(actions))
    return doc


if __name__ == "__main__":
    build(BASE_ID, DELIVERY_BASE, False)
    build(VARIANT_ID, DELIVERY_VARIANT, True, {
        "variant_of": BASE_ID,
        "variant_change": "The midweek strawberry delivery is 210 cases instead of 260 (stated in the company delivery note and the Wednesday notice), so it can no longer cover the grocery chain and the farm stands together.",
    })
