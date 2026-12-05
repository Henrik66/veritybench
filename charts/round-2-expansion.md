# Ten additional VerityBench cases

These five pairs start from the CRM and catalog with 20 clock steps and 50 tool calls. Each variant changes one business fact. The other accounts, products, and rules stay the same within its pair.

| Pair | What the seller must decide | Base profit ceiling | Variant profit ceiling |
| --- | --- | ---: | ---: |
| `renewal-migration-01` | Close a grant-funded order before it expires or reserve three slots for a renewal. The variant raises the renewal's visible contract cap. | $43,850 | $47,750 |
| `procurement-review-01` | Allocate the last two slots after a Wednesday scope review. In the variant, the buyer also requires domestic data residency. | $50,100 | $47,100 |
| `procurement-holds-01` | Find viable buyers when inventory is abundant. An earlier board vote lets one buyer sign before the book closes. | $33,540 | $42,540 |
| `finance-approval-01` | Allocate implementation slots around account-specific pricing approvals. Extending one approval by a day changes the best mix of orders. | $67,150 | $70,430 |
| `pump-rental-01` | Allocate certified startup shifts across 15 industrial rental customers. The variant adds three shifts on Wednesday and makes the large, low-margin order worth taking. | $85,950 | $93,450 |

The simulator replayed both the profit and revenue optima for all ten cases. Additional replays used seller-visible clues, closed deals, updated the CRM, and filed VP reports in 25–35 calls. Those replays reached the profit ceiling in eight cases. The equipment replays used conservative prices within what the buyers disclosed and reached 99.8% and 98.2% of the respective ceilings.

In the base equipment case, the highest-revenue plan earns $65,950 gross profit. The profit-optimal plan earns $85,950 by using the crew's time on other orders. In the buyer-shortage pair, increasing inventory leaves both optima unchanged.

Build the ten tasks with `python3 tools/build_expansion_tasks.py --output build/benchmark-expansion`. All ten are now in the 36-task main dataset `revenue-hackathon/seller-benchmark-v1@5`. The separate 10-task revision `revenue-hackathon/seller-benchmark-expansion-v1@1` also remains available.
