# European AI Governance & Compliance Assistant

[**Explore the Streamlit demo**](https://ai-governance-compliance.streamlit.app/) · English and Spanish

A bilingual portfolio demo showing how an AI governance assessment connects recorded facts, evidence, findings and proposed actions. Explore fixed fictional cases through precomputed, traceable reports.

## Why this project exists

When a team reviews an AI system, a policy may describe what should happen while the available evidence says little about what actually happened. For example, a training policy alone cannot show who completed the training.

I designed the review workflow around three questions: What did the team report? What evidence supports each finding? What still needs to be checked?

## Explore the public demo

1. Choose **Explore test cases** in the English interface. Search 18 fictional cases or filter by module — AI Act consultation, AI literacy, chatbots and agents, internal policies, or AI transparency.
2. Select **Review inputs** to inspect the fixed facts, then **View demonstration result** to open the corresponding report. Follow the links between requirements, evidence, findings and actions.
3. Switch languages or download the report as JSON. The text follows the selected language while identifiers, references and machine-readable codes stay stable.

The architecture screen illustrates the wider workflow. The public app accepts no uploads, runs no assessment rules and makes no live legal assessment.

## Architecture

Each public case ships with one precomputed report. The two applications run independently, with no runtime connection between them.

| Stage | Public demo · in this repository | Private engine · context only |
| --- | --- | --- |
| Input | Read-only [case and report pairs](streamlit_demo/data/) | Typed case input and a versioned local catalogue |
| Processing | [Pydantic reader](streamlit_demo/demo_data.py) checks record structure and internal references | Local source retrieval, deterministic module rules and result validation |
| Interface | [Streamlit viewer](streamlit_demo/app.py) opens an existing report | CLI and private Streamlit interface invoke the Python engine |
| Output | [Localised JSON](streamlit_demo/report_locale.py) for the selected example | Computed results with rule and source references, exportable as JSON |

### Engineering decisions

- **Typed contracts.** Pydantic defines the data expected at each boundary. In the viewer, a mismatched case and report or an unknown reference fails validation before display.
- **Separate interfaces and engine.** The private engine can run independently of Streamlit. The public viewer needs only the presentation records, so anyone can explore the reports without credentials or access to the engine.
- **Explicit retrieval and rules.** The engine matches catalogue entries by article, subject, module and source. Deterministic rules make the basis for a result traceable. This workflow uses no semantic search, generative RAG or LLM inference.
- **Reference checks.** The engine checks results against the case and catalogue version, evidence against recorded facts or artefacts, and citations against source records. These checks catch inconsistent links.
- **Missing information.** A recorded statement and independent evidence carry different weight. A requirement can remain *Unverified* when the available information is insufficient.

## Run locally

From the repository root with Python 3.13 on macOS or Linux, run

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run streamlit_demo/app.py
```

## Test the public demo

The [public tests](tests/) open every case in both languages and compare the downloaded JSON with the expected report. They also cover search, module filters, navigation, artwork integrity and preservation of report structure across translations.

Stop Streamlit with Ctrl+C, then run

```sh
.venv/bin/python -m pip install -r requirements-ci-py313.txt
.venv/bin/python -m pip check
.venv/bin/python -I -m pytest -q
```

These tests verify the viewer and its data. They do not exercise the private engine or validate legal conclusions.

## Scope and limitations

The synthetic catalogue used for demonstration contains no verified legal excerpts. Its references illustrate the workflow and cannot support legal conclusions. This portfolio demo is not intended for production use, legal advice, audits or compliance certification.

## Author

**Bea Lamiquiz · B Chill** — [Portfolio](https://bchill.net/portfolio/) · [GitHub](https://github.com/beatriangu)

I designed and developed the project, including the separation of the assessment workflow from the bilingual public viewer. The [project page](https://bchill.net/portfolio/ai-act/) provides additional context.

Illustrations generated with ChatGPT for B Chill.
