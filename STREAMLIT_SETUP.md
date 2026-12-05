# Streamlit setup — final visual dashboard

Use these settings in Streamlit Community Cloud:

- Repository: chenwang266/DSO576_Project
- Branch: main
- Main file: streamlit_visual.py
- Runtime dependencies: repository-root requirements.txt
- Public URL: https://dso576project-final1.streamlit.app/

Include all of site/dist/ and its assets. The frontend, Plotly and prepared evidence are packaged locally; no separate web host or data server is required.

~~~sh
python -m pip install -r requirements.txt
streamlit run streamlit_visual.py
~~~

For acceptance checks, source matching and cache/storage behavior, use [DEPLOYMENT.md](DEPLOYMENT.md) and [phase5/README.md](phase5/README.md).

The older streamlit_app.py is retained for compatibility and historical tests. It is a different interface and is not the final app entry point.
