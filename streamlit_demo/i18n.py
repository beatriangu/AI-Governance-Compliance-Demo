"""Interface localisation. Evaluation data and regulatory documents stay unchanged."""

from pathlib import Path

import streamlit as st

def read_catalog(name: str) -> dict[str, str]:
    return dict(line.split("\t", 1) for line in Path(__file__).with_name(name).read_text(
        encoding="utf-8").splitlines() if line)


EN = read_catalog("en.tsv")
CONTENT_EN = read_catalog("content-en.tsv")


def language() -> str:
    return st.session_state.get("locale", "es")


def tr(message: str, **values: object) -> str:
    template = EN.get(message, message) if language() == "en" else message
    return template.format(**values) if values else template
