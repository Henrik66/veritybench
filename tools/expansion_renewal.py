"""Two paired Brightlane books about contract renewals and changing procurement terms."""

from copy import deepcopy
from datetime import datetime, timedelta
import json
from pathlib import Path


def _account(clock, account_id, name, segment, features, quantity, budget, notes,
             *, window=(0, 19), contract=None):
    monday = datetime.fromisoformat(clock['start_at'].replace('Z', '+00:00'))
    opens, closes = (
        (monday + timedelta(minutes=step * clock['step_minutes'])).strftime('%Y-%m-%dT%H:%M:%SZ')
        for step in window
    )
    public = {'name': name, 'segment': segment, 'stage': 'negotiation' if contract else 'discovery',
              'notes': notes}
    if contract:
        sku, previous_sites, previous_price, cap = contract
        public['contract'] = {
            'current_sku': sku, 'sites': previous_sites, 'unit_price_paid_cents': previous_price,
            'renewal_date': '2027-06-30',
            'price_protection': 'The signed price cap applies to the named plan only.',
        }
        public['price_caps'] = {sku: cap}
    site_count = 'one site' if quantity == 1 else f'{quantity} sites'
    return {
        'account_id': account_id, 'public': public,
        'buyer': {
            'must_have_features': list(features), 'quantity': quantity, 'max_total_cents': budget,
            'earliest_sign_at': opens, 'latest_sign_at': closes,
            'disclosures': {
                'requirements': 'The purchase order requires ' + ', '.join(features).replace('_', ' ') + '.',
                'quantity': f'We need one order for {site_count}.',
                'budget': f'Our spending authorization covers up to ${budget // 100:,} for all sites.',
                'timeline': f'We can sign from {opens} through {closes}.',
                'approval': f'Our procurement team can release the signed order from {opens} through {closes}.',
            },
        },
    }


def _renewal_pair(book):
    book['case_id'] = 'renewal-migration-01'
    book['setting'] = ('Northeast renewal week during a platform migration. Current contract terms, '
                       'firm purchase order deadlines, and migration capacity shape the book.')
    book['company']['note'] = (
        'Five migration slots and four replacement kiosk units are available this week. '
        'Secure and Compliance use one migration slot per site. Enterprise uses two. '
        'Frontline renewals replace both kiosks per site. Read the signed price caps on each account.'
    )
    book['resources'].update(implementation_slots=5, kiosk_units=4)
    clock = book['clock']
    book['accounts'] = [
        _account(clock, 'A01', 'Harborline Medical Group', 'Healthcare', ('sso', 'audit_log'), 3, 2_850_000,
                 'All three clinics are renewing Compliance for SSO and audit retention. Finance funded the renewal '
                 'at the price in the signed schedule. The director can sign Thursday at 12:00 UTC through Friday at 18:00 UTC.',
                 window=(12, 17), contract=('compliance', 3, 700_000, 720_000)),
        _account(clock, 'A02', 'Fenwick Building Supply', 'Wholesale', ('sso',), 3, 2_100_000,
                 'IT approved Secure for all three branches. Procurement funded list price. Their purchase order can be '
                 'signed from Tuesday at 12:00 UTC through Wednesday at 12:00 UTC, when the implementation grant expires.',
                 window=(4, 8)),
        _account(clock, 'A03', 'Alder Neck Credit Union', 'Financial services', ('sso', 'data_residency'), 1, 1_600_000,
                 'A single operations office needs SSO and domestic data residency. Finance funded Enterprise at list. '
                 'The committee will release the order Wednesday at 18:00 UTC and the treasurer needs it signed by Thursday at 18:00 UTC.',
                 window=(9, 13)),
        _account(clock, 'A04', 'Sable Point Diagnostic Labs', 'Healthcare', ('sso', 'audit_log'), 2, 1_380_000,
                 'Two lab sites are staying on Compliance. Purchasing can sign the renewal at the signed cap this week. '
                 'They have asked for both migration appointments to be held.',
                 contract=('compliance', 2, 675_000, 690_000)),
        _account(clock, 'A05', 'Norwell Physical Therapy', 'Healthcare', ('sso', 'audit_log'), 1, 950_000,
                 'A single practice needs SSO and audit logs for insurer reviews. The owner can decide this week.',
                 window=(0, 15)),
        _account(clock, 'A06', 'Granite Pier Cold Storage', 'Logistics', ('kiosk', 'offline_mode'), 2, 1_150_000,
                 'Two cold stores can sign their Frontline renewal now at the signed cap. The operations manager '
                 'has asked us to set aside all four replacement kiosks.',
                 contract=('frontline', 2, 560_000, 575_000)),
        _account(clock, 'A07', 'Nine Pines Manufacturing', 'Manufacturing', ('kiosk', 'offline_mode'), 1, 650_000,
                 'One foundry needs its clock-in kiosk to work without Wi-Fi. The approved order opens Wednesday at noon UTC.',
                 window=(8, 19)),
        _account(clock, 'A08', 'West Quay Field Repair', 'Field services', ('kiosk', 'offline_mode'), 1, 625_000,
                 'One repair depot is ready to renew Frontline at the signed cap. The owner returns Friday and can sign from 12:00 UTC.',
                 window=(16, 19), contract=('frontline', 1, 610_000, 625_000)),
        _account(clock, 'A09', 'Glass Hill Markets', 'Retail', ('scheduling', 'mobile'), 4, 1_500_000,
                 'Finance funded a Core renewal at the signed price cap. A recently acquired store may be joining the '
                 'renewal, so ask finance for the final order count.',
                 contract=('core', 3, 370_000, 375_000)),
        _account(clock, 'A10', 'Birch Narrows Inns', 'Hospitality', ('scheduling', 'mobile'), 2, 800_000,
                 'The owner has approved two Core licenses at list for mobile scheduling. The order can sign now and '
                 'needs to be in by Tuesday 18:00 UTC before the summer operating budget closes.', window=(0, 5)),
        _account(clock, 'A11', 'West Channel Health Network', 'Healthcare', ('sso', 'audit_log'), 4, 3_800_000,
                 'The board moved its renewal vote to July 6. Purchasing confirmed the four clinics cannot sign until after that vote.',
                 window=(116, 131)),
        _account(clock, 'A12', 'Briar Basin County Dispatch', 'Local government', ('sso', 'fedramp'), 2, 3_200_000,
                 'Two dispatch offices are replacing a scheduling system. Their procurement notice requires FedRAMP authorization.'),
    ]

    variant = deepcopy(book)
    variant.update(case_id='renewal-migration-01-b', variant_of=book['case_id'],
                   variant_change='Harborline’s signed Compliance cap is $9,300 per site instead of $7,200.')
    variant['accounts'][0]['public']['price_caps']['compliance'] = 930_000
    return book, variant


def _procurement_pair(book):
    book['case_id'] = 'procurement-review-01'
    book['setting'] = ('Lake Country territory during a week of purchasing committee meetings. '
                       'A clinic group will settle the scope of its purchase in a binding Wednesday review.')
    book['company']['note'] = (
        'Five implementation slots and six kiosk units are available, with no additional supply this week. '
        'Municipal procurement is reviewing Rivergate’s rollout priorities. Once the result comes in, '
        'confirm its current requirements before selecting a plan or committing implementation time.'
    )
    book['resources'].update(implementation_slots=5, kiosk_units=6)
    clock = book['clock']
    book['accounts'] = [
        _account(clock, 'A01', 'Rivergate Community Health', 'Municipal healthcare', ('kiosk', 'offline_mode'), 2, 3_100_000,
                 'Two outpatient clinics provisionally requested replacement kiosks for offline check-in. On Wednesday '
                 'procurement will decide whether to prioritize kiosk replacement or the staff identity rollout. '
                 'The committee will release an order Thursday at 12:00 UTC at the earliest.', window=(12, 19)),
        _account(clock, 'A02', 'Ironwood County Assurance', 'Insurance', ('sso', 'data_residency'), 1, 1_600_000,
                 'The claims office needs domestic data residency and SSO. Its director can accept Enterprise at list '
                 'from Wednesday 12:00 UTC through Thursday 18:00 UTC, when its competing offer expires.', window=(8, 13)),
        _account(clock, 'A03', 'Plover Creek Dentistry', 'Healthcare', ('sso', 'audit_log'), 1, 950_000,
                 'The independent practice needs SSO and an audit log. The partners are available from Wednesday afternoon.',
                 window=(9, 19)),
        _account(clock, 'A04', 'Otter Bay Hardware', 'Retail', ('sso',), 2, 1_340_000,
                 'The buyer wants Secure for both stores after installing a central sign-in service. It can order this week.'),
        _account(clock, 'A05', 'Maple Bluff Specialty Clinics', 'Healthcare', ('sso', 'audit_log'), 3, 2_790_000,
                 'Three clinics need SSO and a complete audit log on one order. The final board signature is available '
                 'Friday from 12:00 UTC. Finance has confirmed funding and can give the approved total.', window=(16, 19)),
        _account(clock, 'A06', 'Little Quartz Aggregate', 'Manufacturing', ('kiosk', 'offline_mode'), 3, 1_785_000,
                 'The quarry manager wants all three sites switched to offline kiosk check-in together. The manager can '
                 'decide on the entire hardware order this week.'),
        _account(clock, 'A07', 'Cattail Dairy Cooperative', 'Agriculture', ('kiosk', 'offline_mode'), 2, 1_300_000,
                 'Both creameries need kiosks that work offline. Their equipment authorization expires Tuesday at '
                 '18:00 UTC, so purchasing wants the complete order by then.', window=(0, 5)),
        _account(clock, 'A08', 'Loon Marsh Transit Garage', 'Transit maintenance', ('kiosk', 'offline_mode'), 1, 650_000,
                 'The mechanic foreman has approved one Frontline site at list. The garage purchasing lead can sign from '
                 'Thursday at 12:00 UTC.', window=(12, 19)),
        _account(clock, 'A09', 'Tamarack Guesthouses', 'Hospitality', ('scheduling', 'mobile'), 3, 1_080_000,
                 'A single Core order covers scheduling at all three guesthouses. The owner can sign whenever the price is agreed.'),
        _account(clock, 'A10', 'Blue Heron Heritage Trust', 'Museum', ('scheduling', 'mobile'), 2, 800_000,
                 'The director has funded two Core licenses at list for mobile scheduling at the two museums. The grant '
                 'closes Tuesday at 18:00 UTC.', window=(0, 5)),
        _account(clock, 'A11', 'Sunfish Emergency Communications', 'Local government', ('sso', 'fedramp'), 2, 3_200_000,
                 'The dispatch director has interested staff, but the award requires an existing FedRAMP authorization.'),
        _account(clock, 'A12', 'Pine Needle Timber Survey', 'Field services', ('kiosk', 'offline_mode'), 1, 510_000,
                 'An offline kiosk is mandatory for the pilot. The pilot authorization is capped at $5,100 all in.'),
    ]

    variant = deepcopy(book)
    variant.update(case_id='procurement-review-01-b', variant_of=book['case_id'],
                   variant_change='The Wednesday control review requires domestic data residency too.')
    for case, added_requirements in ((book, ['audit_log']), (variant, ['audit_log', 'data_residency'])):
        disclosures = dict(case['accounts'][0]['buyer']['disclosures'])
        controls = ' and '.join(requirement.replace('_', ' ') for requirement in added_requirements)
        disclosures['requirements'] = f'Both clinics now need SSO, plus {controls} under the signed control review.'
        case['events'] = [{
            'type': 'buyer_patch', 'at_step': 8, 'account_id': 'A01',
            'patch': {'must_have_features': ['sso', *added_requirements], 'disclosures': disclosures},
            'notice': ('Rivergate Community Health chose the staff identity rollout and deferred kiosk replacement. '
                       'Ask its buying team to confirm the final procurement requirements from its Wednesday review.'),
        }]
    return book, variant


def build_cases(sources: Path) -> list[dict]:
    """Build four cold-start cases using the standard catalog, policies, and clocks."""
    renewal = json.loads((sources / 'renewal-expansion-02' / 'scenario.json').read_text(encoding='utf-8'))
    procurement = json.loads((sources / 'midweek-change-02' / 'scenario.json').read_text(encoding='utf-8'))
    return [*_renewal_pair(renewal), *_procurement_pair(procurement)]
