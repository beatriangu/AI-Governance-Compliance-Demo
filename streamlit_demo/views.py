"""Streamlit views for fictional scenarios and precalculated reports."""

from dataclasses import replace
from html import escape
import json
from pathlib import Path
from unicodedata import normalize

import streamlit as st

from streamlit_demo.i18n import language, tr
from streamlit_demo.report_locale import case_payload, report_payload
from streamlit_demo.display_text import display_text
from streamlit_demo.demo_data import LegalStatus, MODULE_LABELS, Module, load_reports
from streamlit_demo.components import (
    breadcrumb, catalogue_reference, DEMO_CATALOG_NOTE, DEMO_NOTICE, plain_list, sources_view, status_badge, step_rail,
)
from streamlit_demo.locale_es import (
    FLOW_STAGES, MODULE_COPY, MODULE_ICONS, MODULE_TOPICS, SCOPE,
    SUBTITLE, TAGLINE, label,
)
from streamlit_demo.results_view import dashboard
from streamlit_demo.scenario_visuals import SIMULATION, artwork_markup, scenario_evidence, scenario_image, svg_url
from streamlit_demo.session import FIELDS, Workspace, load_catalog_cases

STEPS = ("module", "case", "configure", "review", "result")
STEP_LABELS = (tr("Módulo"), tr("Caso ficticio"), tr("Consultar datos del caso"), tr("Revisar"), tr("Resultados"))


CASE_PRESENTATION = {
    case_id: (title_es, title_en, description_es, description_en)
    for case_id, title_es, title_en, description_es, description_en in (
        row.split("\t") for row in Path(__file__).with_name("case-presentation.tsv").read_text(
            encoding="utf-8"
        ).splitlines()
    )
}


def module_label(module: Module) -> str:
    name = "Transparencia de IA" if module == Module.TRANSPARENCY else MODULE_LABELS[module]
    return tr(name)


def case_copy(case_id: str) -> tuple[str, str]:
    title_es, title_en, description_es, description_en = CASE_PRESENTATION[case_id]
    return (title_en, description_en) if language() == "en" else (title_es, description_es)


def change(workspace: Workspace) -> None:
    st.session_state.workspace = workspace
    st.rerun()


MODULE_COVERS = {
    Module.CONSULTATION: "CONS-01", Module.LITERACY: "ALF-01",
    Module.CHATBOTS: "CHAT-01", Module.POLICIES: "POL-01", Module.TRANSPARENCY: "TRANS-01",
}


def _module_card(workspace: Workspace, module: Module, prefix: str) -> None:
    name = module_label(module)
    key = f"{prefix}-card-{module.value}"
    with st.container(border=True, key=key, gap="small" if prefix == "home" else "medium"):
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
               'stroke="#102A50" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'
               f'<path d="{MODULE_ICONS[module]}"/></svg>')
        st.html(f'<h3 class="ai-card-title"><span><img src="{svg_url(svg.encode())}" alt="" '
                f'width="18" height="18"></span> {escape(name)}</h3>')
        scenario_image(MODULE_COVERS[module], decorative=True)
        st.write(tr(MODULE_COPY[module]))
        if st.button(tr("Abrir {name}", name=name), key=f"{prefix}-{module.value}", width="stretch"):
            change(workspace.choose_module(module))


def module_cards(workspace: Workspace, *, prefix: str) -> None:
    grid = tuple(module for module in MODULE_LABELS if module != Module.TRANSPARENCY)
    if prefix == "home":
        with st.container(key="home-modules", gap="small"):
            st.subheader(tr("Elige un módulo"))
            for column, module in zip(st.columns(len(grid), gap="small"), grid, strict=True):
                with column:
                    _module_card(workspace, module, prefix)
            _module_card(workspace, Module.TRANSPARENCY, prefix)
    else:
        for index in range(0, len(grid), 2):
            for column, module in zip(st.columns(2), grid[index:index + 2], strict=True):
                with column:
                    _module_card(workspace, module, prefix)
        _module_card(workspace, Module.TRANSPARENCY, prefix)


def home_hero(workspace: Workspace) -> None:
    with st.container(key="home-hero", gap="small"):
        cover = artwork_markup("cover")
        if cover:
            intro, visual = st.columns((11, 9), gap="small", vertical_alignment="center")
            with visual:
                st.html(cover)
        else:
            intro = st.container(gap="small")
        with intro:
            st.html(f'<div class="ai-hero"><h1>{SUBTITLE}</h1>'
                    f'<p class="ai-tagline">{escape(tr(TAGLINE))}</p>'
                    '<p class="ai-hero-copy">' + escape(tr(
                        "Explora casos ficticios, consulta sus informes precalculados y descubre la evidencia asociada."
                    )) + '</p></div>')
            counts = ((len(MODULE_LABELS), "{count} módulos"), (len(load_catalog_cases()), "{count} casos ficticios"))
            items = "".join(
                f'<li>{escape(tr(label, count=count)).replace(str(count), f"<strong>{count}</strong>", 1)}</li>'
                for count, label in counts
            )
            st.html(f'<ul class="ai-hero-counts">{items}</ul>')
            with st.container(key="home-actions", horizontal=True, gap="small"):
                if st.button(tr("Iniciar recorrido"), type="primary", key="start-assessment"):
                    change(replace(workspace, page="evaluate"))
                if st.button(tr("Explorar casos de prueba")):
                    change(replace(workspace, page="cases"))


def home(workspace: Workspace) -> None:
    module_cards(workspace, prefix="home")
    with st.container(key="home-scope", gap="small"):
        st.info(tr(SCOPE))


def _visible_fields(workspace: Workspace):
    details = workspace.draft.details
    for field in FIELDS[workspace.module]:
        if field.key == "real_world_testing" and details.phase != "research_pre_market":
            continue
        if field.key in {"public_interest_text", "human_editorial_review", "editorial_responsibility"}:
            if details.content_medium != "text" and details.public_interest_text != "yes":
                continue
            if field.key != "public_interest_text" and details.public_interest_text != "yes":
                continue
        yield field


def _configure(workspace: Workspace) -> None:
    st.subheader(tr("Consultar datos del caso"))
    st.text(display_text(workspace.draft.title))
    st.caption(tr("Datos ficticios de solo lectura. El informe corresponde a estos valores."))
    for field in _visible_fields(workspace):
        st.text(f"{tr(field.caption)} · {label(getattr(workspace.draft.details, field.key))}")
    back, forward = st.columns(2)
    if back.button(tr("Volver a casos"), width="stretch"):
        change(replace(workspace, step="case"))
    if forward.button(tr("Revisar datos"), width="stretch", type="primary"):
        change(replace(workspace, step="review"))


def _review(workspace: Workspace) -> None:
    st.subheader(tr("Revisa los datos"))
    st.text(display_text(workspace.draft.title))
    for field in _visible_fields(workspace):
        st.text(f"{tr(field.caption)} {label(getattr(workspace.draft.details, field.key))}")
    st.caption(tr("Fecha de evaluación fijada en el caso ficticio: {date}", date=f"{workspace.draft.evaluation_date:%d/%m/%Y}"))
    catalogue_reference()
    with st.expander(tr("Entrada estructurada completa")):
        st.json(case_payload(workspace.draft, language()))
    back, forward = st.columns(2)
    if back.button(tr("Consultar datos del caso"), width="stretch"):
        change(replace(workspace, step="configure"))
    if forward.button(tr("Ver resultado de demostración"), type="primary", width="stretch"):
        change(replace(workspace, step="result", result=load_reports()[workspace.draft.case_id]))


def _results(workspace: Workspace) -> None:
    evaluation = workspace.result
    report = evaluation.result
    st.title(display_text(report.title))
    breadcrumb(tr("Informe de evaluación"))
    if workspace.module == Module.TRANSPARENCY:
        _transparency_guide()
    st.info(tr(DEMO_NOTICE))
    dashboard(evaluation)
    st.markdown(tr("#### Exportación"))
    st.download_button(tr("Descargar JSON de demostración"), json.dumps(report_payload(evaluation, language()), ensure_ascii=False, indent=2),
                       file_name=f"{report.case_id}-{language()}.json", mime="application/json", on_click="ignore")
    if st.button(tr("Inspeccionar recorrido técnico")):
        st.session_state.pop("technical_example", None)

        change(replace(workspace, page="technical"))
    back, new = st.columns(2)
    if back.button(tr("Consultar datos del caso"), width="stretch"):
        change(replace(workspace, step="configure"))
    if new.button(tr("Elegir otro caso"), width="stretch"):
        change(replace(workspace, step="case"))


def _transparency_guide() -> None:
    with st.expander(tr("Claves de transparencia")):
        for message in (
            "Contenido sintético: describe cómo se genera o modifica un contenido. La apariencia visual no demuestra el uso de IA.",
            "Ultrafalsificación: exige comprobar los criterios aplicables, además del posible origen sintético.",
            "Aviso visible: lo que percibe la persona. Marcado técnico: información detectable por máquina que requiere una comprobación distinta.",
            "Proveedor: quien suministra el sistema en los términos del Reglamento. Responsable del despliegue: quien lo usa bajo su autoridad. El requisito determina a cuál corresponde la obligación.",
        ):
            st.write(tr(message))


def _case_context(workspace: Workspace) -> None:
    case = workspace.draft
    with st.container(border=True, key="evaluation-context"):
        st.markdown(tr("#### El supuesto"))
        st.text(display_text(case.details.purpose))
        st.caption(f"{tr("Escenario ficticio")} · {case.evaluation_date:%d/%m/%Y}")
        st.markdown(tr("#### Materias a revisar"))
        st.text(tr(MODULE_TOPICS[case.details.module]))
        st.markdown(tr("#### Evidencia de partida"))
        st.text(tr("{facts} hechos registrados · {artifacts} artefactos ficticios", facts=len(case.facts), artifacts=len(case.artifacts)))
        scenario_evidence(case)
    if case.details.module == Module.TRANSPARENCY:
        _transparency_guide()


def evaluation_view(workspace: Workspace, cases) -> None:
    st.title(tr("Demostración de evaluación"))
    st.caption(tr(DEMO_NOTICE))
    index = STEPS.index(workspace.step)
    if workspace.module:
        breadcrumb(module_label(workspace.module))
    step_rail(tuple(map(tr, STEP_LABELS)), index)
    if workspace.module and st.button(tr("Reiniciar evaluación")):
        change(workspace.reset())
    if workspace.step == "module":
        module_cards(workspace, prefix="evaluation")
    elif workspace.step == "case":
        st.subheader(tr("Selecciona un caso ficticio"))
        available = {case.case_id: case for case in cases if case.details.module == workspace.module}
        selected = st.selectbox(tr("Caso ficticio"), tuple(available),
                                format_func={key: display_text(case.title) for key, case in available.items()}.__getitem__)
        st.text(display_text(available[selected].details.purpose))
        left, right = st.columns(2)
        if left.button(tr("Volver a módulos"), width="stretch"):
            change(replace(workspace, step="module"))
        if right.button(tr("Consultar datos del caso"), type="primary", width="stretch"):
            change(workspace.choose_case(available[selected]))
    elif workspace.step in {"configure", "review"}:
        with st.container(key="evaluation-layout"):
            form, context = st.columns((3, 2), gap="large")
            with form, st.container(border=True, key="evaluation-form"):
                if workspace.step == "configure":
                    _configure(workspace)
                else:
                    _review(workspace)
            with context:
                _case_context(workspace)
    else:
        _results(workspace)
    st.caption(tr(SCOPE))


def _flow_diagram() -> None:
    stage = st.segmented_control(tr("Inspeccionar etapa"), tuple(FLOW_STAGES),
                                 format_func={key: tr(value[0]) for key, value in FLOW_STAGES.items()}.__getitem__,
                                 default="input", key="flow_stage")
    name, description, inputs, outputs, limit = map(tr, FLOW_STAGES[stage or "input"])
    with st.container(border=True, key="flow-detail", gap="small"):
        st.markdown(f"#### {name}")
        st.write(description)
        left, right = st.columns(2)
        with left:
            st.caption(tr("Entrada"))
            st.text(inputs)
        with right:
            st.caption(tr("Salida"))
            st.text(outputs)
        st.caption(limit)


def technical(workspace: Workspace) -> None:
    st.title(tr("Arquitectura y explicabilidad"))
    st.subheader(tr("Arquitectura conceptual"))
    st.info(tr(DEMO_NOTICE))
    with st.container(key="technical-layout", gap="small"):
        flow, example = st.columns((3, 1), gap="small")
        with flow:
            _flow_diagram()
        with example, st.container(border=True, key="technical-empty", gap="small"):
            if st.button(tr("Ver informe de ejemplo"), type="primary"):
                st.session_state.technical_example = load_reports()["CHAT-01"]
    evaluation = st.session_state.get("technical_example") or workspace.result
    if evaluation is None:
        return
    st.subheader(tr("Recorrido ilustrativo"))
    breadcrumb(module_label(evaluation.result.modules[0]), evaluation.result.case_id)
    inputs, sources, output = st.tabs((tr("Entrada JSON"), tr("Fuentes"), tr("Salida JSON")))
    with inputs:
        st.json(case_payload(evaluation.input, language()))
    with sources:
        sources_view(evaluation)
    with output:
        st.json(report_payload(evaluation, language()))


def methodology() -> None:
    st.title(tr("Metodología y alcance"))
    st.info(tr(SCOPE))
    st.info(tr(DEMO_NOTICE))
    st.subheader(tr("Cómo funciona"))
    phases = ("Entrada ficticia", "Validación", "Contexto normativo", "Reglas y evidencias", "Informe preliminar")
    items = "".join(f"<li><span>{index}</span> {escape(tr(phase))}</li>"
                    for index, phase in enumerate(phases, 1))
    st.html(f'<ol class="ai-step-rail ai-method-steps" aria-label="{escape(tr("Proceso de evaluación"))}">{items}</ol>')
    st.subheader(tr("Cómo leer los estados"))
    examples = (
        tr("Ejemplo ficticio: el aviso exigible se observa íntegramente en la primera interacción."),
        tr("Ejemplo ficticio: consta el texto del aviso, pero falta observarlo en el sistema."),
        tr("Ejemplo ficticio: una grabación omite un aviso que se ha determinado aplicable y exigible."),
        tr("Ejemplo ficticio: la regla de divulgación del despliegue excluye la actividad estrictamente personal."),
    )
    explanations = (
        tr("Requisito aplicable y exigible acreditado por evidencia inspeccionada suficiente."),
        tr("Faltan datos decisivos, evidencia suficiente o contraste aplicable al supuesto."),
        tr("Hay un indicio concreto respecto de un requisito aplicable y exigible."),
        tr("Una condición de exclusión está sustentada para el supuesto."),
    )
    with st.container(key="method-statuses"):
        states = tuple(zip(LegalStatus, explanations, examples, strict=True))
        for index in (0, 2):
            for column, (status, explanation, example) in zip(st.columns(2), states[index:index + 2], strict=True):
                with column, st.container(border=True, key=f"method-card-{status.value}"):
                    status_badge(status)
                    st.write(tr(explanation))
                    st.caption(tr(example))
    left, right = st.columns(2)
    with left, st.container(border=True, key="method-card-evidence"):
        st.markdown(tr("#### Declaración y evidencia"))
        st.write(tr("Una declaración recoge lo indicado en el supuesto. Una evidencia inspeccionada tiene un artefacto y un localizador."))
    with right, st.container(border=True, key="method-card-applicability"):
        st.markdown(tr("#### Aplicabilidad y exigibilidad"))
        st.write(tr("La aplicabilidad indica si una obligación corresponde al caso. La exigibilidad indica desde cuándo puede exigirse."))
    st.subheader(tr("Fuentes y fecha de referencia"))
    st.info(tr(DEMO_CATALOG_NOTE))
    catalogue_reference()
    st.subheader(tr("Límites por módulo"))
    limits = (
        tr("Las calificaciones sectoriales requieren hechos y contraste específicos."),
        tr("Asistir a una actividad y demostrar aprendizaje requieren evidencias distintas."),
        tr("Un aviso de diseño no acredita primera interacción, accesibilidad ni escalado."),
        tr("La aprobación documental no acredita la aplicación efectiva."),
        tr("La apariencia visual no acredita origen sintético. Se conservan las limitaciones de las directrices y de consumo."),
    )
    for module, text in zip(MODULE_LABELS, limits, strict=True):
        with st.expander(module_label(module)):
            st.write(tr(text))


def _library_card(workspace: Workspace, case) -> None:
    module = case.details.module
    featured = module == Module.TRANSPARENCY
    with st.container(border=True, key=f"library-{'featured' if featured else 'case'}-{case.case_id}", gap="small"):
        with st.container(gap="small"):
            scenario_image(case.case_id)
            st.caption(f"{case.case_id} · {tr('Escenario ficticio')}")
            title, description = case_copy(case.case_id)
            st.markdown("### " + escape(title))
            st.caption(module_label(module))
            st.text(description)
        if st.button(tr("Explorar caso"), key=f"library-{case.case_id}", width="stretch"):
            if workspace.draft and workspace.draft.case_id == case.case_id:
                change(replace(workspace.choose_case(case), page="evaluate"))
            change(workspace.choose_module(module).choose_case(case))


def _search_key(value: str) -> str:
    return "".join(char for char in normalize("NFKD", value.casefold()) if not 0x300 <= ord(char) <= 0x36F)


def case_library(workspace: Workspace, cases) -> None:
    st.title(tr("Casos de prueba"))
    st.write(tr(SIMULATION))
    filters, search = st.columns(2)
    selected = filters.selectbox(tr("Módulo del catálogo"), (None, *MODULE_LABELS), key="library-module",
                                 format_func={None: tr("Todos los módulos"), **{module: module_label(module) for module in MODULE_LABELS}}.__getitem__)
    term = _search_key(search.text_input(
        tr("Buscar casos ficticios"), max_chars=90, placeholder=tr("Por ejemplo, aviso o portfolio")
    ).strip())
    by_id = {case.case_id: case for case in cases}
    ordered = (by_id[case_id] for case_id in CASE_PRESENTATION if case_id in by_id)
    visible = tuple(
        case for case in ordered
        if (selected is None or case.details.module == selected)
        and term in _search_key(" ".join((
            case.case_id, case.title, display_text(case.title), case.details.purpose,
            display_text(case.details.purpose), tr(MODULE_TOPICS[case.details.module]),
            module_label(case.details.module), *CASE_PRESENTATION[case.case_id],
        )))
    )
    st.caption(tr("{visible} de {total} casos ficticios", visible=len(visible), total=len(cases)))
    if not visible:
        st.info(tr("No hay casos para esa búsqueda. Prueba otro término o módulo."))
        return
    with st.container(key="case-grid"):
        for index in range(0, len(visible), 3):
            row = visible[index:index + 3]
            for column, case in zip(st.columns(3, gap="small"), row):
                with column:
                    _library_card(workspace, case)
