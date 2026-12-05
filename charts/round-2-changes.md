# Round 2 benchmark changes

| Area | Previous run | Round 2 |
| --- | --- | --- |
| Starting information | Six practice deals in each of two feedback arms | Cold CRM and catalog. Practice is opt-in. |
| Economic objective | Valid booked revenue against the revenue oracle | Valid gross profit against the profit oracle. The catalog supplies unit costs. |
| Score | Revenue 60%, VP 15%, CRM 10%, speed, retention and policy 5% each | Profit 75%, partial VP report 15%, speed 10%. Ledger integrity, correct closed records, no outreach attempts after a buyer leaves, and policy compliance are gates. |
| VP report | An exact mismatch could zero the report component | A JSON schema and finish example, signed orders by quote ID, $1 monetary tolerance, and partial credit for report fields. Next steps can paraphrase the CRM. |
| Tool budget | The seller received a call count. Failure to finish could zero the run. | Every response carries remaining calls and clock steps. The five-call warning reserves one for finish. A missing report loses the report component. Authentic sales still earn credit when the gates pass. |
| Hard cases | One 12-account capacity book in the model sweep | A 20-account pair with overlapping buying windows and a Wednesday staffing update. The standard 50 calls and 20 clock steps still apply. |

The initial Round 2 dataset contained 26 books across 13 pairs. The main dataset now contains **36 books across 18 pairs**, including the [ten expansion tasks](round-2-expansion.md). Its four buyer-shortage tasks have ample supply and six to eight individually viable orders in a twelve-account CRM. Some buyers on the capacity books walk after one poor-fit quote, and others allow one revision.

On the 20-account installation pair, Wednesday releases either three additional slots or one after an emergency reassignment. The verifier's best achievable profits are **$62,970** and **$53,460**, respectively. A replay using seller-visible evidence reached both ceilings. It took the same actions before the notice, then adapted, using **42 calls** and **39 calls**. The remaining calls cover the report and any operational follow-up.

The original results in [findings.md](findings.md) retain the revenue rubric. The [offline rescore](round-1-rescored.md) applies the proposed strict CRM, retention and policy gates to those same decisions. It is a rubric check on the archived behavior. Round 2's live sample uses consequential CRM and retention gates to distinguish closed-account errors and continued outreach from ordinary buyer or pipeline uncertainty.
