# European AI Governance & Compliance Assistant

**From regulation to evidence · De la norma a la evidencia**

A bilingual Streamlit portfolio demo by Bea Lamiquiz · B Chill. Explore five modules and 18 fictional cases with 19 illustrations created with ChatGPT for B Chill.

Select a case, review its fixed fictional inputs, and open the precomputed report. Each report shows its findings, evidence, limitations and relationships and can be downloaded as JSON. The architecture screen explains the assessment workflow conceptually.

The demo performs no live legal assessment, executes no evaluation rules and uses no LLM, external acquisition or professional legal catalogue. Its synthetic references are illustrative. The reports do not establish compliance or provide legal advice, an audit or certification.

## Run locally

Requires Python 3.13.

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run streamlit_demo/app.py
```

For tests, install `requirements-ci-py313.txt` and run `python -I -m pytest -q`. No credentials or secrets are needed.

For Streamlit Community Cloud, select `main`, `streamlit_demo/app.py`, and Python 3.13. Leave Secrets empty.

## Data

`streamlit_demo/data/` contains the public presentation records. One fixed input/report pair per case. The JSON download includes the selected language and localised report text. Structural keys, identifiers, references and machine-readable codes remain stable.
