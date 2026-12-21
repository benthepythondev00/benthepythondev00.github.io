# B2B enrichment coverage review

Start with this ZIP. It supersedes the older setup instructions, estimates and workflow.
The older archive is retained for reference. Leave its schedule disabled.

1. Import review_workflow.json into n8n. Run it manually without credentials.
2. Open Flag material changes and compare both items with expected.csv. Partner list 1 starts at 400 accounts, rises to 480 (+20%), stays flat, then falls to 360 (-25%).
   The flat reading produces no alert. These are relative changes between consecutive readings.
3. For a larger test, replace Sample observations with a CSV reader returning one item per row
   from observations.csv. All 1000 observations are synthetic. Expect 500 flags.
4. Map your own authorized export to the same headers. Keep id stable across revisions,
   entity_name descriptive, complete_accounts positive and numeric, unit consistent (accounts) and
   captured_at an ISO timestamp with time zone. Convert amounts to the same unit first.
   A single observation has no comparison. Conflicting readings at one time stop the run.
5. The threshold is inclusive. Edit minimumPercent in Flag material changes to change it.
   Use the same account cohort and require both a domain and an industry for each complete row.

No live feeds, downloads from third parties, scheduling or spreadsheet writes are configured.
Use review_queue.csv as a worksheet or import it into Notion. Group by status and filter for
unreviewed changes. Record the source revision, reviewer and decision before taking action.
For the optional time estimate, import time_budget.csv with formulas enabled. Replace B2 to B5
with measured inputs. For 120 reviews, 5 minutes saved each, $30/hour and $50 costs, B6 is $250.
