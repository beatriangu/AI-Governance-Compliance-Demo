"""Reviewed whole-text translations for the fixed public records."""

import json
from pathlib import Path
from typing import Literal

from streamlit_demo.demo_data import CaseInput, Evaluation

Locale = Literal["es", "en"]
TEXT = json.loads(Path(__file__).with_name("report-translations.json").read_text(encoding="utf-8"))

# Keep identifiers, references, dates and machine-readable enum values stable.
TECHNICAL_FIELDS = frozenset({
    "schema_version", "case_id", "id", "input_ref", "evidence_ids", "obligation_ids",
    "finding_ids", "notice_artifact_id", "evaluation_date", "kind", "status",
    "applicability", "enforceability", "legal_status", "module", "modules", "authorisation",
    "activity_records", "annex_i_safety_product", "annex_iii_use", "approved", "artistic_context",
    "attendance", "autonomous_actions", "biometric_or_emotion", "channel", "content_medium",
    "decisive_source_available", "delivery", "direct_interaction", "editorial_responsibility",
    "escalates_to_human", "human_approval", "human_editorial_review", "human_oversight",
    "implemented", "incident_reported", "interactive_component", "learning_evidence",
    "manipulated", "marketed_before_august_2026", "material_available", "phase", "photorealistic",
    "potential_deepfake", "profiling", "public_interest_text", "purpose_type", "real_world_testing",
    "subject_kind", "supplies_under_own_name", "synthetic_origin", "technical_marking",
    "third_party_api", "third_party_conformity", "uses_under_authority", "visible_disclosure",
})


def localise(value, locale: Locale, field: str = ""):
    if isinstance(value, dict):
        return {key: localise(item, locale, key) for key, item in value.items()}
    if isinstance(value, list):
        return [localise(item, locale, field) for item in value]
    if isinstance(value, str) and field not in TECHNICAL_FIELDS:
        return TEXT[value][locale]
    return value


def case_payload(case: CaseInput, locale: Locale) -> dict:
    return localise(case.model_dump(mode="json"), locale)


def report_payload(report: Evaluation, locale: Locale) -> dict:
    return {"language": locale, **localise(report.model_dump(mode="json"), locale)}
