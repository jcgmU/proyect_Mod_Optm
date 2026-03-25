"""
RCPSP Optimizer — Aplicación principal Streamlit.
Resuelve el Resource-Constrained Project Scheduling Problem
mediante MILP con Pyomo.
"""
from __future__ import annotations

import streamlit as st

from src.model.solver import build_rcpsp_model, check_solver_available, solve_model
from src.model.results import extract_resource_profile, extract_schedule, get_makespan
from src.ui import css, dashboard, hero, sidebar, skills


def main() -> None:
    st.set_page_config(
        page_title="RCPSP Optimizer",
        page_icon="📐",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    # ── Inyectar CSS ──
    st.markdown(css.get_css(), unsafe_allow_html=True)

    # ── Hero Section ──
    hero.render()

    # ── Sidebar: configuración ──
    instance, solver_name, time_limit = sidebar.render()

    # ── Verificar solver y hacer fallback si no está disponible ──
    effective_solver = solver_name
    if not check_solver_available(solver_name):
        if solver_name == "cbc" and check_solver_available("glpk"):
            # Fallback automático: usar GLPK sin bloquear la app
            effective_solver = "glpk"
            st.warning(
                "⚠️ **CBC no está instalado** en este sistema — se usará **GLPK** automáticamente.\n\n"
                "Para instalar CBC: `brew install cbc`"
            )
        else:
            # Ningún solver disponible: mostrar instrucciones y detener
            st.error(
                f"⛔ No se encontró ningún solver disponible.\n\n"
                f"Instala GLPK con:\n```bash\nbrew install glpk\n```"
            )
            # Mostrar el resto de la página sin el dashboard
            st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)
            skills.render()
            return

    # ── Resolver si se clickeó el botón ──
    if st.session_state.get("solve_clicked"):
        with st.spinner(f"Resolviendo modelo MILP con {effective_solver.upper()}..."):
            model = build_rcpsp_model(instance)
            model, status, elapsed = solve_model(model, effective_solver, time_limit)

        if status in ("optimal", "feasible"):
            schedule_df = extract_schedule(model, instance)
            resource_df = extract_resource_profile(model, instance)
            makespan = get_makespan(model)

            # Contar tareas reales (sin dummies)
            n_tasks = len([t for t in instance.tasks if t.duration > 0])

            dashboard.render(
                schedule_df=schedule_df,
                resource_df=resource_df,
                makespan=makespan,
                solve_time=elapsed,
                status=status,
                n_tasks=n_tasks,
            )
        elif status == "infeasible":
            st.error(
                "El problema es **infactible** con la configuración actual. "
                "Intenta aumentar la capacidad de los recursos en el panel lateral."
            )
        else:
            st.warning(
                f"El solver terminó con estado: **{status}**. "
                "Intenta aumentar el tiempo límite o cambiar de solver."
            )

        # Reset para evitar re-resolución en cada rerun
        st.session_state["solve_clicked"] = False

    else:
        # Estado inicial: mostrar instrucción
        st.markdown(
            '<div style="text-align:center; padding: 3rem 0; '
            'color: rgba(250,250,250,0.4);">'
            '<p style="font-size: 1.2rem;">Configura los parámetros en el panel lateral '
            'y presiona <strong style="color: #00D4AA;">Optimizar Cronograma</strong></p>'
            "</div>",
            unsafe_allow_html=True,
        )

    # ── Divider ──
    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

    # ── Skills Section ──
    skills.render()

    # ── Footer ──
    st.markdown(
        '<div class="footer">'
        "Desarrollado con Streamlit, Pyomo y Plotly | 2026<br>"
        '<span style="color: rgba(250,250,250,0.25);">Modelamiento y Optimización</span>'
        "</div>",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
