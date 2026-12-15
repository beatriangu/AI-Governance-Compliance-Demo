"""AI Act Streamlit entry point."""

from dataclasses import replace
from pathlib import Path
from html import escape
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


import streamlit as st

from streamlit_demo.i18n import tr

from streamlit_demo.locale_es import AUTHOR, NAV
from streamlit_demo.session import Workspace, load_catalog_cases
from streamlit_demo.views import case_library, evaluation_view, home, home_hero, methodology, technical


def navigate(key: str) -> None:
    page = st.session_state[key]
    if page in NAV:
        st.session_state.workspace = replace(st.session_state.workspace, page=page)


def remember_language() -> None:
    if st.session_state.language_choice in ("es", "en"):
        st.session_state.locale = st.session_state.language_choice


def header(workspace: Workspace) -> None:
    with st.container(key="header-nav", horizontal=True, vertical_alignment="center", gap="small"):
        st.html('<p class="ai-brand">AI Act</p>')
        nav_labels = {key: tr(value) for key, value in NAV.items()}
        for key in ("main_nav", "mobile_nav"):
            st.session_state[key] = workspace.page
        st.segmented_control(tr("Navegación principal"), tuple(NAV), format_func=nav_labels.__getitem__,
                             label_visibility="collapsed", key="main_nav",
                             on_change=navigate, args=("main_nav",))
        st.selectbox(tr("Navegación principal"), tuple(NAV), format_func=nav_labels.__getitem__,
                     label_visibility="collapsed", key="mobile_nav",
                     on_change=navigate, args=("mobile_nav",))
        st.session_state.language_choice = st.session_state.get("locale", "es")
        st.segmented_control(tr("Idioma"), ("es", "en"), format_func=str.upper,
                             label_visibility="collapsed", key="language_choice", on_change=remember_language)


def main() -> None:
    st.set_page_config(page_title="AI Act · B Chill", layout="wide")
    st.html(Path(__file__).with_name("style.css"))
    if "workspace" not in st.session_state:
        st.session_state.workspace = Workspace()
    workspace = st.session_state.workspace
    st.html(f'<span id="ai-top"></span><a class="ai-skip" href="#ai-main">{escape(tr("Saltar al contenido"))}</a>')
    if workspace.page == "home":
        with st.container(key="home-masthead", gap=None):
            header(workspace)
            st.html('<span id="ai-main" tabindex="-1"></span>')
            home_hero(workspace)
    else:
        header(workspace)
        st.html('<span id="ai-main" tabindex="-1"></span>')
    if workspace.page == "home":
        home(workspace)
    elif workspace.page == "evaluate":
        evaluation_view(workspace, load_catalog_cases())
    elif workspace.page == "technical":
        technical(workspace)
    elif workspace.page == "method":
        methodology()
    else:
        case_library(workspace, load_catalog_cases())
    with st.container(key="app-footer", horizontal=True, vertical_alignment="center", gap="small"):
        st.caption(AUTHOR)
        st.caption(tr("Ilustraciones generadas mediante IA (ChatGPT) para B Chill. Los escenarios representados son ficticios."))
        st.html(f'<a class="ai-back-top" href="#ai-top">{escape(tr("Volver arriba"))}</a>')


if __name__ == "__main__":
    main()
