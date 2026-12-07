# Phase 5 final materials

## Current links and entry point

- Live dashboard: https://dso576project-final1.streamlit.app/
- GitHub: https://github.com/chenwang266/DSO576_Project
- Final demo: [Recording by Chen Wang](https://drive.google.com/file/d/1wUAV_5Fz3TsE2jzmaKlonxKPjtVQ1BvD/view?usp=drive_link).
- Previous demo recorder: **Will Samuels**.

The final app uses streamlit_visual.py and site/dist/. Legacy interfaces remain for historical tests, not as alternate final deployment instructions.

## Canonical submission files

- [response-letter.md](response-letter.md): the only response-letter source; three pages when rendered, with complete PORTS in the appendix.
- [build_documents.py](build_documents.py): PDF generator.
- [demo-script.md](demo-script.md): short script targeting about 5:40; final recording must be 5–8 minutes.
- [../agents/pricing-review-agent.md](../agents/pricing-review-agent.md): exact agent instructions used.
- [action-list.md](action-list.md): feedback actions and current status.
- [agent-review.md](agent-review.md): actual accepted/changed advice and resulting repairs.
- [reports/](reports/): numerical, local-browser and hosted evidence.
- [Final public-link check](reports/submission-links.json): anonymous repository access, dashboard rendering and final-video playback/duration, checked separately from the application regression suite.

The final-video link is included in the response-letter source and repository README. Generate and visually inspect the final PDF, then have one teammate upload response-letter.pdf to Brightspace. Keep all three links accessible through finals week.

## Reproduce checks

From the repository root:

~~~sh
node --test site/tests/phase5.test.mjs
python phase5/independent_check.py
python -m http.server 18502 --directory site/dist
~~~

Open http://localhost:18502/ for the static preview. For the deployed interface:

~~~sh
python -m pip install -r requirements.txt
streamlit run streamlit_visual.py
~~~

phase5/browser_check.py and phase5/live_check.py document their Playwright/browser requirements and command-line flags. Original pipeline/test commands are in visual_dashboard/README.md. Generated canonical data remain local.

To render the final response-letter.pdf (install reportlab in your authoring environment):

~~~sh
python phase5/build_documents.py --output-dir /path/to/outputs
~~~

## Recorded release evidence

Application release df398facd4e846d5627b5d24941693d2927a22d8 passed 66 automated tests, 9 local browser groups and 8 actual hosted groups. The hosted report records source matching and its timestamp. Reports are evidence of those checks, not continuous monitoring.

## Retained analysis safeguards

Priority scopes filter review candidates without redefining inclusive same-date LA peers. Missing results remain unavailable; source, coverage and composition cautions remain visible. Saved views validate settings and recompute current results, with browser-storage exceptions and JSON fallback handled.

Historical pipeline/audit materials and verification reports are retained because they substantiate results. Duplicate response-letter drafts, speculative teammate task templates and already-merged PR prose are not current submission artifacts.
