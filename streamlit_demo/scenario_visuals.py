"""Local concept photography and interim artwork, independent of the engine."""

from base64 import b64encode
from html import escape
from hashlib import sha256
import json
from pathlib import Path
import streamlit as st

from streamlit_demo.report_locale import case_payload
from streamlit_demo.display_text import display_text
from streamlit_demo.i18n import language, tr
from streamlit_demo.locale_es import label

SIMULATION = "Las ilustraciones representan casos ficticios con informes precalculados."


def svg_url(svg: bytes) -> str:
    return "data:image/svg+xml;base64," + b64encode(svg).decode("ascii")


ASSET_DIR = Path(__file__).with_name("assets")
ARTWORK_NOTICE = "Ilustración generada mediante IA. No constituye evidencia."


def artwork_markup(identity: str, *, decorative: bool = False) -> str | None:
    hero = identity == "cover"
    filename = "ai-act-asesor-y-auditor.png" if hero else f"{identity}.webp"
    if not hero and identity not in {
        "ALF-01", "CONS-01", "CHAT-01", "POL-01", "TRANS-01",
        *(f"TR{i:02}" for i in range(1, 14)),
    }:
        return None
    asset = ASSET_DIR / filename
    manifest_path = ASSET_DIR / "artwork.json"
    if ASSET_DIR.is_symlink() or asset.is_symlink() or manifest_path.is_symlink():
        return None
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        record = manifest.get(identity)
        if (not record or record.get("approved_for_distribution") is not True
                or record["file"] != filename or asset.stat().st_size > 2_000_000):
            return None
        payload = asset.read_bytes()
        if sha256(payload).hexdigest() != record["sha256"]:
            return None
        alt = "" if decorative else record["alt_en" if language() == "en" else "alt_es"]
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return None
    if hero:
        if not payload.startswith(b"\x89PNG\r\n\x1a\n"):
            return None
    elif payload[:4] != b"RIFF" or payload[8:12] != b"WEBP":
        return None
    mime = "png" if hero else "webp"
    style = "ai-hero-image" if hero else "scenario-image is-photo"
    return (f'<img class="{style}" src="data:image/{mime};base64,{b64encode(payload).decode("ascii")}" '
            f'alt="{escape(alt, quote=True)}" loading="{"eager" if hero else "lazy"}">')


def scenario_image(case_id: str, *, decorative: bool = False) -> None:
    if markup := artwork_markup(case_id, decorative=decorative):
        st.html(markup)
        if not decorative:
            st.caption(tr(ARTWORK_NOTICE))


def scenario_evidence(case) -> None:
    scenario_image(case.case_id)
    st.caption(tr(SIMULATION))
    with st.expander(tr("Evidencias y declaraciones del caso"), expanded=bool(case.artifacts)):
        if not case.artifacts:
            st.write(tr("El supuesto no incluye artefactos adjuntos."))
        for artifact in case.artifacts:
            with st.container(border=True, key=f"scenario-artifact-{artifact.id}", gap="small"):
                st.markdown("**" + escape(display_text(artifact.title)) + "**")
                st.text(display_text(artifact.excerpt))
                st.caption(display_text(artifact.locator))
        if case.facts:
            st.markdown(tr("**Hechos registrados en el supuesto**"))
        for fact in case.facts:
            st.text(display_text(fact.statement))

    with st.expander(tr("Datos evaluados en este caso")):
        details = case.details
        for attribute, caption in (
            ("deployment_context", "Contexto de despliegue"),
            ("policy_version", "Versión de la política"),
            ("commercial_claim", "Afirmación comercial"),
            ("first_exposure", "Primera exposición"),
        ):
            if value := getattr(details, attribute, None):
                st.caption(tr(caption))
                st.text(display_text(value))
        for attribute, caption in (
            ("channel", "Canal"), ("purpose_type", "Uso declarado"),
            ("synthetic_origin", "Origen sintético"), ("visible_disclosure", "Aviso visible"),
            ("technical_marking", "Marcado técnico"), ("material_available", "Material disponible"),
        ):
            if value := getattr(details, attribute, None):
                st.text(f"{tr(caption)} · {label(value)}")
        for attribute, caption in (("audience", "Destinatarios"), ("topics", "Temario")):
            if values := getattr(details, attribute, ()):
                st.text(f"{tr(caption)} · {', '.join(map(display_text, values))}")
        if permissions := getattr(details, "permissions", ()):
            st.markdown(tr("**Permisos declarados**"))
            for entry in permissions:
                status = tr({"allowed": "Permitido", "blocked": "Bloqueado"}.get(
                    entry.authorisation, label(entry.authorisation)
                ))
                st.text(f"{display_text(entry.action)} · {display_text(entry.resource)} · {status}")
        st.json(case_payload(case, language()), expanded=False)
