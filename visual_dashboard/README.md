# Visual dashboard analysis and local application

The final public dashboard is [the Streamlit visual app](https://dso576project-final1.streamlit.app/), served by repository-root streamlit_visual.py from ../site/dist. This folder contains the reproducible Python data preparation, verification and an additional local Streamlit analysis interface.

## Rebuild analysis and run its tests

From this folder, run:

~~~sh
uv sync --locked
uv run python scripts/canonical_clean.py --march ../data/raw/listings-2026-03-16.csv.gz --june ../data/raw/listings-2026-06-15.csv.gz --output-dir data/processed
uv run pytest -q
uv run streamlit run app.py
~~~

Raw snapshots tracked in the parent repository are read-only inputs. Generated canonical files stay local. The pinned analysis environment targets Python 3.11–3.13. See the [data dictionary](DATA_DICTIONARY.md), [analysis decisions](DECISIONS.md), and [audit resolutions](ISSUE_RESOLUTION.md).

## Refresh prepared frontend evidence

After regenerating canonical data:

~~~sh
uv run python scripts/export_site_data.py --output ../site/dist/assets
uv run python scripts/verify_site.py --site ../site --report ../phase5/reports/site-parity.json
~~~

The parity checker requires Node.js. Do not regenerate evidence merely for document edits.

The final frontend supports optional browser persistence of saved settings and portable JSON export/import. It requires no analysis server or visitor sign-in. The earlier Sites host and the separate root streamlit_app.py are retained only as historical context; [DEPLOYMENT.md](../DEPLOYMENT.md) identifies the final entry point.
