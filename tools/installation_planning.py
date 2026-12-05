"""Build a paired, 20-account planning problem with scheduled staffing updates."""

from datetime import datetime, timedelta

if __package__:
    from .build_harder_tasks import replay_oracle
else:
    from build_harder_tasks import replay_oracle

from simulator import solve  # noqa: E402


# The signing intervals are expressed in steps of the existing six-hour sales clock.
PROSPECTS = (
    ('Prairie Crest Clinics', 'Healthcare', ('sso', 'audit_log'), 2, 1820000, 8, 13,
     'The two clinic openings need one rollout. IT confirmed SSO and an audit log for both sites. '
     'The team can sign from Wednesday 12:00 UTC through Thursday 18:00 UTC.'),
    ('Sandhill Community Bank', 'Banking', ('sso', 'data_residency'), 1, 1550000, 10, 15,
     'The regional bank can approve a pilot after its vendor-risk committee meets.'),
    ('Flint Orchard Dental', 'Healthcare', ('sso', 'audit_log'), 1, 893000, 3, 10,
     'The partners are buying for one dental practice and need audit history for insurer reviews. '
     'They can sign from Tuesday 06:00 UTC through Thursday 00:00 UTC.'),
    ('Red Wagon Packaging', 'Manufacturing', ('kiosk', 'offline_mode'), 2, 1248000, 9, 16,
     'Two plants want a common setup before peak season. Unreliable factory Wi-Fi came up in the demo.'),
    ('Cottonwood Staffing', 'Staffing', ('sso',), 2, 1288000, 11, 19,
     'IT requires single sign-on for both branches, and payroll has to approve the launch plan.'),
    ('Cedar Trail Food Bank', 'Nonprofit', ('scheduling', 'mobile'), 2, 696000, 3, 11,
     'The director needs one mobile scheduling rollout for two warehouses. Under the grant, '
     'the director can sign from Tuesday 06:00 UTC through Thursday 06:00 UTC.'),
    ('Arrow Fork Mutual', 'Insurance', ('sso', 'data_residency'), 1, 1600000, 28, 31,
     'The insurer is planning next month. The broker warned that committee approval could slip.'),
    ('Elk Meadow Transit', 'Public transit', ('fedramp', 'sso'), 3, 2800000, 0, 19,
     'Public procurement asked for a current federal authorization before it will discuss a contract.'),
)


def timestamp(clock, step):
    start = datetime.fromisoformat(clock['start_at'].replace('Z', '+00:00'))
    return (start + timedelta(minutes=step * clock['step_minutes'])).strftime('%Y-%m-%dT%H:%M:%SZ')


def prospect(account_id, terms, clock):
    name, segment, features, quantity, spend, earliest, latest, notes = terms
    start, close = timestamp(clock, earliest), timestamp(clock, latest)
    return {
        'account_id': account_id,
        'public': {'name': name, 'segment': segment, 'stage': 'discovery', 'notes': notes,
                   'history': ['2027-06-18: The buying team reviewed the rollout outline.']},
        'buyer': {
            'must_have_features': list(features), 'quantity': quantity, 'max_total_cents': spend,
            'earliest_sign_at': start, 'latest_sign_at': close,
            'disclosures': {
                'requirements': 'We need ' + ', '.join(f.replace('_', ' ') for f in features) + '.',
                'quantity': f'We are buying for {quantity} site(s) on one order.',
                'budget': f'Finance approved up to ${spend / 100:,.0f} for this rollout.',
                'timeline': f'We can sign between {start} and {close}.',
                'approval': 'The buying team can sign during its approval window.',
            },
        },
    }


def installation_book(scenario, *, lost_release):
    scenario['case_id'] = 'installation-planning-01-b' if lost_release else 'installation-planning-01'
    if lost_release:
        scenario['variant_of'] = 'installation-planning-01'
        scenario['variant_change'] = 'An emergency reassignment cuts Wednesday’s release from three slots to one.'
    scenario['setting'] = ('Twenty Great Plains accounts share a field implementation team. Buyer windows overlap, '
                           'several installations need two or more slots, and released availability can change.')
    scenario['company']['note'] = (
        'Four implementation slots are confirmed on Monday. The scheduler expects to release three more Wednesday '
        'after confirming field coverage. Count only confirmed availability when quoting. Six kiosk units are on hand, '
        'with four due Thursday. Every Frontline site uses two kiosks.'
    )
    clock = scenario['clock']
    clinics = next(account for account in scenario['accounts'] if account['account_id'] == 'A02')
    clinics['public']['notes'] = (
        'Three rural clinics around North Platte need to go live together. IT has completed its security review '
        'and asked about SSO. Finance has funded the list-price proposal for all three clinics. '
        'The committee still needs to approve it.'
    )
    scenario['accounts'] += [prospect(f'A{index:02d}', terms, clock)
                             for index, terms in enumerate(PROSPECTS, 13)]
    released = 1 if lost_release else 3
    notice = ('Services: an emergency reassignment leaves one new slot available. Two planned openings move to next month.'
              if lost_release else 'Services: field coverage is confirmed. Three more implementation slots are available.')
    scenario['events'].append({'at_step': 8, 'type': 'resource_delta', 'resource': 'implementation_slots',
                               'delta': released, 'notice': notice})

    profit = solve(scenario)
    revenue = solve(scenario, objective='revenue')
    replay_oracle(scenario, profit)
    replay_oracle(scenario, revenue)
    return scenario, {'gross_profit_cents': profit['gross_profit_cents'],
                      'best_revenue_cents': revenue['booked_revenue_cents'], 'orders': profit['orders']}
