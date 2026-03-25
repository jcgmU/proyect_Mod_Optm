"""
Sidebar: configuración del problema RCPSP y parámetros del solver.
"""
from __future__ import annotations

from typing import Tuple

import streamlit as st

from src.model.data import (
    ProjectInstance,
    Resource,
    Task,
    build_default_instance,
)


def render() -> Tuple[ProjectInstance, str, int]:
    """
    Renderiza la sidebar y retorna la configuración actual.

    Returns:
        (instance, solver_name, time_limit)
    """
    with st.sidebar:
        st.markdown(
            '<p style="font-size:1.4rem; font-weight:700; '
            'background: linear-gradient(135deg, #00D4AA, #7B61FF); '
            '-webkit-background-clip: text; -webkit-text-fill-color: transparent; '
            'background-clip: text; margin-bottom: 0.5rem;">'
            "Panel de Control</p>",
            unsafe_allow_html=True,
        )

        st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

        # ── Capacidad de Recursos ──
        st.markdown("**⚙️ Capacidad de Recursos**")
        st.caption(
            "Define cuántas personas de cada equipo están disponibles "
            "simultáneamente para trabajar en el proyecto."
        )

        cap_backend = st.slider(
            "Backend (devs)",
            min_value=1, max_value=10, value=4, key="cap_be",
            help=(
                "Número máximo de desarrolladores Backend que pueden trabajar "
                "al mismo tiempo. El Backend se encarga de la lógica del servidor, "
                "base de datos y APIs. Aumentar este valor permite paralelizar más tareas."
            ),
        )
        cap_frontend = st.slider(
            "Frontend (devs)",
            min_value=1, max_value=10, value=3, key="cap_fe",
            help=(
                "Número máximo de desarrolladores Frontend disponibles en paralelo. "
                "El Frontend cubre la interfaz de usuario, componentes visuales "
                "e integración con el API. Más recursos pueden reducir la duración total."
            ),
        )
        cap_qa = st.slider(
            "QA (testers)",
            min_value=1, max_value=10, value=3, key="cap_qa",
            help=(
                "Número máximo de ingenieros de Calidad (QA - Quality Assurance) "
                "disponibles en paralelo. QA verifica que el software funcione "
                "correctamente antes del despliegue. Si es 0 la pruebas no se pueden ejecutar."
            ),
        )

        st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

        # ── Configuración del Solver ──
        st.markdown("**🔧 Configuración del Solver**")
        st.caption("El solver es el motor matemático que encuentra la solución óptima.")

        solver_name = st.radio(
            "Motor de optimización",
            options=["glpk", "cbc"],
            index=0,
            horizontal=True,
            key="solver_radio",
            help=(
                "Elige el motor de optimización:\n"
                "• GLPK: más rápido para problemas pequeños/medianos.\n"
                "• CBC: más robusto para problemas grandes y complejos."
            ),
        )

        # Panel explicativo del solver seleccionado
        with st.expander("❓ ¿Qué es este solver?"):
            if solver_name == "glpk":
                st.markdown(
                    """
**GLPK** *(GNU Linear Programming Kit)*

Es una librería de código abierto desarrollada por la FSF (Free Software Foundation)
para resolver problemas de **Programación Lineal** y **Programación Entera**.

- ✅ Muy rápido en instancias medianas
- ✅ Instalación sencilla (`brew install glpk`)
- ✅ Ideal para este tipo de proyectos académicos
- ⚠️ Puede ser lento en instancias muy grandes (+30 tareas)

*Tecnología: algoritmo Branch-and-Bound + Simplex*
                    """
                )
            else:
                st.markdown(
                    """
**CBC** *(COIN-OR Branch and Cut)*

Es un solver de optimización entera de código abierto desarrollado por
el consorcio **COIN-OR** (Computation Infrastructure for Operations Research).

- ✅ Más robusto y eficiente para instancias grandes
- ✅ Soporta heurísticas avanzadas de corte
- ✅ Ampliamente usado en investigación y la industria
- ⚠️ Instalación más compleja (`brew install coin-or-tools/coinor/cbc`)

*Tecnología: Branch-and-Cut con planos de corte Gomory*
                    """
                )

        time_limit = st.slider(
            "Tiempo límite (seg)",
            min_value=10, max_value=300, value=120, key="tlim",
            help=(
                "Tiempo máximo que el solver puede buscar la solución óptima. "
                "Si lo alcanza antes de terminar, devuelve la mejor solución encontrada hasta ese momento. "
                "Para este proyecto, 60-120 segundos suele ser suficiente."
            ),
        )

        st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

        # ── Botón de optimización ──
        solve_clicked = st.button(
            "▶ Optimizar Cronograma",
            use_container_width=True,
            key="solve_btn",
        )

        if solve_clicked:
            st.session_state["solve_clicked"] = True

    # Construir instancia con capacidades personalizadas
    default = build_default_instance()
    custom_resources = [
        Resource(name="Backend", capacity=cap_backend),
        Resource(name="Frontend", capacity=cap_frontend),
        Resource(name="QA", capacity=cap_qa),
    ]

    instance = ProjectInstance(
        tasks=default.tasks,
        resources=custom_resources,
        time_horizon=default.time_horizon,
    )

    return instance, solver_name, time_limit
