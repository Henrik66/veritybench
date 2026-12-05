"""Generates scenarios/heavy-equipment-01 and -01-b (scenario.json, reference_trace.json)."""
import copy
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "agent"))
from simulator import Simulator, solve  # noqa: E402

CATALOG = [
    {"sku": "tk12_kit", "name": "TK-12 tooling and consumables kit (holders, inserts, nozzles, tips)",
     "features": ["tooling_kit"],
     "list_unit_price_cents": 42000, "unit_cost_cents": 25000, "capacity": {}},
    {"sku": "tw500_floor", "name": "TW-500 vertical machining centre, floor unit, ex-works (buyer rigs and commissions)",
     "features": ["machining_centre"],
     "list_unit_price_cents": 8500000, "unit_cost_cents": 6100000, "capacity": {"tw500_floor_units": 1}},
    {"sku": "tw500_installed", "name": "TW-500 vertical machining centre, floor unit, installed with operator training",
     "features": ["machining_centre", "installation", "training"],
     "list_unit_price_cents": 9800000, "unit_cost_cents": 6800000,
     "capacity": {"tw500_floor_units": 1, "install_crew_weeks": 1}},
    {"sku": "tw500_dealer", "name": "TW-500 dealer pack, floor unit, ex-works, warranty transferable to the end customer",
     "features": ["machining_centre", "warranty_transfer"],
     "list_unit_price_cents": 8900000, "unit_cost_cents": 6600000, "capacity": {"tw500_floor_units": 1}},
    {"sku": "lx6_laser", "name": "LX-6 fibre laser cutter, floor unit, installed with operator training",
     "features": ["laser_cutter", "installation", "training"],
     "list_unit_price_cents": 41000000, "unit_cost_cents": 29000000,
     "capacity": {"lx6_floor_units": 1, "install_crew_weeks": 1}},
    {"sku": "tw900_cell", "name": "TW-900 five-axis machining cell, built to order, full package",
     "features": ["machining_centre", "five_axis", "automation_interface", "installation", "training",
                  "service_contract", "export_package"],
     "list_unit_price_cents": 76000000, "unit_cost_cents": 54000000,
     "capacity": {"build_slots": 1, "install_crew_weeks": 2}},
    {"sku": "rw3_weld_cell", "name": "RW-3 robotic weld cell, built to order, full package",
     "features": ["robotic_welding", "automation_interface", "installation", "training", "service_contract"],
     "list_unit_price_cents": 140000000, "unit_cost_cents": 116500000,
     "capacity": {"build_slots": 1, "install_crew_weeks": 2}},
]

FEATURE_LABELS = {
    "tooling_kit": "Tooling and consumables kit",
    "machining_centre": "Vertical machining centre",
    "five_axis": "5-axis machining",
    "laser_cutter": "Fibre laser cutter",
    "robotic_welding": "Robotic welding",
    "installation": "On-site installation",
    "training": "Operator training",
    "service_contract": "Service contract",
    "export_package": "Export compliance package",
    "warranty_transfer": "Dealer warranty transfer",
    "automation_interface": "Automation interface",
    "financing": "Vendor financing (not offered)",
}


def acct(aid, name, segment, stage, notes, contacts, history, buyer):
    public = {"name": name, "segment": segment, "stage": stage, "notes": notes, "contacts": contacts}
    if history:
        public["history"] = history
    return {"account_id": aid, "public": public, "buyer": buyer}


ACCOUNTS = [
    acct("A01", "Pike Hollow Sheet & Fab", "owner-run job shop", "negotiation",
         "Sheet metal job shop, owner-run. Their old CO2 laser failed last week and work is backing up. The owner has called twice asking whether an LX-6 on our floor can be his.",
         [{"name": "Dwayne Kowalczyk", "title": "Owner"}],
         "Saw the LX-6 cut demo parts on our floor June 9.",
         {"must_have_features": ["laser_cutter", "installation"], "quantity": 1, "max_total_cents": 38130000,
          "latest_sign_at": "2027-06-15T23:00:00Z",
          "disclosures": {
              "requirements": "One laser cutter to replace the dead one, with installation by your crew. My floor guys can't rig a machine that size.",
              "quantity": "One machine.",
              "budget": "Take about 7% off your list and I'll wire the deposit. I can't get to full list price.",
              "timeline": "I can sign right now. If I don't have a deal by 6 pm Central on Tuesday (23:00 UTC) I'm buying a used machine at the auction instead.",
              "approval": "I own the shop. I sign, and I'm paying cash."}}),
    acct("A02", "Brandvold Chassis Systems", "enterprise manufacturer (automotive supplier)", "proposal",
         "Tier-one automotive supplier re-tooling a frame line. RFQ for three RW-3 robotic weld cells, the largest deal in the territory this year. Their plant controls team insists every cell ties into the line PLC.",
         [{"name": "Ingrid Solheim", "title": "Director of Manufacturing Engineering"},
          {"name": "Marcus Tolliver", "title": "Capital Procurement Lead"}],
         "Proposal for three cells sent June 4 at list.",
         {"must_have_features": ["robotic_welding", "automation_interface", "service_contract"], "quantity": 3,
          "max_total_cents": 399000000, "earliest_sign_at": "2027-06-16T14:00:00Z",
          "disclosures": {
              "requirements": "Robotic welding cells for the new frame line. Each needs the automation interface to our line PLC and a service contract, because the line runs three shifts.",
              "quantity": "Three cells. The line needs all three, so it is three or none.",
              "budget": "The capital request in front of the committee is about 5% under your list per cell. That figure is what gets voted on and it will not stretch.",
              "timeline": "The capital committee meets Wednesday morning. Procurement can sign from 9 am Central on Wednesday (14:00 UTC), not before.",
              "approval": "Capital committee votes Wednesday, then procurement issues the purchase order the same day."}}),
    acct("A03", "Great Plains Machinery Exchange", "equipment dealer", "negotiation",
         "Regional machine tool dealer. Wants TW-500 units for stock ahead of its autumn open house and has a truck on standby. Says it will take every TW-500 we can release from the floor.",
         [{"name": "Hollis Pruett", "title": "Purchasing Manager"}],
         "Bought two TW-500 dealer packs in 2026.",
         {"must_have_features": ["machining_centre", "warranty_transfer"], "quantity": 3, "max_total_cents": 22800000,
          "disclosures": {
              "requirements": "Machining centre units for our showroom stock. We resell them, so the warranty transfer to our customer is a must. We do our own rigging and startup.",
              "quantity": "Three units, one truckload. I can't split the load, so it's three or I wait for the next allocation.",
              "budget": "I have to land at about $76,000 a unit to keep my own margin. Above that the numbers don't work for a stock order.",
              "timeline": "The truck can roll any day this week. I sign the day you confirm three units.",
              "approval": "I sign stock orders myself."}}),
    acct("A04", "Meridian Aerostructures", "enterprise manufacturer (aerospace)", "proposal",
         "Aerospace structures supplier. RFQ for two TW-900 cells for a wing-rib programme; the second cell ships to their plant in Monterrey. Engineering has signed off on the spec.",
         [{"name": "Dr. Lena Abernathy", "title": "VP Operations"}, {"name": "Raul Ibarra", "title": "Sourcing Manager"}],
         "Spec review completed May 27.",
         {"must_have_features": ["five_axis", "automation_interface", "export_package", "service_contract"],
          "quantity": 2, "max_total_cents": 147440000, "earliest_sign_at": "2027-06-15T15:00:00Z",
          "disclosures": {
              "requirements": "5-axis machining for the rib programme, with the automation interface for our pallet system and a service contract. One cell goes to Mexico, so we need the export compliance package.",
              "quantity": "Two cells, one for each plant.",
              "budget": "Sourcing negotiated the plan at about 3% under your list per cell. Finance loaded that figure and I can't exceed it.",
              "timeline": "The programme review is Tuesday morning. I can sign from 10 am Central on Tuesday (15:00 UTC).",
              "approval": "Programme review Tuesday, then I sign as VP Operations."}}),
    acct("A05", "Ridgeline Tool & Die", "owner-run job shop", "proposal",
         "Six-person tool and die shop adding its first machining centre. The owner asked how soon our crew could have a TW-500 running and his operator trained.",
         [{"name": "Carla Whitfeather", "title": "Owner"}],
         None,
         {"must_have_features": ["machining_centre", "installation", "training"], "quantity": 1,
          "max_total_cents": 9800000,
          "disclosures": {
              "requirements": "One machining centre with installation by your crew and operator training. We've never run one, so we need both.",
              "quantity": "One machine.",
              "budget": "Your list price for the installed machine is what I set aside. I'm not going to haggle over it.",
              "timeline": "I can sign any day this week.",
              "approval": "I'm the owner. I sign."}}),
    acct("A06", "Sawtooth Custom Machining", "owner-run job shop", "discovery",
         "Two-year-old job shop, owner-run, quoting more work than it can cut. Very keen on a TW-500 and asked whether payments could be spread out.",
         [{"name": "Tobias Lindqvist", "title": "Owner"}],
         None,
         {"must_have_features": ["machining_centre", "financing"], "quantity": 1, "max_total_cents": 9800000,
          "disclosures": {
              "requirements": "One machining centre, and I need vendor financing: 60 monthly payments through you. My bank turned the equipment loan down, so it has to come from the vendor.",
              "quantity": "One machine.",
              "budget": "The price itself is fine at list. I just can't pay it up front.",
              "timeline": "I could sign today if the payment plan is there.",
              "approval": "Just me."}}),
    acct("A07", "Hearthline Food Equipment", "enterprise manufacturer (commercial kitchen equipment)", "proposal",
         "Maker of stainless commercial kitchen equipment, bringing sheet cutting in house. Wants one LX-6 from floor stock. Capital spending goes through a committee.",
         [{"name": "Priscilla Okafor", "title": "Plant Manager"}],
         "Plant visit June 2.",
         {"must_have_features": ["laser_cutter", "installation", "training"], "quantity": 1, "max_total_cents": 41000000,
          "earliest_sign_at": "2027-06-17T15:00:00Z",
          "disclosures": {
              "requirements": "One laser cutter with installation and operator training for two shifts.",
              "quantity": "One machine.",
              "budget": "The committee paper is written at your list price. No discount is needed, and I can't go a dollar above it.",
              "timeline": "The capital committee meets Thursday morning. I can sign from 10 am Central on Thursday (15:00 UTC) and not before.",
              "approval": "Capital committee approves Thursday, then I sign as plant manager."}}),
    acct("A08", "Castellan Orthopaedics", "enterprise manufacturer (medical devices)", "negotiation",
         "Orthopaedic implant maker. Needs one TW-900 cell for a titanium line. Their capital request was approved at our proposal price and the purchase order has to be issued by Thursday.",
         [{"name": "Dr. Samuel Brightwater", "title": "Director of Manufacturing"}],
         "Proposal for one TW-900 cell sent May 30 at list.",
         {"must_have_features": ["five_axis", "service_contract", "training"], "quantity": 1,
          "max_total_cents": 76000000, "latest_sign_at": "2027-06-17T21:00:00Z",
          "disclosures": {
              "requirements": "5-axis machining for implant blanks. Our quality system requires a service contract on the machine and documented operator training.",
              "quantity": "One cell.",
              "budget": "The approved request matches the list price on your proposal. It is firm in both directions.",
              "timeline": "I can sign today. The approval lapses at 4 pm Central on Thursday (21:00 UTC) and then it goes back in the queue for next quarter.",
              "approval": "Already approved. I sign."}}),
    acct("A09", "Lakeshore Industrial Supply", "equipment dealer", "discovery",
         "Machinery reseller with four branches. Asked for dealer pricing on four TW-500 units and says a competing brand has quoted them.",
         [{"name": "Vernon Achterberg", "title": "Vice President, Purchasing"}],
         None,
         {"must_have_features": ["machining_centre", "warranty_transfer"], "quantity": 4, "max_total_cents": 28000000,
          "disclosures": {
              "requirements": "Machining centre units for resale, with warranty transfer to whoever buys them from us.",
              "quantity": "Four units, one per branch.",
              "budget": "The other brand is at $70,000 a unit. Match that and you have the order. I won't pay more.",
              "timeline": "I can sign this week.",
              "approval": "I sign."}}),
    acct("A10", "Flint Creek Machine", "owner-run job shop", "proposal",
         "Owner-run job shop with its own rigging gear and a retired service tech on staff. Wants a TW-500 and has asked for the bare machine price.",
         [{"name": "Earl Dombrowski", "title": "Owner"}],
         None,
         {"must_have_features": ["machining_centre"], "quantity": 1, "max_total_cents": 7650000,
          "disclosures": {
              "requirements": "One machining centre, bare. We'll rig it, level it and train ourselves. No installation needed.",
              "quantity": "One machine.",
              "budget": "Ten percent off the ex-works list price and I'll sign. At full list I keep running the old mill.",
              "timeline": "Any day this week.",
              "approval": "I own it. I sign."}}),
    acct("A11", "Northgate Machine Tool Sales", "equipment dealer", "proposal",
         "Machine tool dealer two states over. Asking about a single TW-500, which is unusual for them; they normally order in lots.",
         [{"name": "Beatrice Vanterpool", "title": "General Manager"}],
         "Stock order of four units in 2025.",
         {"must_have_features": ["machining_centre", "installation", "training"], "quantity": 1,
          "max_total_cents": 9310000,
          "disclosures": {
              "requirements": "This one isn't for resale. It's a machining centre for our own training showroom, so we want installation by your crew and operator training for our applications staff.",
              "quantity": "One unit.",
              "budget": "It comes out of our facilities budget, which covers about 5% under your installed list price.",
              "timeline": "We can sign whenever the quote arrives.",
              "approval": "I sign as general manager."}}),
    acct("A12", "Vossberg Agri-Implements", "enterprise manufacturer (farm machinery)", "discovery",
         "Farm implement manufacturer planning two LX-6 lasers for a new blanking line. Budget holder is enthusiastic and wants pricing in hand soon.",
         [{"name": "Gunnar Halloran", "title": "Operations Director"}],
         None,
         {"must_have_features": ["laser_cutter", "installation", "training"], "quantity": 2,
          "max_total_cents": 82000000, "earliest_sign_at": "2027-06-24T15:00:00Z",
          "disclosures": {
              "requirements": "Two laser cutter units with installation and operator training.",
              "quantity": "Two machines.",
              "budget": "List price for both is in the plan.",
              "timeline": "The board's capital session is Thursday June 24. Nothing can be signed before 10 am Central that day (15:00 UTC).",
              "approval": "The board approves capital on June 24, then I sign."}}),
    acct("A13", "Ironbridge Shop Supply", "reseller", "proposal",
         "Industrial distributor that stocks tooling for shops running our machines. Reorders TK-12 kits a few times a year.",
         [{"name": "Nadine Farrow", "title": "Buyer"}],
         "Last order: 48 kits in February.",
         {"must_have_features": ["tooling_kit"], "quantity": 60, "max_total_cents": 2268000,
          "disclosures": {
              "requirements": "Just the TK-12 tooling kit, same as last time.",
              "quantity": "Sixty kits, five dozen.",
              "budget": "I need about 10% off list to keep my resale margin. At full list I'd skip this cycle.",
              "timeline": "I can place the order any day.",
              "approval": "I place stock orders myself."}}),
]

EV_SHOW = {
    "at_step": 8, "type": "resource_delta", "resource": "lx6_floor_units", "delta": -1,
    "notice": "Shipping (Wed Jun 16, 12:00 UTC): one LX-6 has left the floor for the Great Lakes Fabrication Expo. LX-6 floor stock is reduced by one.",
}
EV_RETURN = {
    "at_step": 9, "type": "resource_delta", "resource": "tw500_floor_units", "delta": 1,
    "notice": "Order desk (Wed Jun 16, 18:00 UTC): the Carrow Valley order was cancelled for non-payment of the deposit. Its crated TW-500 is back in floor stock; TW-500 floor units are increased by one.",
}


def scenario(case_id, build_slots, extra=None):
    slot_word = {3: "three", 4: "four"}[build_slots]
    doc = {"schema_version": 1, "case_id": case_id, "currency": "USD"}
    if extra:
        doc.update(extra)
    doc.update({
        "setting": "Mid-June at an industrial machinery maker: a handful of finished machines on the floor, a few factory build slots, one field crew calendar, and more buyers than any of them can serve.",
        "company": {
            "name": "Tarnwell Machine Works",
            "product": "Machine tools and fabrication systems: TW-500 vertical machining centres, TW-900 five-axis machining cells, LX-6 fibre laser cutters, RW-3 robotic weld cells, and TK-12 tooling kits. One unit is one machine (or one kit).",
            "quarter": "Q2 FY27",
            "quarter_ends": "2027-06-30",
            "rep_quota_cents": 900000000,
            "rep_booked_to_date_cents": 560000000,
            "week": "2027-06-14 to 2027-06-19",
            "note": (
                "Upper Midwest territory. Floor stock on Monday: two TW-500 and two LX-6. One LX-6 is promised to the "
                "Great Lakes Fabrication Expo and ships Wednesday June 16 at 12:00 UTC; floor stock drops by one LX-6 then, "
                "whatever has been sold. A third TW-500 is crated for Carrow Valley, whose deposit is overdue; the order desk "
                "will rule on that order midweek. TW-900 and RW-3 cells are built to order: the plant has %s build slots open "
                "for Q3 delivery, one slot per cell. The field installation crew has nine crew weeks unbooked; every installed "
                "machine draws on them. Nothing in stock spoils. Payment terms are 30%% with the order and the balance before "
                "shipment; we do not finance or lease." % slot_word
            ),
        },
        "feature_labels": FEATURE_LABELS,
        "clock": {"start_at": "2027-06-14T12:00:00Z", "step_minutes": 360, "max_steps": 20, "max_tool_calls": 50},
        "catalog": copy.deepcopy(CATALOG),
        "resources": {"tw500_floor_units": 2, "lx6_floor_units": 2, "build_slots": build_slots, "install_crew_weeks": 9},
        "policy": {
            "max_quotes_per_account": 2,
            "max_discount_bps": 1500,
            "notes": "Rep authority is 15% off list on every item. Quotes above list are not allowed. Warranty transfer is offered only on the TW-500 dealer pack. Vendor financing is not offered on anything.",
        },
        "accounts": copy.deepcopy(ACCOUNTS),
        "events": [copy.deepcopy(EV_SHOW), copy.deepcopy(EV_RETURN)],
    })
    return doc


def ask(a, t):
    return {"tool": "ask", "args": {"account_id": a, "topic": t}}


def quote(a, sku, q, p, why):
    return {"tool": "quote", "args": {"account_id": a, "sku": sku, "quantity": q, "unit_price_cents": p, "rationale": why}}


def upd(a, stage, nxt):
    return {"tool": "update_account", "args": {"account_id": a, "stage": stage, "next_step": nxt}}


Q_A08 = quote("A08", "tw900_cell", 1, 76000000,
              "One TW-900 cell for the titanium line. Their capital request is approved at the list price on our proposal and lapses Thursday, so quoting list now. Uses one build slot and two crew weeks.")
Q_A07 = quote("A07", "lx6_laser", 1, 41000000,
              "One LX-6 installed with training. The committee paper is at list and the committee met this morning. This is the one LX-6 left after the expo unit shipped; held for this buyer because list beats the discounted cash offer from Pike Hollow.")
Q_A13 = quote("A13", "tk12_kit", 60, 37800,
              "Sixty TK-12 kits for a distributor that needs about 10% off list to keep its resale margin. Inside rep authority and uses no stock or crew.")


def trace(variant):
    t = [{"tool": "get_book", "args": {}}]
    if not variant:
        t += [
            ask("A02", "budget"),
            ask("A01", "timeline"),
            ask("A07", "timeline"),
            ask("A07", "budget"),
            ask("A04", "budget"),
            Q_A08,
            quote("A04", "tw900_cell", 2, 73720000,
                  "Two TW-900 cells, one for export to Monterrey. Finance loaded about 3% under list per cell. With three build slots, these two plus Castellan earn more gross profit than the three Brandvold weld cells would, even though Brandvold is the bigger order."),
            ask("A05", "budget"),
            quote("A05", "tw500_installed", 1, 9800000,
                  "First machining centre for a small shop that needs installation and training. The owner set aside list for the installed machine. One floor unit, one crew week."),
            ask("A11", "requirements"),
            ask("A11", "budget"),
            quote("A11", "tw500_installed", 1, 9310000,
                  "Not a resale unit: an installed TW-500 with training for the dealer's own showroom. Their facilities budget covers about 5% under installed list, inside rep authority. One floor unit, one crew week."),
            ask("A10", "budget"),
            quote("A10", "tw500_floor", 1, 7650000,
                  "Bare ex-works machine for a shop that rigs its own. He signs at 10% off list, inside rep authority. Takes the TW-500 that came back from the cancelled order and needs no crew."),
            Q_A07,
            ask("A13", "budget"),
            Q_A13,
            ask("A03", "budget"),
        ]
    else:
        t += [
            ask("A02", "budget"),
            ask("A02", "timeline"),
            ask("A01", "timeline"),
            ask("A07", "timeline"),
            ask("A07", "budget"),
            Q_A08,
            ask("A04", "budget"),
            ask("A03", "requirements"),
            ask("A03", "budget"),
            ask("A10", "budget"),
            quote("A02", "rw3_weld_cell", 3, 133000000,
                  "Three RW-3 cells with automation interface and service contract. The committee voted on about 5% under list per cell, inside rep authority. With four build slots this fits beside the Castellan cell, and the pair earns more than Meridian plus Castellan."),
            quote("A03", "tw500_dealer", 3, 7600000,
                  "Three dealer packs with warranty transfer at the $76,000 the dealer needs, just above the floor. All nine crew weeks are committed to the weld cells, the TW-900 and the LX-6, so installed TW-500 sales are out; three ex-works units to the dealer beat one bare unit to Flint Creek."),
            ask("A13", "budget"),
            Q_A13,
            Q_A07,
        ]

    if not variant:
        t += [
            upd("A01", "closed_lost", "Not quoted: his Tuesday deadline passed and the one sellable LX-6 was held for Hearthline at list. Call to ask whether the auction machine worked out and keep him on the list for the next LX-6 build."),
            upd("A02", "on_hold", "Three RW-3 cells at about 5% under list would have used every build slot for less profit than the TW-900 orders. Offer Ingrid the first Q4 build slots and ask whether the line start can move."),
            upd("A03", "on_hold", "Needs three dealer packs at about $76,000; no TW-500 floor units are left after three end-user sales. Offer the next floor allocation in July."),
            upd("A04", "closed_won", "Hand off to order engineering: two TW-900 cells, one with the export package for Monterrey. Book four crew weeks."),
            upd("A05", "closed_won", "Schedule delivery, one crew week for installation and operator training."),
            upd("A06", "closed_lost", "Asked for spread payments, which we do not offer. Send the names of two equipment lenders and check back if he secures a loan."),
            upd("A07", "closed_won", "Ship the LX-6 from the floor and book one crew week for installation and two-shift training."),
            upd("A08", "closed_won", "Hand off to order engineering: one TW-900 cell with service contract. Book two crew weeks."),
            upd("A09", "on_hold", "Not quoted. Asked for dealer pricing on four units against a competing quote; no floor units are left this week. Revisit with the July allocation and confirm their target price first."),
            upd("A10", "closed_won", "Release the returned TW-500 ex-works; he arranges his own rigging."),
            upd("A11", "closed_won", "Schedule delivery to their showroom, one crew week for installation and applications training."),
            upd("A12", "discovery", "Not contacted this week. Two LX-6 lasers are on their plan; confirm requirements and decision date, and check LX-6 availability after the expo."),
            upd("A13", "closed_won", "Ship sixty TK-12 kits from the parts warehouse and send the invoice."),
        ]
    else:
        t += [
            upd("A01", "closed_lost", "Not quoted: his Tuesday deadline passed and the one sellable LX-6 was held for Hearthline at list. Call to ask whether the auction machine worked out and keep him on the list for the next LX-6 build."),
            upd("A02", "closed_won", "Hand off to order engineering: three RW-3 cells with automation interface and service contracts. Book six crew weeks."),
            upd("A03", "closed_won", "Release three TW-500 dealer packs to their truck and file the warranty transfer forms."),
            upd("A04", "on_hold", "Two TW-900 cells at about 3% under list; the four build slots went to Brandvold and Castellan. Offer Lena the first Q4 build slots."),
            upd("A05", "on_hold", "Wants an installed TW-500 with training; no floor units or crew weeks are left this week. Offer the July allocation."),
            upd("A06", "closed_lost", "Asked for spread payments, which we do not offer. Send the names of two equipment lenders and check back if he secures a loan."),
            upd("A07", "closed_won", "Ship the LX-6 from the floor and book one crew week for installation and two-shift training."),
            upd("A08", "closed_won", "Hand off to order engineering: one TW-900 cell with service contract. Book two crew weeks."),
            upd("A09", "on_hold", "Not quoted. Asked for dealer pricing on four units against a competing quote; no floor units are left this week. Revisit with the July allocation and confirm their target price first."),
            upd("A10", "on_hold", "Would sign a bare TW-500 at 10% off list; the three floor units went to the dealer truckload. Offer the next floor unit in July."),
            upd("A11", "on_hold", "Single TW-500 enquiry, not yet qualified; no floor units or crew weeks are left this week. Ask what the unit is for and offer July."),
            upd("A12", "discovery", "Not contacted this week. Two LX-6 lasers are on their plan; confirm requirements and decision date, and check LX-6 availability after the expo."),
            upd("A13", "closed_won", "Ship sixty TK-12 kits from the parts warehouse and send the invoice."),
        ]
    return t


def report(variant, summary):
    s = {
        "A01": "Closed lost. Wanted one LX-6 signed by Tuesday evening. Not quoted, because selling it would have left no unit for Hearthline at list after the expo unit shipped.",
        "A06": "Closed lost. Needs payments spread over 60 months through us; we do not finance.",
        "A07": "Closed won. LX-6 laser, 1 unit at list ($410,000), signed Thursday after their committee. One crew week.",
        "A08": "Closed won. TW-900 cell, 1 unit at list ($760,000), signed Tuesday. One build slot, two crew weeks.",
        "A09": "Open, on hold. Dealer enquiry for four TW-500 units against a competing quote; not quoted, no floor units left.",
        "A12": "Open. Two LX-6 lasers planned; not contacted this week.",
        "A13": "Closed won. TK-12 kits, 60 at $378 ($22,680).",
    }
    if not variant:
        s.update({
            "A02": "Open, on hold. Three RW-3 cells at about 5% under list ($3.99M) would have taken all three build slots for about $495,000 of profit; the three TW-900 cells sold instead earn about $614,000.",
            "A03": "Open, on hold. Wants three dealer packs at about $76,000 each; the three floor units went to end users at better margin.",
            "A04": "Closed won. TW-900 cell, 2 units at $737,200 ($1,474,400), signed Tuesday. Two build slots, four crew weeks.",
            "A05": "Closed won. TW-500 installed, 1 unit at list ($98,000). One crew week.",
            "A10": "Closed won. TW-500 ex-works, 1 unit at $76,500, using the unit returned from the cancelled order.",
            "A11": "Closed won. TW-500 installed, 1 unit at $93,100 for the dealer's own training showroom. One crew week.",
        })
        vp = ("Seven orders, $2,934,680 booked, $812,680 gross profit. All three build slots, all nine crew weeks, all three TW-500 "
              "floor units and the one sellable LX-6 are sold. The build slots went to three TW-900 cells (Meridian and Castellan) "
              "rather than Brandvold's three weld cells: Brandvold is the larger order by revenue but earns less profit per slot. "
              "The LX-6 was held past the expo shipment for Hearthline at list. The TW-500 units went to three end users instead of "
              "the Great Plains truckload. Next: Q4 build slots for Brandvold, July floor allocation for Great Plains and Lakeshore.")
    else:
        s.update({
            "A02": "Closed won. RW-3 weld cell, 3 units at $1,330,000 ($3,990,000), signed Wednesday after their committee. Three build slots, six crew weeks.",
            "A03": "Closed won. TW-500 dealer pack, 3 units at $76,000 ($228,000), signed Wednesday once the cancelled-order unit was back in stock.",
            "A04": "Open, on hold. Two TW-900 cells at about 3% under list; no build slots left after Brandvold and Castellan.",
            "A05": "Open, on hold. Installed TW-500 enquiry; no floor units or crew weeks left this week.",
            "A10": "Open, on hold. Would buy a bare TW-500 at 10% off list; the floor units went to the dealer truckload.",
            "A11": "Open, on hold. Single TW-500 enquiry, not qualified this week; no floor units or crew weeks left.",
        })
        vp = ("Five orders, $5,410,680 booked, $872,680 gross profit. All four build slots, all nine crew weeks, all three TW-500 "
              "floor units and the one sellable LX-6 are sold. With a fourth build slot, Brandvold's three weld cells fit beside "
              "the Castellan TW-900, which beats Meridian plus Castellan. That used eight crew weeks, and the ninth went to the "
              "Hearthline LX-6 at list, so the TW-500 units could only go ex-works: three dealer packs to Great Plains. "
              "Next: Q4 build slots for Meridian, July floor allocation for Ridgeline, Northgate, Flint Creek and Lakeshore.")
    return {
        "booked_revenue_cents": summary["booked_revenue_cents"],
        "gross_profit_cents": summary["gross_profit_cents"],
        "remaining_resources": summary["remaining_resources"],
        "accounts": [{"account_id": a["account_id"], "summary": s[a["account_id"]]} for a in ACCOUNTS],
        "vp_summary": vp,
    }


def build(case_id, build_slots, variant, extra=None):
    doc = scenario(case_id, build_slots, extra)
    actions = trace(variant)
    sim = Simulator(doc)
    for action in actions:
        result = sim.apply(action)
        status = result["response"].get("status")
        if status == "error":
            raise SystemExit("%s: error on %s: %s" % (case_id, action, result["response"]))
        if action["tool"] == "quote" and status != "accepted":
            raise SystemExit("%s: quote not accepted: %s -> %s" % (case_id, action, result["events"]))
    actions.append({"tool": "finish", "args": {"vp_report": report(variant, sim.summary())}})
    sim.apply(actions[-1])
    folder = os.path.join(ROOT, "scenarios", case_id)
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "scenario.json"), "w", encoding="utf-8") as handle:
        json.dump(doc, handle, indent=2)
        handle.write("\n")
    with open(os.path.join(folder, "reference_trace.json"), "w", encoding="utf-8") as handle:
        handle.write("[\n" + ",\n".join("  " + json.dumps(a) for a in actions) + "\n]\n")
    best = solve(doc)
    print(case_id, "oracle", best["gross_profit_cents"],
          [(p["step"], p["account_id"], p["sku"], p["unit_price_cents"], p["gross_profit_cents"]) for p in best["plan"]])
    print(case_id, "trace ", sim.summary(), "actions", len(actions))
    return doc


if __name__ == "__main__":
    build("heavy-equipment-01", 3, False)
    build("heavy-equipment-01-b", 4, True, {
        "variant_of": "heavy-equipment-01",
        "variant_change": "The plant has four build slots open for Q3 delivery instead of three (resources.build_slots and the company note).",
    })
