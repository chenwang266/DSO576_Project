# DRAFT — Phase 5 Response Letter

DSO 576 · Los Angeles Airbnb Pricing Review · December 4, 2026

Pending finalization: insert the new 5–8 minute demo video link after team recording. The application is deployed and the hosted checks below are complete.

## Submission links

- Team repository: [Final team repository](https://github.com/chenwang266/DSO576_Project)
- Final live app: [Los Angeles Pricing Review](https://dso576project-final1.streamlit.app/)
- New demo: PENDING TEAM RECORDING AND UPLOAD. The old Phase 3 video is not the final demo.

## User and decision value

The named user is an Airbnb marketplace strategy manager deciding which Los Angeles neighborhood × room type × bedroom segments deserve human pricing review. The app combines same-date advertised-price comparisons, repeated-snapshot patterns, evidence cautions and reusable views. Compared with manually comparing spreadsheets, it applies a consistent peer definition, evidence gates and repeated-gap ranking, and preserves the analysis settings for follow-up.

With all stay/source categories and minimum 20 valid prices, Hollywood / Entire home / 1 bedroom has a June median $160.87 against inclusive LA peer $180.66 (−10.9543%); March is also a discount (−3.7033%). Manhattan Beach / Entire home / 3 bedrooms has a June median $949.50 against its own peer $428.50 (+121.5869%); March is also a premium (+138.8320%). These are different bedroom groups: assess each against its own peers rather than treating raw medians as like-for-like.

A defensible decision is to prioritize human investigation of the persistent Manhattan Beach three-bedroom premium while checking coverage, source and composition cautions. Advertised prices do not establish optimal prices, bookings, occupancy, demand, revenue or causality. Two snapshots are repeated cross-sections, not matched-listing changes.

## Feedback and responses, in order

The complete instructor comment supplied was: "this is pretty cool! I look forward to see the full version with the parts that you said you will work on."

The three items below are the teammate's complete summary of the old demo commitments, not separately quoted instructor criticisms. We treated all as required refinements. See phase5/action-list.md.

### 1. Make graphs easier to read and less overwhelming

We enlarged chart/supporting labels, default to at most five displayed priorities in broader scopes, use compact ranked labels with full identity on hover, and place supporting context and broader patterns behind expandable sections. The initial segment view emphasizes a histogram and peer comparison; context and coverage remain available on demand, with critical cautions retained.

Verify site/dist/app.js and style.css, phase5/reports/browser_check.json and screenshots, and the final deployed app.

### 2. Make Review Priorities respond to the segment

The old list intentionally ranked all LA groups independently of detail selectors. The new default Selected segment scope applies neighborhood, room and bedrooms, giving up to one qualifying priority. Selected evidence remains visible if no persistent gap qualifies. Explicit broader modes retain same-room/bedroom groups across LA and all-market rankings.

One scoped candidate population feeds ranking, plots, counts, inspection and export. Candidate scope does not redefine the inclusive same-date LA peer benchmark. Shared stay/source filters and evidence thresholds apply throughout.

The agent also found a genuine mismatch: "Export visible shortlist" downloaded all ranked rows while the chart showed first N. The export now matches visible top N and includes scope/selected-filter metadata.

Verify priorityCandidates in analysis.js, renderShortlist/exportFile in app.js, site/tests/phase5.test.mjs, and live behavior. Switch Hollywood Entire home 1 bedroom to Manhattan Beach Entire home 3 bedrooms under Selected segment, then compare broader modes.

### 3. Save segment views for later

Users can name, save, restore and delete views. Views retain snapshot, neighborhood, room, bedrooms, stay/source, minimum count, coverage warning, direction, displayed count, active tab and scope. Matching names replace views.

Browser storage is used when available. Restrictions/full storage retain session use, with portable JSON export/import for later reuse. Views store settings rather than cached prices; restoration uses current evidence. Import validates format/version, allowed fields, catalog values, ranges, names and count before changing saved views. Invalid files preserve existing views.

Verify Save & restore views, analysis.js helpers, Node regressions, and browser checks including actual iframe.

## Agent used and advice evaluated

We added the Pricing Review QA Agent at agents/pricing-review-agent.md. It read the actual frontend/adapter, distinguished intentional global scope from the expectation conflict, found the export mismatch, and recommended meaningful scope/persistence/edge-case checks. See phase5/agent-review.md.

Accepted: consistent candidate scope for ranking, plots, counts, inspection and export; visible-top-N export; storage fallback and adapter-compatible helpers.

Modified: the agent preferred comparable-group default to retain a multi-segment ranking. We chose exact Selected segment for responsiveness to all three selectors, retaining explicit broader modes. The UI states up to one priority and preserves selected evidence when no rank qualifies. This was a real usability tradeoff, not a change to arithmetic.

The team evaluated the advice and remains responsible for the outcome.

### Exact PORTS instructions actually used

#### Purpose
Help an LA Airbnb marketplace strategy manager select defensible segments for human pricing review. Check the Phase 3 commitments: readable graphs, segment-responsive Review Priorities, and saved segment views. Find correctness and usability failures beyond the recorded demo.

#### Outputs
Return exact input selections, observed and expected results, source file/line or reproducible test evidence, and a proposed repair. Distinguish verified defects, intended behavior that confuses users, and suggestions. Provide a regression case for meaningful findings. Record recommendations and the team's acceptance or correction in phase5/agent-review.md.

#### Rules
Read the current code and supplied original data; do not invent results. Independently recalculate disputed medians, coverage, premiums and rankings rather than using only a function's own output as its oracle. Preserve inclusive same-date LA peers, null evidence, Studio/Unknown separation, source cautions, and repeated-cross-section limits. Identical segment results can be correct; never force differences. Scope priority candidates before ranking and exporting. Validate stored/imported settings and handle unavailable browser storage. Do not claim local tests are live deployment checks. Do not fabricate instructor feedback, user contributions, test outcomes, or suggestions. Do not push or deploy as part of this agent task.

#### Tools
Read-only source inspection, terminal, Python, Node.js and browser automation when available. You may run meaningful local tests and independent calculations. Coordinate source edits with the lead agent; this review task itself is read-only.

#### Sources
- Instructor feedback provided by the team: "this is pretty cool! I look forward to see the full version with the parts that you said you will work on."
- Teammate's complete feedback summary: make graphs easier to read and less overwhelming; make Review Priorities respond to the segment; save segment views for later.
- Phase_5_Project_Instruction_Due_Dec4.pdf supplied by the user (two pages).
- site/dist/{app.js,analysis.js,index.html,style.css,assets/}; streamlit_visual.py.
- visual_dashboard/src/, visual_dashboard/tests/, data/raw/ and BUILD_SPEC.md.
- Existing tests and newly recorded Phase 5 evidence. Historical reports are context only, not current verification.


## Fresh verification and repairs

| Check | Actual outcome and scope |
| --- | --- |
| Root Python tests | 5 passed; separate root interface. |
| Visual Python tests | 55 passed; pinned analysis environment. |
| Phase 5 Node tests | 6 passed; scopes, saved views, invalid inputs and limits. |
| Python/browser parity | 36 cases; 42,303 comparisons passed. reports/site-parity.json. |
| Independent raw audit | 2,233 segments; 53,604 comparisons; zero mismatches. Unfiltered bundle; three persistence examples. |
| Local browser checks | 9 groups passed, including actual Streamlit iframe. No JavaScript page errors. reports/browser_check.json. |
| Hosted verification | 8 groups passed; served scripts match release. reports/live_check.json. |

The 66 tests are distinct from parity comparisons/browser groups. The independent audit directly parsed both original gzip CSVs without project calculation imports, checking local and inclusive LA-peer counts, coverage, median and linear P25/P75 across dates. Scope: unfiltered bundle plus three persistence examples, not all 12 bundles. See phase5/independent_check.py and reports/independent_check.json.

Additional repairs: Windows GBK frontend decoding fixed with explicit UTF-8 in streamlit_visual.py; guarded restore-success messages after failure/stale requests; stale-bundle rendering prevented during loading. Browser checks verify top-five CSVs, saved views across restore/reload/import/export, restricted-storage fallback, empty results, mobile and iframe. Historical reports are not new verification.

## Deployment

The visual frontend is site/dist/, embedded by streamlit_visual.py. The separate streamlit_app.py is a different interface. The initial pre-change deployment was awakened for comparison. After the reviewed release merged, a fresh, unauthenticated browser verified the updated hosted application. The served app and analysis scripts matched local source, and the default view, three scopes, actual top-five CSV, saved-view JSON round trip, high-threshold empty result and reset all passed. A GitHub push does not republish separate Sites hosting.

Application release: [verified source revision](https://github.com/chenwang266/DSO576_Project/commit/df398facd4e846d5627b5d24941693d2927a22d8). Hosted checks: December 04, 2026 at 10:25:36 p.m. Pacific (UTC-8). All 8 groups passed; report: phase5/reports/live_check.json. Keep all three links reachable through finals week.

## Verifiable contributions across project history

These project-history contributions are supported by the linked original commits; they do not assign this week's AI-assisted integration to teammates speculatively.

| Teammate | Contribution | Evidence |
| --- | --- | --- |
| Chen Wang | Streamlit adapter for published visual frontend. | [commit d38aa30](https://github.com/chenwang266/DSO576_Project/commit/d38aa30) |
| Vincent Liang | Visual frontend and reproducible aggregate export/parity workflow. | [commit 7065756](https://github.com/chenwang266/DSO576_Project/commit/7065756) |
| Will Samuels | Canonical-data pricing/history backends and Streamlit review dashboard. | [commit cd5a7ea](https://github.com/chenwang266/DSO576_Project/commit/cd5a7ea) |
| Riley Lyu | Build specification and March–June audit candidate with tests/evidence; candidate is not described as current adopted implementation. | [commit a10cac8](https://github.com/chenwang266/DSO576_Project/commit/a10cac8) and [commit 4bdd0a3](https://github.com/chenwang266/DSO576_Project/commit/4bdd0a3) |
| Christos Georgaklis | Original cleaning/validation and independent price-status/coverage audit. | [commit 85c3e9d](https://github.com/chenwang266/DSO576_Project/commit/85c3e9d) and [commit c072243](https://github.com/chenwang266/DSO576_Project/commit/c072243) |

Phase 5 integration/documentation used Codex assistance. The team owns review, interpretation and submission.

## Submission

Insert the new video link, export and visually inspect the final response-letter.pdf. One teammate submits that PDF to Brightspace Hand In Work by December 4, 2026, 11 p.m. Pacific.
