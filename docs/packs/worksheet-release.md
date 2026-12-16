# Worksheet review and release

## Current decision

Hold all 12 routes. The public GitHub Pages build serves the corrected HTML to existing visitors with `noindex,follow` and an embedded CSV download. It omits the canonical, Open Graph URL, structured page URLs and Markdown alternate for the held pages. It emits no standalone worksheet CSV or Markdown that could be indexed independently. The hub retains 22 direct checkouts. The pack sitemap still covers the hub and 22 existing guides.

The automatic GitHub Pages publish on merge only corrects that mirror. Keep this PR in review until independent QA has checked the exact head. Do not submit the mirror for indexing.

## Reproduce the two builds

From a clean checkout run the following commands. The review directory must be outside this repository and have no existing packs directory.

```sh
python3 scripts/build_packs_hub.py
git diff --exit-code -- packs
python3 -m pytest -q tests/test_packs_hub.py
review=$(mktemp -d)
python3 scripts/build_packs_hub.py --review-site "$review"
```

The offline build simulates all candidates including canonical URLs and discovery for QA. Keep it private. The publisher always builds a separate directory using only the reviewed `RELEASED` set in `scripts/pack_examples.py`. No command-line option selects additional routes. The current set is empty.

## Check the evidence

Each worksheet is fictional. The separate factory CSV is synthetic too. The measured evidence describes actual files and public offers. It cannot establish outcomes in the industries used in the exercises.

* Read the public Gumroad Product JSON-LD without signing in or starting checkout. Match the canonical, name, offer URL, USD price and availability. Keep a private JSON array of records with UTC `time`, requested `url`, HTTP `status`, product `name`, and the flattened offer fields `offer` (URL), `price`, `currency` and `availability`.
* Map each offer code to its authorized local factory ZIP in a separate private JSON object. Run `python3 scripts/inspect_pack_samples.py "$archives" "$listings" > "$review/profiles.json"` and compare against `scripts/pack_profiles.json`. Review changes in dates, archive contents, setup and public prices before refreshing the snapshot. Do not commit paths, private files or additional paid rows. Only the original three synthetic sample rows per pack appear in the guides.
* Verify all expected columns by evaluating the spreadsheet formulas. Check both downloads and copy controls, keyboard focus, narrow displays, checkout attribution and the displayed JSON. Confirm the numeric evidence is useful to buyers. A parser count includes exercise values and identifiers and cannot establish real-world data coverage.
* Run the deployed read-only audit and query overlap check against the built pages. Copy all earlier registered comparison HTML from the current host into the review root first, and include existing pack guides. Missing comparisons make the result incomplete. Check editorial suitability separately, including whether the product evidence meets the real-data rule for this page type. Hold any unresolved route.

## Activation by the authorized owner

1. Recheck the latest main, open jobs, host restrictions, exclusions, batch age, indexing fraction, recent-page limit and kill switch. December 22, 2026 is the earliest normal estimate from the December 16 snapshot. A date grants no approval.
2. Use a reviewed release change to set the exact cumulative slug list in `RELEASED` and update the empty-set regression expectation to lock that list. Build the proposed subset with `stage_listingrail(Path(site), RELEASED)` from `scripts.build_packs_hub` in a fresh private site directory. Recheck the actual subset and all earlier comparisons. Get independent QA for the exact release head. Any changed content or selection needs fresh review.
3. Only when authorized, register the newly eligible paths with the normal static path process, using that reviewed site root and release PR URL. Registration changes engine state and can auto-approve passing paths. Confirm every selected route is covered by approval and none is excluded. Stop on any partial or stale approval. Obtain the separate ship decision and verify the reviewed tree matches the merged revision.
4. Use a clean checkout of the authorized merge. Inspect `python3 scripts/deploy_packs_to_listingrail.py --dry-run` and compare the remote originals, root discovery text and sitemap contents. Stop on unexplained drift. The publisher stages a fresh copy, syncs without deletion and updates the root pack sitemap separately. Only the authorized publisher may use apply mode on the normal Listingrail host. Never sync the checkout or QA directory directly.
5. Check GET and HEAD without redirects, exact HTML, Markdown, CSS, JS and CSV bytes, one self-canonical, indexing headers, robots, working fragments and checkouts, hub and unique sitemap entries. Verify excluded routes remain absent. Confirm the normal engine readback before claiming a launch. A withdrawal needs the host's normal exclusion process because this publisher leaves unrelated remote files in place.
