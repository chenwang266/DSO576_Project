# Los Angeles Airbnb Pricing Review

DSO 576 final project. The dashboard helps a marketplace strategy manager choose Los Angeles neighborhood, room-type and bedroom segments for human pricing review.

## Final submission links

- **Live dashboard:** https://dso576project-final1.streamlit.app/
- **Team repository:** https://github.com/chenwang266/DSO576_Project
- **Final demo:** [Watch the final recording by Chen Wang](https://drive.google.com/file/d/1wUAV_5Fz3TsE2jzmaKlonxKPjtVQ1BvD/view?usp=drive_link). The previous demo was recorded by **Will Samuels**.

The deployed entry point is **streamlit_visual.py**. The application uses the frontend and prepared evidence in site/dist/. The earlier Sites prototype and standalone streamlit_app.py are not the final submission route.

## Start here

- [Final three-page response-letter source](phase5/response-letter.md), including all three submission links and the complete PORTS appendix.
- [Short recording script](phase5/demo-script.md) — target about 5:40; the required video length is 5–8 minutes.
- [Actual PORTS agent instructions](agents/pricing-review-agent.md).
- [Feedback action list](phase5/action-list.md) and [agent findings and decisions](phase5/agent-review.md).
- [Verification reports and screenshots](phase5/reports).
- [Deployment settings](DEPLOYMENT.md) and [reproduction guide](phase5/README.md).

## Run locally

~~~sh
python -m pip install -r requirements.txt
streamlit run streamlit_visual.py
~~~

For a static frontend preview, run python -m http.server 18502 --directory site/dist and open http://localhost:18502/.

## Evidence and interpretation

Two supplied Inside Airbnb LA snapshots (March 16 and June 15, 2026) support advertised-price comparisons and repeated-gap review. Inclusive LA peers use the same date, room type, bedroom group and shared filters. The app does not estimate optimal prices, bookings, occupancy, revenue, demand or causal effects. Price coverage, bedroom composition and source cautions remain visible.

The recorded application release passed 66 automated tests, 9 local browser groups and 8 hosted groups, including served-script/source matching. Scope and timestamps are in [the verification summary](phase5/reports/verification-summary.json) and [live report](phase5/reports/live_check.json). These are recorded checks, not a guarantee of future uptime.

## Previous demo — historical reference only

[Phase 3 demo, recorded by Will Samuels](https://drive.google.com/file/d/1_y--C8Kjcek-AQx0iDLNzHG5sSXjwh9I/view?usp=sharing). This is not the new final-demo link.
