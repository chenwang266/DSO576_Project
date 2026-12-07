# Phase 5 Response Letter

DSO 576 | Los Angeles Airbnb Pricing Review

## Submission links and decision

- **GitHub repository:** [https://github.com/chenwang266/DSO576_Project](https://github.com/chenwang266/DSO576_Project)
- **Live dashboard:** [https://dso576project-final1.streamlit.app/](https://dso576project-final1.streamlit.app/)
- **Final demo video:** [https://drive.google.com/file/d/1wUAV_5Fz3TsE2jzmaKlonxKPjtVQ1BvD/view?usp=drive_link](https://drive.google.com/file/d/1wUAV_5Fz3TsE2jzmaKlonxKPjtVQ1BvD/view?usp=drive_link)

An Airbnb marketplace strategy manager uses same-date LA peer comparisons and repeated price gaps to select segments for human pricing review. For example, Manhattan Beach / Entire home / 3 bedrooms shows premiums of 138.8% in March and 121.6% in June. Its repeated gap warrants investigation alongside coverage and composition cautions. These are advertised prices and repeated cross-sections, not optimal-price, occupancy, revenue or causal estimates.

## Feedback response

The instructor's complete comment was positive and asked to see the promised full version. The following items are the teammate's complete summary of our old demo commitments. All three are implemented.

1. **Readable graphs:** the initial detail view now has two main charts, larger labels and expandable context/coverage. Broader rankings initially show at most five priorities. Critical cautions remain visible.
2. **Responsive Review Priorities:** the default applies the exact selected neighborhood, room and bedrooms. Explicit comparable-group and all-market modes preserve broader rankings. Scope applies consistently to counts, plots, ranks and exports; the inclusive same-date LA peer definition is unchanged. The visible-shortlist CSV now exports the displayed top N rather than all ranked rows.
3. **Saved segment views:** name, save, restore and delete all analysis settings. Guarded browser storage has a session fallback; validated JSON export/import supports later reuse and rejects invalid files without replacing valid views.

Verify these changes on the live app, in site/dist/, and in [the local and hosted reports](https://github.com/chenwang266/DSO576_Project/tree/main/phase5/reports). For priorities, switch between Hollywood / Entire home / 1 bedroom and Manhattan Beach / Entire home / 3 bedrooms; inspect the selected evidence and explicit broader scopes.

## Agent use and verification

We used the **Pricing Review QA Agent** ([agents/pricing-review-agent.md](https://github.com/chenwang266/DSO576_Project/blob/main/agents/pricing-review-agent.md)) to review the dashboard code. Its full PORTS instructions appear in the appendix.

**Accepted:** The agent found that "Export visible shortlist" downloaded every ranked segment, not only those shown. **Before:** the file contained all ranked rows. **After:** it contains only the displayed top N.

**Changed:** The agent suggested showing comparable segments by default. We instead show the exact selected segment, so the list responds to neighborhood, room type and bedrooms. Broader views remain available. The trade-off is that the default shows at most one priority.

[The review record](https://github.com/chenwang266/DSO576_Project/blob/main/phase5/agent-review.md) lists all findings and decisions. The team reviewed the advice and remains responsible for the outcome.

<!-- PAGEBREAK -->

Verification: **66 tests passed** (5 root Python, 55 visual pipeline, 6 frontend), plus **9 local browser groups and 8 hosted groups**. Python/frontend parity covered 36 cases and 42,303 comparisons. A separate script recalculated results directly from the original CSV files without calling the project calculation functions: 2,233 segments and 53,604 checks matched for the unfiltered bundle, plus three persistence examples; it does not independently cover the other 11 filtered bundles.

Checks also found and repaired Windows UTF-8 loading, stale/failed restore messages and the CSV mismatch. Browser tests cover empty results, invalid imports, restricted storage, mobile layout and actual Streamlit iframe use. Hosted scripts matched [the application release](https://github.com/chenwang266/DSO576_Project/commit/df398facd4e846d5627b5d24941693d2927a22d8) on December 4 at 10:25 p.m. Pacific; no JavaScript page errors were captured. Detailed methods and outcomes stay in GitHub.

## Individual contributions across the project

Project contributions and supporting repository records are summarized below.

| Person | Project contribution | Verifiable record |
| --- | --- | --- |
| Chen Wang | Team repository/project foundation, pricing dashboard, Streamlit integration and recording of the new final demo. | [Team/project setup](https://github.com/chenwang266/DSO576_Project/commit/5d7adb0ac74b9c7c3bb819cdaf57ac22665310c8), [pricing app](https://github.com/chenwang266/DSO576_Project/commit/e4369a4d6905d64fc070ca4d09bc5b5e6a17c30e), [visual adapter](https://github.com/chenwang266/DSO576_Project/commit/d38aa30108d0377e8589f6b32ba177ec8a1b0b3e), [final demo](https://drive.google.com/file/d/1wUAV_5Fz3TsE2jzmaKlonxKPjtVQ1BvD/view?usp=drive_link). |
| Vincent Liang | Led original website and visual dashboard development, including charts, analysis checks and deployment handoff. | [Original website](https://github.com/chenwang266/DSO576_Project/commit/72e912a63dea3c375aaa13e7fd98106b718705b9), [visual dashboard and workflow](https://github.com/chenwang266/DSO576_Project/commit/7065756a1a71fe97d7954f36623050abe1463506). |
| Will Samuels | Canonical-data pipeline, pricing/history analysis, Streamlit review dashboard and recording of the previous demo. | [Original implementation](https://github.com/chenwang266/DSO576_Project/commit/cd5a7eae20c472dbe117f2628ae190431094cac6), [previous demo](https://drive.google.com/file/d/1_y--C8Kjcek-AQx0iDLNzHG5sSXjwh9I/view?usp=sharing). |
| Riley Lyu | Dashboard chart, review-priority and saved-view refinements; PORTS workflow, fixes, integration, testing and deployment. | [Implementation PR #2](https://github.com/chenwang266/DSO576_Project/pull/2), [verification PR #3](https://github.com/chenwang266/DSO576_Project/pull/3), fresh reports. |
| Christos Georgaklis | Original reproducible cleaning script/notebook and validation report. | [Cleaning artifacts](https://github.com/chenwang266/DSO576_Project/commit/85c3e9d2d7e1c56f566d0e5136b99a22e8209c22): scripts/clean_listings.py, cleaning.ipynb and validation report. |

AI assistance and team decisions are documented in the linked commits and agent records.

## Submission

One teammate submits this response-letter.pdf to Brightspace. The linked repository, public dashboard and final demonstration provide the supporting materials. Keep all three links accessible through finals week.


<!-- PAGEBREAK -->

## Appendix: actual PORTS instructions used

The following reproduces the used instructions with compact formatting; the full original remains at the linked repository path.

**Purpose:** Help an LA Airbnb marketplace strategy manager select defensible segments for human pricing review. Check the Phase 3 commitments: readable graphs, segment-responsive Review Priorities, and saved segment views. Find correctness and usability failures beyond the recorded demo.

**Outputs:** Return exact input selections, observed and expected results, source file/line or reproducible test evidence, and a proposed repair. Distinguish verified defects, intended behavior that confuses users, and suggestions. Provide a regression case for meaningful findings. Record recommendations and the team's acceptance or correction in phase5/agent-review.md.

**Rules:** Read the current code and supplied original data; do not invent results. Independently recalculate disputed medians, coverage, premiums and rankings rather than using only a function's own output as its oracle. Preserve inclusive same-date LA peers, null evidence, Studio/Unknown separation, source cautions, and repeated-cross-section limits. Identical segment results can be correct; never force differences. Scope priority candidates before ranking and exporting. Validate stored/imported settings and handle unavailable browser storage. Do not claim local tests are live deployment checks. Do not fabricate instructor feedback, user contributions, test outcomes, or suggestions. Do not push or deploy as part of this agent task.

**Tools:** Read-only source inspection, terminal, Python, Node.js and browser automation when available. You may run meaningful local tests and independent calculations. Coordinate source edits with the lead agent; this review task itself is read-only.

**Sources:** Instructor feedback provided by the team: "this is pretty cool! I look forward to see the full version with the parts that you said you will work on." Teammate's complete feedback summary: make graphs easier to read and less overwhelming; make Review Priorities respond to the segment; save segment views for later. Phase_5_Project_Instruction_Due_Dec4.pdf supplied by the user (two pages). site/dist/{app.js,analysis.js,index.html,style.css,assets/}; streamlit_visual.py. visual_dashboard/src/, visual_dashboard/tests/, data/raw/ and BUILD_SPEC.md. Existing tests and newly recorded Phase 5 evidence. Historical reports are context only, not current verification.
