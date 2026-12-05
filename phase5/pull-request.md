The visual dashboard previously kept Review Priorities global when users changed the selected segment and could not save analysis views. Priorities now default to the exact selected segment, with explicit comparable-group and all-market scopes applied consistently to charts, counts, ranks and exports. Saved views validate and restore every setting, support browser persistence with a memory fallback, and can be exported/imported as JSON.

The initial detail view shows two main charts with supporting context on demand. This also fixes the visible-shortlist CSV exporting all rows and Windows UTF-8 failures in the Streamlit adapter. The inclusive LA peer definition and supplied datasets are preserved.

Validation:
- 66 passing automated tests: 5 root Python, 55 visual pipeline, 6 new frontend regression tests.
- 9 local browser check groups, including actual Streamlit iframe use, portable views, invalid inputs, download contents and 390px layout.
- 36 Python/frontend parity cases covering 42,303 segment comparisons.
- Independent original-CSV verification for all 2,233 default-bundle segments; 53,604 comparisons with no mismatches.
- PORTS instructions, actual accepted/modified advice and reproducible reports are in agents/ and phase5/.

Deploy the existing Streamlit app with streamlit_visual.py. The response-letter draft and 5–8 minute recording script are included; the team still needs to record the new demo and insert its viewable URL before final submission.
