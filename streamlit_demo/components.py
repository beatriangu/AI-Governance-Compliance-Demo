"""Reusable, local-only presentation components."""

from html import escape

import streamlit as st

from streamlit_demo.i18n import tr
from streamlit_demo.display_text import display_text

from streamlit_demo.demo_data import Evaluation, LegalStatus
from streamlit_demo.locale_es import label

ICONS = {
    LegalStatus.DEMONSTRATED: "✓", LegalStatus.UNVERIFIED: "?",
    LegalStatus.POSSIBLE_GAP: "!", LegalStatus.NOT_APPLICABLE: "—",
}


def status_badge(status: LegalStatus) -> None:
    st.html(f'<span class="ai-status ai-status-{status.value}">'
            f'<span aria-hidden="true">{ICONS[status]}</span> {escape(tr(status.label_es))}</span>')


def plain_list(lines) -> None:
    for line in lines:
        st.text(display_text(line))


def evidence_view(evaluation: Evaluation) -> None:
    evidence = evaluation.result.evidence
    if not evidence:
        st.write(tr("El expediente ficticio no aporta evidencias localizables."))
    for item in evidence:
        with st.container(border=True, key=f"evidence-card-{item.id}"):
            st.text(f"{item.id} · {label(item.status)}")
            st.text(display_text(item.description))
            if item.locator:
                st.text(tr("Localizador: {locator}", locator=display_text(item.locator)))


DEMO_NOTICE = "Resultados precalculados para casos ficticios. La demo no realiza evaluaciones jurídicas en tiempo real."

DEMO_CATALOG_NOTE = (
    "Catálogo sintético de demostración. No contiene fragmentos normativos verificados "
    "y esta evaluación no valida el cumplimiento jurídico."
)


def catalogue_reference() -> None:
    st.caption(tr("Fecha de referencia del catálogo sintético: {date}", date="13/12/2026"))
    st.caption(tr("Identifica la edición de prueba, no una fecha de vigencia normativa."))


def sources_view(evaluation: Evaluation) -> None:
    st.info(tr(DEMO_CATALOG_NOTE))
    catalogue_reference()
    st.caption(tr("El informe precalculado no incluye citas normativas verificadas."))


def breadcrumb(*parts: str) -> None:
    st.caption(" / ".join(parts))


def step_rail(steps: tuple[str, ...], current: int) -> None:
    items = []
    for index, name in enumerate(steps):
        marker = ' aria-current="step"' if index == current else (' class="ai-step-done"' if index < current else "")
        state = tr("Paso actual" if index == current else ("Completado" if index < current else "Pendiente de completar"))
        items.append(f'<li{marker}><span>{index + 1}</span> {escape(name)}<small>{escape(state)}</small></li>')
    title = escape(tr("Pasos de la evaluación"))
    st.html(f'<ol class="ai-step-rail" aria-label="{title}">' + "".join(items) + "</ol>")


def status_distribution(evaluation: Evaluation) -> None:
    from collections import Counter

    counts = Counter(item.legal_status for item in evaluation.result.obligations)
    if not counts:
        st.write(tr("El resultado no contiene obligaciones evaluadas."))
        return
    with st.container(key="result-statuses", horizontal=True, gap="small"):
        for status in LegalStatus:
            with st.container(border=True, width="content"):
                status_badge(status)
                count = counts[status]
                st.text(f"{count} {tr('obligación') if count == 1 else tr('obligaciones')}")
