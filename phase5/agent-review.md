# Pricing Review QA Agent — actual use

The team used the exact PORTS instructions at agents/pricing-review-agent.md for a read-only review of the actual frontend and Streamlit adapter. Baseline: 674c02d3a2a8f51b5a31ba83dd28859428912295.

| Finding/advice | Evidence | Team response |
| --- | --- | --- |
| Global priorities create a selector-expectation conflict. | renderShortlist ranked full rows and explicitly said detail selectors did not limit the list. This was intentional scope, not evidence of wrong price recalculation. | Added selected/comparable/market scopes. |
| Scope candidates before ranking and use one population for plots, counts, inspection and exports. | Partial filtering would leave outputs describing different populations. | Accepted; priorityCandidates supplies related outputs. Inclusive LA peers remain unchanged. |
| Visible export includes too many rows. | Chart sliced top N; export downloaded full ranked. | Accepted and fixed: visible top N plus scope metadata. |
| Guard storage and retain portable view files. | Embedded-frame policies can restrict browser storage. | Accepted: guarded localStorage, session fallback, validated JSON import/export. |
| Preserve inline-adapter compatibility. | Adapter inlines analysis.js and strips its exact import. | Accepted: helpers remain in analysis.js. |
| Fold supporting detail charts behind an expander. | Four context plots initially competed with main results. | Accepted: two main charts initially; context/coverage on demand. |
| Prefer comparable-group default for a useful multi-segment ranking. | Actual UX recommendation after considering all three scopes. | Modified: exact Selected segment responds to every selector; UI states up to one priority and retains broader modes. |

The default-scope decision is the real modified-advice example. No numerical results were forced to differ.

Fresh evidence: root 5 tests, visual 55 tests and Node 6 tests passed; 36 parity cases with 42,303 comparisons passed; 9 local browser groups including the actual iframe passed. See reports/site-parity.json and reports/browser_check.json.

The independent raw-data audit directly parsed both archives without project calculation imports: 2,233 segments, 53,604 comparisons and zero mismatches for the all-stay/source bundle, plus three persistence examples. It does not claim independent coverage of all 12 filtered bundles.

Further repairs from actual checks: explicit UTF-8 reading fixes Windows GBK decoding; restore-success messages are guarded against failure/stale requests; old-bundle content is not presented as newly loaded results. Reports contain actual outcomes rather than conclusions inferred from historical records.

Final matching-deployment verification is separately recorded in reports/live_check.json: 8 hosted groups passed, with served app/analysis source matching the local release. The team evaluated the advice and remains responsible for the outcome.
