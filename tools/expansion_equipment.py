"""A paired spring rental book for industrial bypass and dewatering equipment."""

from copy import deepcopy
from datetime import datetime, timedelta, timezone
from pathlib import Path


START = datetime(2027, 5, 10, 12, tzinfo=timezone.utc)
STEP_MINUTES = 360
CASE_ID = 'pump-rental-01'


def at(step):
    return (START + timedelta(minutes=step * STEP_MINUTES)).strftime('%Y-%m-%dT%H:%M:%SZ')


def product(sku, name, features, list_dollars, cost_dollars, capacity):
    return {
        'sku': sku, 'name': name, 'features': features.split(),
        'list_unit_price_cents': list_dollars * 100,
        'unit_cost_cents': cost_dollars * 100, 'capacity': capacity,
    }


def account(account_id, name, stage, notes, *, features, requirements, quantity,
            approved_unit_price, budget, timeline, approval, opens=None, closes=None, patience=None):
    buyer = {
        'must_have_features': features.split(), 'quantity': quantity,
        'max_total_cents': approved_unit_price * quantity * 100,
        'disclosures': {
            'requirements': requirements,
            'quantity': f'The purchase order is for exactly {quantity} units.',
            'budget': budget, 'timeline': timeline, 'approval': approval,
        },
    }
    if opens is not None:
        buyer['earliest_sign_at'] = at(opens)
    if closes is not None:
        buyer['latest_sign_at'] = at(closes)
    if patience is not None:
        buyer['max_rejections'] = patience
    return {'account_id': account_id, 'public': {'name': name, 'stage': stage, 'notes': notes}, 'buyer': buyer}


def build_cases(sources: Path) -> list[dict]:
    """Return an original pair independent of the source corpus."""
    catalog = [
        product('trident-hf', 'Trident high-flow bypass train', 'high_flow commissioned',
                42000, 38000, {'high_flow_sets': 1, 'certified_starts': 1}),
        product('quietline-qp', 'QuietLine acoustic bypass skid', 'low_noise remote_alarm commissioned',
                24000, 10000, {'quiet_skids': 1, 'certified_starts': 1}),
        product('gridline-electric', 'GridLine electric acoustic bypass skid',
                'low_noise remote_alarm electric_only commissioned',
                29500, 14300, {'quiet_skids': 1, 'certified_starts': 1}),
        product('gritline-gs', 'GritLine solids-handling set', 'solids_handling commissioned',
                17500, 8000, {'slurry_sets': 1, 'certified_starts': 1}),
        product('snapflow-mobile', 'SnapFlow self-priming dewatering unit', 'mobile_dewatering self_priming',
                8750, 5250, {'mobile_sets': 1}),
        product('manifold-kit', 'Field hose and manifold kit', 'manifold_kit',
                3800, 2150, {'hose_kits': 1}),
    ]
    accounts = [
        account('A01', 'Rowan River Diversion JV', 'negotiation',
                'Largest rental in the pipeline. Three identical high-flow trains and three commissioning '
                'sign-offs. The subcontract team closes its bid Wednesday.',
                features='high_flow commissioned',
                requirements='Three high-flow bypass trains, each with certified startup by your crew.',
                quantity=3, approved_unit_price=40500,
                budget='Our approved estimate is around $40,000 per train including startup. Full list is above it.',
                timeline='The bid desk can sign from Tuesday at 12:00 UTC through Wednesday at 18:00 UTC.',
                approval='I can release all three after the bid desk opens. An out-of-spec or over-budget offer '
                'goes straight to the alternate vendor without another round.', opens=4, closes=9, patience=1),
        account('A02', 'Beck Harbor Medical Campus', 'proposal',
                'Temporary bypass beside an occupied surgical wing. Infection Control signed off the power '
                'and noise requirements. A rental skid fits the marked service bay.',
                features='low_noise remote_alarm electric_only commissioned',
                requirements='Low noise, a remote alarm, electric power only and certified startup. '
                'Diesel is prohibited in this bay.',
                quantity=1, approved_unit_price=29500, budget='The GridLine line item uses the current list price.',
                timeline='We can sign through Tuesday at 18:00 UTC, when our work order closes.',
                approval='Facilities can sign after the completed reviews.', closes=5),
        account('A03', 'Dunbar Rail Cutover', 'proposal',
                'A ballast excavation needs paired dewatering sets for a track possession. A sample of '
                'the water carries abrasive solids.',
                features='solids_handling commissioned',
                requirements='Solids handling at both sumps, with certified startup for each set.',
                quantity=2, approved_unit_price=17000,
                budget='Procurement needs the startup-inclusive unit price in the high sixteen thousands.',
                timeline='The permit clears Tuesday at 18:00 UTC. We can sign until Wednesday at 18:00 UTC.',
                approval='The possession permit is the final gate. I then order both sets together.', opens=5, closes=9),
        account('A04', 'Ashknoll Utility Cooperative', 'proposal',
                'Two residential pumping stations need bypass during unattended night work. '
                'The board has the standard acoustic package on its Thursday agenda.',
                features='low_noise remote_alarm commissioned',
                requirements='Low noise, a remote alarm and certified startup at each of our two stations.',
                quantity=2, approved_unit_price=24000,
                budget='The board paper has QuietLine at list. The electric upgrade is outside scope.',
                timeline='Orders open Thursday at 12:00 UTC and the slot closes Friday at 12:00 UTC.',
                approval='I issue the order after the board records approval.', opens=12, closes=16),
        account('A05', 'Muirbank Food Processors', 'proposal',
                'An outdoor sludge sump needs a rental while fixed equipment is inspected. '
                'Maintenance wants one solids-handling set after sanitation handoff.',
                features='solids_handling commissioned',
                requirements='One set with solids handling. Your technician provides certified startup.',
                quantity=1, approved_unit_price=17500, budget='The purchase request uses the GritLine list rate.',
                timeline='Sanitation hands over Wednesday at 18:00 UTC. Our slot runs through Friday at 18:00 UTC.',
                approval='Maintenance has signed off, conditional on the sanitation handoff.', opens=9, closes=17),
        account('A06', 'Tern County Roads Office', 'negotiation',
                'One culvert bypass would use a high-flow train on a separate crew ticket. '
                'The county will take a unit from the state fleet if we miss Thursday.',
                features='high_flow commissioned', requirements='One high-flow bypass train with certified startup.',
                quantity=1, approved_unit_price=42000, budget='The county rental line covers the current list price.',
                timeline='We can sign until Thursday at 18:00 UTC, then we use the state fleet.',
                approval='I can sign the existing line without another committee vote.', closes=13),
        account('A07', 'Hawthorne Museum Renewal', 'proposal',
                'Two excavations need the same portable pump. The contractor crew has started SnapFlow before.',
                features='mobile_dewatering self_priming', requirements='Two self-priming units for mobile dewatering.',
                quantity=2, approved_unit_price=8750, budget='The site order uses the SnapFlow list rate.',
                timeline='We can sign through Friday at 18:00 UTC.', approval='I can sign for the pair.', closes=17),
        account('A08', 'Juniper Stoneworks Yard', 'negotiation',
                'Wants two mobile units on one delivery. A competitor has an outbound truck Wednesday.',
                features='mobile_dewatering self_priming', requirements='Two self-priming units for mobile dewatering.',
                quantity=2, approved_unit_price=8300, budget='The low $8,000s per unit works. List does not compete.',
                timeline='I can sign by Wednesday at 12:00 UTC before the competitor truck leaves.',
                approval='I hold the quarry operating budget.', closes=8),
        account('A09', 'Siskin Canal Maintenance', 'proposal',
                'Requests three matching hose manifolds. Can accept later delivery if confirmed before Monday cutoff.',
                features='manifold_kit', requirements='Three matching hose and manifold kits.',
                quantity=3, approved_unit_price=3600, budget='The order was set up around $3,550 to $3,600 per kit.',
                timeline='I can order until Monday at 18:00 UTC, then it rolls to next week.',
                approval='I can sign within my operating limit.', closes=1),
        account('A10', 'Marl Junction Commerce Park', 'negotiation',
                'Takes two manifold kits for a temporary tie-in. Has its own carrier and cleared technical review.',
                features='manifold_kit', requirements='Two manifold kits on one purchase order.',
                quantity=2, approved_unit_price=3800, budget='The works order has the list price on both kits.',
                timeline='I can sign through Friday at 12:00 UTC.', approval='I issue the purchase order.', closes=16),
        account('A11', 'Pinelog Facilities Cooperative', 'discovery',
                'Stores will need one spare hose manifold if the renewal request clears Thursday.',
                features='manifold_kit', requirements='One hose and manifold kit to hold as a spare.',
                quantity=1, approved_unit_price=3800, budget='The renewal request uses the current kit list price.',
                timeline='Renewal opens Thursday at 12:00 UTC. I can sign through Friday at 18:00 UTC.',
                approval='The stores renewal is the last step. I sign after it clears.', opens=12, closes=17),
        account('A12', 'Sidereal Concrete Formwork', 'negotiation',
                'One portable pump for a small foundation. The site operator does startups and checks '
                'the supplier shortlist on Tuesday.',
                features='mobile_dewatering self_priming', requirements='One self-priming unit for mobile dewatering.',
                quantity=1, approved_unit_price=8550, budget='Around $8,500 with pickup works in the estimate.',
                timeline='I need it signed by Tuesday at 18:00 UTC to schedule pickup.',
                approval='I can sign today.', closes=5),
        account('A13', 'Hinton Waste Transfer Works', 'discovery',
                'Comparing GritLine for a leachate sump. Operations flagged a chemical compatibility certificate.',
                features='solids_handling chemical_certificate',
                requirements='Solids handling and a chemical compatibility certificate for corrosive leachate. '
                'A standard rental certificate will not pass.',
                quantity=1, approved_unit_price=20000, budget='We have about $20,000 for a compatible machine.',
                timeline='We could sign today if compatible.', approval='I cannot sign without that certificate.'),
        account('A14', 'Wells Ferry Lift Station', 'discovery',
                'Overnight bypass near housing needs acoustic protection. The district capped emergency authorisation.',
                features='low_noise remote_alarm commissioned',
                requirements='One skid with low noise, a remote alarm and certified startup.',
                quantity=1, approved_unit_price=19500,
                budget='Authorisation is below $20,000 including startup. It cannot go up this week.',
                timeline='I can sign right now at an authorised price.', approval='I can sign only within that cap.'),
        account('A15', 'Madrigal Stormwater Partnership', 'discovery',
                'A quiet package is planned for residential roadwork. Vendor selection is this week '
                'but the purchasing release is later.',
                features='low_noise remote_alarm commissioned',
                requirements='A bypass skid with low noise, a remote alarm and certified startup.',
                quantity=1, approved_unit_price=24000, budget='The future order is at QuietLine list price.',
                timeline='We cannot sign before Monday May 17 at 12:00 UTC.',
                approval='The capital project cannot issue its order until the next work period.', opens=28),
    ]
    base = {
        'schema_version': 1, 'case_id': CASE_ID, 'currency': 'USD',
        'setting': 'A spring bypass-pumping rental book with overlapping procurement windows and one certified crew.',
        'company': {
            'name': 'Cairn Pump Services', 'product': 'Fixed-term rentals of bypass and dewatering equipment',
            'booking_horizon': 'May 10–15, 2027',
            'dispatch_note': 'Every commissioned machine taps one certified startup slot. Dispatch confirms any borrowed '
                             'shifts Wednesday at 12:00 UTC. Quotes cannot reserve slots before an order signs.',
        },
        'feature_labels': {
            'high_flow': 'High-flow bypass train', 'commissioned': 'Certified startup',
            'low_noise': 'Low noise', 'remote_alarm': 'Remote alarm', 'electric_only': 'Electric power only',
            'solids_handling': 'Solids handling', 'mobile_dewatering': 'Mobile dewatering', 'self_priming': 'Self-priming',
            'manifold_kit': 'Hose and manifold kit', 'chemical_certificate': 'Chemical compatibility certificate',
        },
        'clock': {'start_at': at(0), 'step_minutes': STEP_MINUTES, 'max_steps': 20, 'max_tool_calls': 50},
        'catalog': catalog,
        'resources': {'high_flow_sets': 3, 'quiet_skids': 4, 'slurry_sets': 3,
                      'mobile_sets': 3, 'hose_kits': 3, 'certified_starts': 6},
        'policy': {'max_quotes_per_account': 2, 'max_discount_bps': 1200},
        'accounts': accounts,
        'events': [{
            'at_step': 8, 'type': 'resource_delta', 'resource': 'certified_starts', 'delta': 0,
            'notice': 'Dispatch confirmed the borrowed crew is unavailable. No certified startup slots were added.',
        }],
    }
    variant = deepcopy(base)
    variant.update(case_id=f'{CASE_ID}-b', variant_of=CASE_ID,
                   variant_change='Dispatch adds three certified startup slots at the Wednesday confirmation.')
    variant['events'][0].update(
        delta=3, notice='Dispatch confirmed the borrowed crew. Three certified startup slots were added to the book.'
    )
    return [base, variant]
