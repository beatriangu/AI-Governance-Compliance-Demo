"""Executive report over the unchanged evaluation envelope."""

import streamlit as st

from streamlit_demo.i18n import language, tr
from streamlit_demo.report_locale import case_payload, report_payload
from streamlit_demo.display_text import display_text

from streamlit_demo.components import catalogue_reference, evidence_view, plain_list, sources_view, status_badge, status_distribution
from streamlit_demo.locale_es import label
from streamlit_demo.report_data import examined_counts


def summary_view(evaluation):
    report = evaluation.result
    st.subheader(tr("Resumen ejecutivo"))
    with st.container(border=True, key="result-summary"):
        st.text(display_text(report.executive_summary))
        st.caption(tr("Fecha de evaluación fijada en el caso ficticio: {date}", date=f"{report.evaluation_date:%d/%m/%Y}"))
        catalogue_reference()
        st.text(display_text(report.scope))
    examined, decided = examined_counts(evaluation)
    with st.container(horizontal=True, gap="large"):
        st.metric(tr("Requisitos examinados"), examined)
        st.metric(tr("Aplicabilidad determinada"), decided)
    st.markdown(tr("#### Obligaciones por estado"))
    status_distribution(evaluation)
    st.caption(tr("Consulta la justificación y las referencias de cada requisito en Obligaciones."))
    if report.roles:
        st.markdown(tr("#### Roles jurídicos"))
        plain_list(report.roles)
    if report.classification:
        st.markdown(tr("#### Clasificación y riesgo"))
        st.text(display_text(report.classification.legal_risk) if report.classification.legal_risk else tr("Clasificación jurídica sin determinar."))
        if report.classification.operational_risk:
            st.text(display_text(report.classification.operational_risk))
        st.text(display_text(report.classification.rationale))
    findings, actions = st.columns(2, gap="medium")
    with findings, st.container(border=True, key="result-card-findings"):
        st.markdown(tr("#### Hallazgos principales"))
        grouped = {}
        for item in report.findings:
            grouped.setdefault(item.obligation_ids, []).append(item)
        for refs, items in grouped.items():
            st.caption(", ".join(refs) if refs else tr("Contexto, controles y evidencias"))
            plain_list(item.summary for item in items)
    with actions, st.container(border=True, key="result-card-actions"):
        st.markdown(tr("#### Acciones prioritarias"))
        for item in report.actions:
            st.text(display_text(item.action))
            st.caption(tr("Responsable sugerido: {owner}", owner=display_text(item.suggested_owner)))
            st.text(tr("Evidencia de cierre: {evidence}", evidence=display_text(item.closure_evidence)))
            st.caption(tr("Criterio de aceptación: {criterion}", criterion=display_text(item.acceptance_criterion)))
    with st.expander(tr("Limitaciones")):
        plain_list(report.limitations)


def obligations_view(evaluation):
    report = evaluation.result
    evidence = {item.id: item for item in report.evidence}
    if not report.obligations:
        st.info(tr("El resultado no contiene requisitos examinados."))
    for item in report.obligations:
        with st.container(border=True, key=f"result-card-obligation-{item.id}"):
            st.text(display_text(item.title))
            status_badge(item.legal_status)
            st.text(display_text(item.subject))
            st.write(tr("Aplicabilidad"))
            st.text(label(item.applicability))
            st.write(tr("Exigibilidad concreta"))
            st.text(label(item.enforceability))
            st.text(display_text(item.rationale))
            with st.expander(tr("Calendario, evidencias y referencias")):
                st.caption(tr("Este requisito no tiene fuentes vinculadas."))
                if not item.evidence_ids:
                    st.caption(tr("Sin evidencias vinculadas a este requisito."))
                for ref in item.evidence_ids:
                    entry = evidence[ref]
                    st.text(f"{label(entry.status)} · {display_text(entry.description)}")


def pending_evidence(evaluation):
    report = evaluation.result
    dimensions = {item.obligation_id: item for item in getattr(report, "requirement_context", ())}
    return tuple(
        (item, details.evidence_needed if details else None)
        for item in report.obligations if item.applicability != "no"
        for details in (dimensions.get(item.id),)
        if (details.evidence_sufficiency == "insufficient" if details else not item.evidence_ids)
    )


def evidence_tab(evaluation):
    st.subheader(tr("Evidencias disponibles"))
    evidence_view(evaluation)
    st.subheader(tr("Evidencias pendientes"))
    pending = pending_evidence(evaluation)
    if pending:
        for item, needed in pending:
            st.text(display_text(item.title))
            if needed:
                st.caption(display_text(needed))
        st.caption(tr("Falta aportar evidencia para estos requisitos."))
    else:
        st.caption(tr("Consulta las acciones de cierre y el estado de cada requisito."))
    st.subheader(tr("Evidencias de cierre propuestas"))
    for item in evaluation.result.actions:
        with st.container(border=True):
            st.text(display_text(item.action))
            st.text(display_text(item.closure_evidence))
            st.caption(display_text(item.acceptance_criterion))


def technical_tab(evaluation):
    report = evaluation.result
    st.caption(evaluation.schema_version)
    with st.expander(tr("Entrada JSON")):
        st.json(case_payload(evaluation.input, language()))
    with st.expander(tr("Hallazgos y limitaciones"), expanded=True):
        plain_list(item.summary for item in report.detailed_findings)
        plain_list(f"{display_text(item.title)} · {label(item.status)}" for item in report.controls)
        plain_list(report.limitations)
    with st.expander(tr("Salida JSON")):
        st.json(report_payload(evaluation, language()))


def dashboard(evaluation):
    tabs = st.tabs((tr("Resumen"), tr("Obligaciones"), tr("Evidencias"), tr("Fuentes"), tr("Detalle técnico")))
    for tab, render in zip(tabs, (summary_view, obligations_view, evidence_tab, sources_view, technical_tab), strict=True):
        with tab:
            render(evaluation)
