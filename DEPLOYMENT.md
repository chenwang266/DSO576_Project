# Final dashboard deployment

**Public app:** https://dso576project-final1.streamlit.app/

| Setting | Final value |
| --- | --- |
| Repository | chenwang266/DSO576_Project |
| Branch | main |
| Main file | streamlit_visual.py |
| Dependencies | root requirements.txt |
| Required frontend | entire site/dist directory, including assets |
| Visitor access | public; no sign-in |
| Final demo | [Recording by Chen Wang](https://drive.google.com/file/d/1wUAV_5Fz3TsE2jzmaKlonxKPjtVQ1BvD/view?usp=drive_link) |

The Streamlit adapter bundles the actual HTML/CSS/JavaScript frontend, Plotly and the prepared aggregate evidence into its iframe. It does not need a separate Sites deployment, analysis server or database. A push to the configured GitHub branch is the normal source update route; check the live app after deployment rather than assuming a push succeeded.

## Local launch

~~~sh
python -m pip install -r requirements.txt
streamlit run streamlit_visual.py
~~~

The adapter reads frontend text as UTF-8 and fingerprints bundled assets for cache invalidation. Saved views use browser storage when available; restricted or full storage falls back to session memory plus portable JSON export/import. Visitor settings are not written to a shared server database.

## Verify a release

Open the app without signing in. Check the two main charts, all three priority scopes, two saved views and restoration, JSON export/import, a real top-five CSV download and an empty high-threshold result. Compare served app/analysis scripts with the repository source.

The repeatable hosted check is phase5/live_check.py (requires Playwright and a browser). Recorded results are in phase5/reports/live_check.json. See phase5/README.md for numerical and local checks.

Keep the repo, live app and final video accessible through finals week. The final demo URL is included in README.md and phase5/response-letter.md.

## Retained project history

The old Sites host was a separate historical deployment. The legacy streamlit_app.py/pricing_backend.py and their tests remain as project evidence; do not select that entry point for the final visual app.
