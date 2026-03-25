"""
Dashboard principal: KPIs, Gantt chart y gráfico de utilización de recursos.
"""
from __future__ import annotations

import pandas as pd
import streamlit as st

from src.viz.gantt import create_gantt_chart
from src.viz.resources import create_resource_chart


def render(
    schedule_df: pd.DataFrame,
    resource_df: pd.DataFrame,
    makespan: int,
    solve_time: float,
    status: str,
    n_tasks: int,
) -> None:
    """
    Renderiza el dashboard con KPIs, Gantt y recursos.
    """
    # ── Section Header ──
    st.markdown(
        '<div class="section-header">'
        "<h2>Resultados de Optimización</h2>"
        '<div class="accent-line"></div>'
        "</div>",
        unsafe_allow_html=True,
    )

    # ── Status Badge ──
    status_class = f"status-{status}"
    status_labels = {
        "optimal": "Solución Óptima",
        "feasible": "Solución Factible",
        "infeasible": "Infactible",
        "error": "Error",
    }
    st.markdown(
        f'<div style="text-align:center; margin-bottom:1.5rem;">'
        f'<span class="{status_class}">{status_labels.get(status, status)}</span>'
        f"</div>",
        unsafe_allow_html=True,
    )

    # ── KPI Ribbon ──
    cols = st.columns(3)
    kpis = [
        ("Makespan", f"{makespan} días", "Duración total del proyecto"),
        ("Tiempo Solver", f"{solve_time:.2f}s", "Tiempo de resolución"),
        ("Tareas", str(n_tasks), "Actividades planificadas"),
    ]
    for col, (label, value, desc) in zip(cols, kpis):
        with col:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-value">{value}</div>
                    <div class="kpi-label">{label}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

    # ── Charts ──
    col_gantt, col_res = st.columns([3, 2])

    with col_gantt:
        fig_gantt = create_gantt_chart(schedule_df)
        st.plotly_chart(fig_gantt, use_container_width=True)

    with col_res:
        fig_res = create_resource_chart(resource_df)
        st.plotly_chart(fig_res, use_container_width=True)

    # ── Tabla de cronograma ──
    with st.expander("Ver tabla de cronograma detallada"):
        display_df = schedule_df[["Task", "Start", "Finish", "Duration", "DominantResource"]].copy()
        display_df.columns = ["Tarea", "Inicio (día)", "Fin (día)", "Duración", "Recurso Principal"]
        st.dataframe(display_df, use_container_width=True, hide_index=True)
