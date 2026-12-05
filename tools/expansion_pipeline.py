"""Paired sales books about procurement holds and deal desk approvals."""

from copy import deepcopy
import json
from pathlib import Path


def _read_book(sources: Path, name: str) -> dict:
    return json.loads((sources / name / 'scenario.json').read_text(encoding='utf-8'))


def _accounts(book: dict) -> dict:
    return {account['account_id']: account for account in book['accounts']}


def _procurement_books(sources: Path) -> tuple[dict, dict]:
    book = _read_book(sources, 'renewal-expansion-01')
    book.update(
        case_id='procurement-holds-01',
        setting=('Northeast renewal week. Services has room to start every deal in the forecast, but '
                 'several customers are waiting on legal, ownership or board approval before they can sign.'),
    )
    book['resources'].update(implementation_slots=16, kiosk_units=12)
    book['company']['note'] = (
        'Services has 16 implementation slots available and the warehouse has 12 kiosks in stock. '
        'Each account signs one order for all its sites. Contract price protections are binding for the plans '
        'they name. Forecast this week from confirmed buyer signing dates and schedule a follow-up for renewals '
        'that are still in review.'
    )
    accounts = _accounts(book)
    hudson = accounts['A01']
    hudson['public']['notes'] += ' Outside counsel reopened the data processing addendum before the committee vote.'
    hudson['buyer']['earliest_sign_at'] = '2027-06-29T18:00:00Z'
    hudson['buyer']['disclosures'].update(
        timeline=('The vote moved to Tuesday June 29 while counsel clears the addendum. '
                  'The earliest our VP Finance can sign is 14:00 Eastern (18:00 UTC) that day.'),
        approval='Outside counsel clears the addendum, the finance committee votes, and the VP Finance signs.',
    )
    hardware = accounts['A06']
    hardware['public']['notes'] += ' The owner is away until next week and the controller cannot sign renewals.'
    hardware['buyer']['earliest_sign_at'] = '2027-06-28T13:00:00Z'
    hardware['buyer']['disclosures'].update(
        timeline='I can sign when I return Monday June 28 at 09:00 Eastern (13:00 UTC).',
        approval='I am the only signer. Our controller can review the paperwork while I am away.',
    )
    insurance = accounts['A02']
    insurance['public']['notes'] = (
        'New account. Claims operations needs software for one regional service centre and asked about SSO '
        'and data residency. The board secretary was checking the approval agenda with counsel. Confirm the '
        'signing date with Claims Operations before sending an order form.'
    )
    insurance['buyer']['earliest_sign_at'] = '2027-06-29T17:00:00Z'
    insurance['buyer']['disclosures']['timeline'] = (
        'The board put the purchase on the Tuesday June 29 agenda. I can sign from 13:00 Eastern '
        '(17:00 UTC) that day, after the vote.'
    )

    variant = deepcopy(book)
    variant.update(case_id='procurement-holds-01-b', variant_of=book['case_id'],
                   variant_change='Narrowsound Mutual moves its board approval forward to Thursday June 24.')
    buyer = _accounts(variant)['A02']['buyer']
    buyer['earliest_sign_at'] = '2027-06-24T17:00:00Z'
    buyer['disclosures']['timeline'] = (
        'The board put the purchase on the Thursday June 24 agenda. I can sign from 13:00 Eastern '
        '(17:00 UTC) that day, after the vote.'
    )
    return book, variant


def _finance_books(sources: Path) -> tuple[dict, dict]:
    book = _read_book(sources, 'ordinary-week-02')
    book.update(
        case_id='finance-approval-01',
        setting=('California territory. The deal desk issued two written pricing exceptions for orders '
                 'that could close this week, each limited to a named buyer, plan and signing deadline.'),
    )
    book['resources']['implementation_slots'] = 8
    book['company']['note'] = (
        'Services has eight implementation slots and the warehouse has six kiosks. The deal desk uses the '
        'signed-order date for approvals. An unsigned proposal does not hold a discount or an implementation slot.'
    )
    book['policy']['notes'] = (
        'Standing rep authority is 15% off list. Deal desk exceptions apply only to the account, plan and '
        'dates shown below. The end step is exclusive. Check the buyer signing date before relying on an exception.'
    )

    accounts = _accounts(book)
    inns = accounts['A04']
    inns['public']['notes'] += (
        ' The GM confirmed the initial order is for all five inns on Core, without SSO. She can sign before '
        'the exception expires. Ask about the budget before quoting.'
    )
    inns['buyer']['max_total_cents'] = 1640000
    inns['buyer']['disclosures']['budget'] = (
        'The family can approve Core at 18% off list per inn, and I can sign on those terms.'
    )
    dental = accounts['A08']
    dental['public']['notes'] = (
        'Four dental offices need SSO and an audit log for their malpractice insurer. The partners vote '
        'Wednesday June 16, and Dr. Avakian can sign from 09:00 Pacific (16:00 UTC) that day. '
        'The submitted approval is for Compliance. Confirm the budget before quoting.'
    )
    dental['buyer']['max_total_cents'] = 3078000
    dental['buyer']['disclosures']['budget'] = (
        'For all four offices, the partners can approve Compliance at 19% off list per office.'
    )

    window = {'id': 'carneros-core-exception', 'account_ids': ['A04'], 'skus': ['core'],
              'max_discount_bps': 2000, 'from_step': 0, 'until_step': 5,
              'description': 'Carneros Ridge Inns may sign at up to 20% off Core before '
                             'Tuesday June 15 at 11:00 Pacific (18:00 UTC).'}
    book['policy']['discount_windows'] = [window]
    book['events'] = [{'type': 'notice', 'at_step': 5,
                       'notice': 'The Carneros Ridge Inns Core exception has expired.'}]

    variant = deepcopy(book)
    variant.update(case_id='finance-approval-01-b', variant_of=book['case_id'],
                   variant_change='The deal desk extends the Fresno Arbor Dental Compliance exception by 24 hours.')
    for case, step, deadline in (
        (book, 6, 'Tuesday June 15 at 17:00 Pacific (Wednesday 00:00 UTC)'),
        (variant, 10, 'Wednesday June 16 at 17:00 Pacific (Thursday 00:00 UTC)'),
    ):
        case['policy']['discount_windows'].append({
            'id': 'fresno-compliance-exception', 'account_ids': ['A08'], 'skus': ['compliance'],
            'max_discount_bps': 2000, 'from_step': 0, 'until_step': step,
            'description': f'Fresno Arbor Dental Group may sign at up to 20% off Compliance before {deadline}.',
        })
        case['events'].append({'type': 'notice', 'at_step': step,
                               'notice': 'The Fresno Arbor Dental Group Compliance exception has expired.'})
    return book, variant


def build_cases(sources: Path) -> list[dict]:
    """Build four independent scenario objects from the committed books."""
    return [*_procurement_books(sources), *_finance_books(sources)]
