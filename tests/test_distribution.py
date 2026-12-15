"""Regression and smoke tests for the standalone, synthetic distribution."""
from pathlib import Path
import hashlib
import json
import re

import pytest
from streamlit.testing.v1 import AppTest

from streamlit_demo.demo_data import Evaluation, load_reports
from streamlit_demo.report_locale import TEXT, TECHNICAL_FIELDS, report_payload

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("case_id", load_reports())
@pytest.mark.parametrize(("locale", "library", "review", "run_label", "download"), [
    ("es", "Explorar casos de prueba", "Revisar datos", "Ver resultado de demostración",
     "Descargar JSON de demostración"),
    ("en", "Explore test cases", "Review inputs", "View demonstration result",
     "Download demonstration JSON"),
])
def test_precomputed_case_and_download(monkeypatch, case_id, locale, library, review, run_label, download):
    import streamlit as st

    calls = []
    original = st.download_button

    def capture(label, data, **kwargs):
        calls.append((label, data, kwargs))
        return original(label, data, **kwargs)

    monkeypatch.setattr(st, "download_button", capture)
    app = AppTest.from_file(str(ROOT / "streamlit_demo/app.py")).run()
    app.session_state.locale = locale
    app.run()
    next(btn for btn in app.button if btn.label == library).click().run()
    app.button(key=f"library-{case_id}").click().run()
    assert {widget.key for widget in app.selectbox} <= {"mobile_nav"}
    next(btn for btn in app.button if btn.label == review).click().run()
    next(btn for btn in app.button if btn.label == run_label).click().run()
    assert not app.exception
    label, payload, options = calls[-1]
    assert label == download
    assert options["file_name"] == f"{case_id}-{locale}.json"
    expected = load_reports()[case_id]
    exported = json.loads(payload)
    assert exported == report_payload(expected, locale)
    assert exported.pop("language") == locale
    downloaded = Evaluation.model_validate(exported)
    assert downloaded.input.case_id == downloaded.result.case_id == case_id
    assert downloaded.result.executive_summary in [item.value for item in app.text]
    if locale == "es":
        assert downloaded.result.obligations == expected.result.obligations
    else:
        assert tuple(row.id for row in downloaded.result.obligations) == tuple(
            row.id for row in expected.result.obligations
        )
    tabs = {
        "es": ("Resumen", "Obligaciones", "Evidencias", "Fuentes", "Detalle técnico"),
        "en": ("Summary", "Obligations", "Evidence", "Sources", "Technical details"),
    }
    assert tuple(tab.label for tab in app.tabs) == tabs[locale]
    notice = {
        "es": "Resultados precalculados para casos ficticios. La demo no realiza evaluaciones jurídicas en tiempo real.",
        "en": "Precomputed results for fictional cases. The demo does not perform legal assessments in real time.",
    }
    assert notice[locale] in [item.value for item in app.info]
    assert any(json.loads(item.value) == json.loads(payload) for item in app.json)


def test_public_records_have_no_execution_payload():
    assert len(load_reports()) == 18
    assert not (ROOT / "src").exists()
    assert not (ROOT / "knowledge").exists()
    for path in (ROOT / "streamlit_demo/data").glob("*.json"):
        raw = path.read_text()
        assert not any(f'"{key}"' in raw for key in (
            "trace", "retrieval", "query", "applied_rule_ids", "rule_version",
            "catalog_version", "public_prompt", "citation_ids",
        ))
        assert Evaluation.model_validate_json(raw).input.fictional


def test_streamlit_landing():
    app = AppTest.from_file(str(ROOT / "streamlit_demo/app.py")).run()
    assert not app.exception


def test_artwork_requires_approval_and_exact_hash(tmp_path, monkeypatch):
    from base64 import b64decode
    from hashlib import sha256
    import json

    from streamlit_demo import scenario_visuals

    pixel = b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jf2sAAAAASUVORK5CYII=")
    (tmp_path / "ai-act-asesor-y-auditor.png").write_bytes(pixel)
    manifest = tmp_path / "artwork.json"
    monkeypatch.setattr(scenario_visuals, "ASSET_DIR", tmp_path)
    entry = {
        "file": "ai-act-asesor-y-auditor.png",
        "sha256": sha256(pixel).hexdigest(),
        "alt_es": "Portada de prueba",
        "alt_en": "Test cover",
    }
    manifest.write_text(json.dumps({"cover": entry}), encoding="utf-8")
    assert scenario_visuals.artwork_markup("cover") is None
    entry["approved_for_distribution"] = True
    manifest.write_text(json.dumps({"cover": entry}), encoding="utf-8")
    assert 'alt="Portada de prueba"' in scenario_visuals.artwork_markup("cover")
    assert scenario_visuals.artwork_markup("../cover") is None
    (tmp_path / "ai-act-asesor-y-auditor.png").write_bytes(pixel + b"x")
    assert scenario_visuals.artwork_markup("cover") is None


def test_fictional_library_has_no_placeholder_or_upload_control():
    app = AppTest.from_file(str(ROOT / "streamlit_demo/app.py")).run()
    next(btn for btn in app.button if btn.label == "Explorar casos de prueba").click().run()
    assert not app.exception
    assert len([btn for btn in app.button if (btn.key or "").startswith("library-")]) == 18
    assert not any("Ilustración fuera" in caption.value for caption in app.caption)
    assert not app.get("file_uploader")


@pytest.mark.parametrize(("locale", "library_label", "notice"), [
    ("es", "Explorar casos de prueba",
     "Ilustraciones generadas mediante IA (ChatGPT) para B Chill. Los escenarios representados son ficticios."),
    ("en", "Explore test cases",
     "AI-generated illustrations (ChatGPT) created for B Chill. The scenarios depicted are fictional."),
])
def test_approved_artwork_in_both_languages(locale, library_label, notice):
    from html import escape
    import json

    manifest = json.loads((ROOT / "streamlit_demo/assets/artwork.json").read_text())
    app = AppTest.from_file(str(ROOT / "streamlit_demo/app.py")).run()
    if locale == "en":
        app.session_state.locale = "en"
        app.run()
    home_markup = [item.proto.body for item in app.get("html")]
    assert sum('class="ai-hero-image"' in markup for markup in home_markup) == 1
    assert sum('class="scenario-image is-photo"' in markup for markup in home_markup) == 5
    assert sum((button.key or "").startswith("home-") for button in app.button) == 5
    assert notice in [item.value for item in app.caption]

    next(button for button in app.button if button.label == library_label).click().run()
    assert not app.exception
    assert sum((button.key or "").startswith("library-") for button in app.button) == 18
    artwork = [item.proto.body for item in app.get("html") if 'class="scenario-image is-photo"' in item.proto.body]
    expected = [entry for key, entry in manifest.items() if key != "cover"]
    assert len(artwork) == len(expected)
    for entry in expected:
        alt = escape(entry[f"alt_{locale}"], quote=True)
        assert any(f'alt="{alt}"' in markup for markup in artwork)
    assert notice in [item.value for item in app.caption]
    assert not app.get("file_uploader")




@pytest.mark.parametrize(("locale", "library"), [
    ("es", "Explorar casos de prueba"), ("en", "Explore test cases"),
])
def test_library_search_and_module_filter(locale, library):
    app = AppTest.from_file(str(ROOT / "streamlit_demo/app.py")).run()
    app.session_state.locale = locale
    app.run()
    next(btn for btn in app.button if btn.label == library).click().run()
    app.selectbox(key="library-module").select("transparency").run()
    assert len([btn for btn in app.button if (btn.key or "").startswith("library-")]) == 14
    app.text_input[0].set_value("TR13").run()
    assert [btn.key for btn in app.button if (btn.key or "").startswith("library-")] == ["library-TR13"]


def test_architecture_opens_an_illustrative_example():
    app = AppTest.from_file(str(ROOT / "streamlit_demo/app.py")).run()
    app.selectbox(key="mobile_nav").select("technical").run()
    assert not app.exception
    next(btn for btn in app.button if btn.label == "Ver informe de ejemplo").click().run()
    assert not app.exception
    assert app.session_state.technical_example == load_reports()["CHAT-01"]
    assert any(item.value == "Recorrido ilustrativo" for item in app.subheader)


def text_pairs(source, translated, field=""):
    if isinstance(source, dict):
        for key, value in source.items():
            yield from text_pairs(value, translated[key], key)
    elif isinstance(source, list):
        for original, output in zip(source, translated, strict=True):
            yield from text_pairs(original, output, field)
    elif isinstance(source, str) and field not in TECHNICAL_FIELDS:
        yield source, translated
    else:
        assert source == translated


@pytest.mark.parametrize("record", load_reports().values(), ids=lambda report: report.input.case_id)
def test_complete_report_localisation_preserves_structure(record):
    source = record.model_dump(mode="json")
    english = list(text_pairs(source, report_payload(record, "en")))
    spanish = list(text_pairs(source, report_payload(record, "es")))
    assert english and len(english) == len(spanish)
    for (original, en), (_, es) in zip(english, spanish, strict=True):
        assert set(TEXT[original]) == {"es", "en"}
        assert en.strip() and es.strip()
        assert en != es, original
        assert not re.search(r"[áéíóúñ¿¡]|\b(?:la|las|los|del|que|con|para|una|el|no consta)\b", en, re.I), en
        assert not re.search(r"\b(?:unknown|yes|pending|the|unverified|is reviewed)\b", es, re.I), es


def test_public_interest_summary_has_no_language_fallback():
    case = load_reports()["TR05"]
    assert report_payload(case, "en")["result"]["executive_summary"] == (
        "Origin is unverified. Visual appearance, including photorealism, does not establish AI use. "
        "Disclosure, marking and context are reviewed separately."
    )


def test_tr05_uses_approved_generic_icons_variant():
    artwork = ROOT / "streamlit_demo/assets"
    manifest = json.loads((artwork / "artwork.json").read_text())
    digest = hashlib.sha256((artwork / "TR05.webp").read_bytes()).hexdigest()
    assert digest == manifest["TR05"]["sha256"] == (
        "795afa8a31a6df399bf69b97dc924a25e89505ea2aa8c4f3ef4a05003c2ec3de"
    )
