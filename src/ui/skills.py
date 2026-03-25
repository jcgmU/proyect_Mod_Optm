"""
Sección de habilidades del desarrollador con tarjetas glassmorphism.
"""
from __future__ import annotations

import streamlit as st


SKILLS = [
    {
        "icon": "📐",
        "title": "Investigación de Operaciones",
        "desc": (
            "Formulación de modelos MILP, restricciones de precedencia "
            "y capacidad de recursos finitos usando Pyomo y solvers de código abierto."
        ),
    },
    {
        "icon": "💻",
        "title": "Ingeniería Full-Stack",
        "desc": (
            "Arquitectura modular con separación de capas, "
            "tipado estricto y diseño de APIs. Python, Streamlit, React."
        ),
    },
    {
        "icon": "📊",
        "title": "Visualización de Datos",
        "desc": (
            "Dashboards interactivos con Plotly, diagramas de Gantt dinámicos "
            "y gráficos de utilización de recursos en tiempo real."
        ),
    },
]


def render() -> None:
    """Renderiza la sección de habilidades con tarjetas glassmorphism."""
    st.markdown(
        '<div class="section-header">'
        "<h2>Skills del Desarrollador</h2>"
        '<div class="accent-line"></div>'
        "</div>",
        unsafe_allow_html=True,
    )

    cols = st.columns(3)
    for col, skill in zip(cols, SKILLS):
        with col:
            st.markdown(
                f"""
                <div class="glass-card">
                    <div class="glass-icon">{skill["icon"]}</div>
                    <div class="glass-title">{skill["title"]}</div>
                    <div class="glass-desc">{skill["desc"]}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
