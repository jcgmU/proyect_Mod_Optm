"""
Diagrama de Gantt dinámico con Plotly para visualizar el cronograma del proyecto.
"""
from __future__ import annotations

from datetime import datetime, timedelta
from typing import Dict, Optional

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


# Paleta de colores "Dark Tech"
DEFAULT_COLOR_MAP: Dict[str, str] = {
    "Backend":  "#00D4AA",
    "Frontend": "#7B61FF",
    "QA":       "#FFB547",
    "General":  "#6B7280",
}


def create_gantt_chart(
    schedule_df: pd.DataFrame,
    color_map: Optional[Dict[str, str]] = None,
) -> go.Figure:
    """
    Construye un diagrama de Gantt a partir del cronograma.

    Args:
        schedule_df: DataFrame con columnas Task, Start, Finish, DominantResource
        color_map: mapeo recurso → color hex

    Returns:
        Figura Plotly configurada con tema dark.
    """
    if color_map is None:
        color_map = DEFAULT_COLOR_MAP

    # px.timeline requiere datetime → convertir enteros a fechas
    base_date = datetime(2026, 1, 1)
    df = schedule_df.copy()
    df["Start_dt"] = df["Start"].apply(lambda x: base_date + timedelta(days=int(x)))
    df["Finish_dt"] = df["Finish"].apply(lambda x: base_date + timedelta(days=int(x)))

    fig = px.timeline(
        df,
        x_start="Start_dt",
        x_end="Finish_dt",
        y="Task",
        color="DominantResource",
        color_discrete_map=color_map,
        custom_data=["Duration", "Start", "Finish", "DominantResource"],
    )

    # Hover personalizado
    fig.update_traces(
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Inicio: Día %{customdata[1]}<br>"
            "Fin: Día %{customdata[2]}<br>"
            "Duración: %{customdata[0]} días<br>"
            "Recurso: %{customdata[3]}"
            "<extra></extra>"
        )
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(26,29,35,0.5)",
        font=dict(family="Inter, sans-serif", color="#FAFAFA", size=13),
        title=dict(
            text="Cronograma del Proyecto (Gantt)",
            font=dict(size=18, color="#00D4AA"),
            x=0.5,
        ),
        xaxis=dict(
            title="Línea de Tiempo",
            gridcolor="rgba(255,255,255,0.06)",
            showgrid=True,
        ),
        yaxis=dict(
            title="",
            autorange="reversed",
            gridcolor="rgba(255,255,255,0.06)",
        ),
        legend=dict(
            title="Recurso Dominante",
            bgcolor="rgba(0,0,0,0.3)",
            bordercolor="rgba(255,255,255,0.1)",
            borderwidth=1,
        ),
        height=max(350, len(schedule_df) * 45),
        margin=dict(l=20, r=20, t=60, b=40),
    )

    return fig
