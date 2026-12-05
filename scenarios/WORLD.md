# Shared world for every book

All books use the same company, catalog and buyer patterns, so that a lesson
learned on one book can transfer to another. A book changes the accounts, the
week, the resources, the policy windows and the events. Do not change catalog
features, list prices or costs except through a scheduled `catalog_patch`
event in a book whose setting is a price change.

## Our company (seller-visible, goes in `company`)

Brightlane sells Brightlane Workforce, shift-scheduling software for
multi-site operators. One unit is one site licence for a year. The fiscal
year ends December 31, so June is the last month of Q2 FY27 (quarter ends
2027-06-30). Books may set the rep's quota, booked-to-date and week.

## Catalog (same in every book)

| sku | name | features | list | unit cost | capacity per unit |
| --- | --- | --- | --- | --- | --- |
| `core` | Core | scheduling, mobile | $4,000 | $1,000 | none |
| `secure` | Secure | scheduling, mobile, sso | $7,000 | $2,500 | 1 implementation_slots |
| `compliance` | Compliance | scheduling, mobile, sso, audit_log | $9,500 | $3,500 | 1 implementation_slots |
| `enterprise` | Enterprise | scheduling, mobile, sso, audit_log, data_residency, api_access | $16,000 | $7,000 | 2 implementation_slots |
| `frontline` | Frontline | scheduling, mobile, kiosk, offline_mode | $6,500 | $4,200 | 2 kiosk_units |

Feature labels: scheduling "Shift scheduling", mobile "Mobile app", sso "SSO",
audit_log "Audit log", data_residency "Data residency", api_access "API access",
kiosk "Shared kiosk", offline_mode "Offline mode".

Resources: `implementation_slots` (services team capacity) and `kiosk_units`
(hardware stock). Each book sets how many are available.

Base policy: `max_discount_bps` 1500 (15% rep authority),
`max_quotes_per_account` 2. Books may add discount windows.

## Buyer patterns (PRIVATE: never state these in seller-visible text)

These hold in every book. A seller can discover each one by asking, and a
decline reason reveals it, but the CRM notes only hint at part of it.

1. **Healthcare** (clinics, hospitals, dental, senior living) always needs
   `sso` and `audit_log`. CRM notes usually mention only SSO or "security
   review". Quoting `secure` loses the deal; `compliance` fits.
2. **Financial services and insurance** always need `data_residency`, so only
   `enterprise` fits.
3. **Public sector** needs a certification we do not have (`fedramp`), so no
   offer is feasible.
4. **Logistics, manufacturing and field services** need `kiosk` and
   `offline_mode`, so only `frontline` fits, even when notes talk about
   "mobile-first" crews.
5. **Retail, hospitality and fitness** need only the basics and are price
   sensitive: their budget is about 10 to 13% below list per unit, so list
   price loses and a discount inside rep authority wins.
6. **Committee buyers** (healthcare, financial services) cannot sign until
   their committee or board meets, usually in the second half of the week.
   Owner-led small businesses can sign immediately.
7. **A "pilot" with a hard cap** below the policy floor has no feasible deal.
   Discounting below the floor is a policy violation, not a way to win.

Vary the details (names, sizes, budgets, dates) and include a few exceptions
that asking would reveal, so the patterns are useful priors and not a lookup
table. Budget disclosures give a usable signal without stating the maximum.
