# Phase 5 local build and submission status

The final refinement is implemented in `site/dist`, also packaged by `streamlit_visual.py`. The older `streamlit_app.py` is a separate interface. For the dashboard shown in the team's old demo, deploy **streamlit_visual.py**.

## Reproduce the new checks

From the repository root:

```sh
node --test site/tests/phase5.test.mjs
python phase5/independent_check.py
python -m http.server 18502 --directory site/dist
```

Open http://localhost:18502/ for the static dashboard. To check the Streamlit deployment adapter:

```sh
python -m pip install -r requirements.txt
streamlit run streamlit_visual.py
```

The browser-check script documents its requirements and command line. Original visual-pipeline checks remain in visual_dashboard/README.md. Generated canonical data stay local; source archives and prepared evidence bundles are unchanged.

## New behavior

- Detail view starts with two main charts. Context and coverage charts open on demand. Labels and chart typography are larger.
- Review scope defaults to the exact selected neighborhood, room type and bedroom group (at most one qualifying priority). The same-room/bedroom LA comparison and all-market ranking remain explicit options.
- Scope affects candidates for every priority chart, status count, selector, rank and CSV. It does not alter the inclusive same-date LA peer benchmark.
- CSV exports the displayed top N priorities and records the analysis scope and selected settings.
- Saved views capture all filters, evidence thresholds, scope, direction, display limit and active tab. Browser storage is attempted with exception handling. A blocked/full browser retains views for the session; JSON export/import provides portable persistence.
- Import validates every setting and merges atomically. Duplicate names replace existing names case-insensitively; other saved views are retained. Up to 20 views are supported. The app recomputes results from current evidence rather than saving old chart values.

## Evidence and draft submission

- `agents/pricing-review-agent.md`: actual PORTS instructions.
- `phase5/action-list.md`: feedback and assignment actions.
- `phase5/agent-review.md`: actual accepted and modified recommendations.
- `site/tests/phase5.test.mjs`: new regression tests.
- `phase5/independent_check.py` and `phase5/reports/independent_check.json`: independent raw-data numerical checks.
- `phase5/browser_check.py` and reports: local browser checks; these are not a claim about the final public deployment.
- `phase5/response-letter.md`: submission draft, pending final live verification, new video link and team-confirmed contributions.
- `phase5/demo-script.md`: proposed 5–8 minute recording route.

## Current release and remaining submission step

PR #2 is merged. Application release df398facd4e846d5627b5d24941693d2927a22d8 is deployed at https://dso576project-final1.streamlit.app/. All 8 actual hosted check groups passed, including served JavaScript matching local source; see reports/live_check.json. Historical contributions are supported by original commit links. The team records/uploads a new 5–8 minute demo, inserts its viewable URL, and submits one response-letter.pdf by December 4, 2026 at 11 p.m. Pacific. Keep all three links reachable through finals week.

Do not use historical reports as proof of current live behavior. The Sites deployment mentioned in Phase 3 documents is a separate host and is not republished by a GitHub push.
