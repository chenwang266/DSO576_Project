# Visual frontend for the final Streamlit dashboard

**Live app:** https://dso576project-final1.streamlit.app/

The buildless HTML/CSS/JavaScript frontend is in dist/. The repository-root streamlit_visual.py embeds this exact frontend and its local assets into the final Streamlit app.

From the repository root, a static preview is available with:

~~~sh
python -m http.server 18502 --directory site/dist
~~~

Open http://localhost:18502/. The twelve evidence bundles contain aggregate segment evidence, not raw listing/host records. The browser applies evidence gates and the selected priority scope to those prepared metrics.

Saved views capture settings, not cached prices. Browser storage is used when available; validated JSON export/import supports later reuse and restricted storage contexts. Shared server-side storage is not required.

See [deployment settings](../DEPLOYMENT.md), [Phase 5 checks](../phase5/README.md), and [the canonical analysis pipeline](../visual_dashboard/README.md). The earlier Sites prototype is historical and is not the final submission URL.
