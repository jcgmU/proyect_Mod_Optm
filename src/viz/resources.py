"""
Gráfico de utilización de recursos vs capacidad máxima.
"""
from __future__ import annotations

from typing import Dict, Optional

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots


DEFAULT_COLOR_MAP: Dict[str, str] = {
    "Backend":  "#00D4AA",
    "Frontend": "#7B61FF",
    "QA":       "#FFB547",
}

CAPACITY_LINE_COLOR = "#FF4B6E"


def create_resource_chart(
    profile_df: pd.DataFrame,
    color_map: Optional[Dict[str, str]] = None,
) -> go.Figure:
    """
    Gráfico de barras con un subplot por recurso.
    Incluye línea roja discontinua en la capacidad máxima.

    Args:
        profile_df: DataFrame con columnas Period, Resource, Usage, Capacity
        color_map: mapeo recurso → color hex

    Returns:
        Figura Plotly con subplots.
    """
    if color_map is None:
        color_map = DEFAULT_COLOR_MAP

    resource_names = profile_df["Resource"].unique().tolist()
    n_resources = len(resource_names)

    fig = make_subplots(
        rows=n_resources,
        cols=1,
        shared_xaxes=True,
        subplot_titles=[f"  {name}" for name in resource_names],
        vertical_spacing=0.08,
    )

    for idx, resource_name in enumerate(resource_names, start=1):
        subset = profile_df[profile_df["Resource"] == resource_name]
        capacity = subset["Capacity"].iloc[0] if len(subset) > 0 else 0

        # Barras de uso
        fig.add_trace(
            go.Bar(
                x=subset["Period"],
                y=subset["Usage"],
                marker_color=color_map.get(resource_name, "#6B7280"),
                marker_line=dict(width=0),
                opacity=0.85,
                name=resource_name,
                showlegend=(idx == 1),
                hovertemplate=(
                    f"<b>{resource_name}</b><br>"
                    "Periodo: %{x}<br>"
                    "Uso: %{y}<br>"
                    f"Capacidad: {capacity}"
                    "<extra></extra>"
                ),
            ),
            row=idx,
            col=1,
        )

        # Línea de capacidad máxima
        fig.add_hline(
            y=capacity,
            line_dash="dash",
            line_color=CAPACITY_LINE_COLOR,
            line_width=2,
            annotation=dict(
                text=f"Máx: {capacity}",
                font=dict(color=CAPACITY_LINE_COLOR, size=11),
                showarrow=False,
                xanchor="right",
            ),
            row=idx,
            col=1,
        )

        fig.update_yaxes(
            range=[0, capacity + 1],
            gridcolor="rgba(255,255,255,0.06)",
            row=idx,
            col=1,
        )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(26,29,35,0.5)",
        font=dict(family="Inter, sans-serif", color="#FAFAFA", size=12),
        title=dict(
            text="Utilización de Recursos por Periodo",
            font=dict(size=18, color="#00D4AA"),
            x=0.5,
        ),
        height=220 * n_resources,
        margin=dict(l=20, r=20, t=60, b=40),
        showlegend=False,
        bargap=0.15,
    )

    fig.update_xaxes(
        title="Periodo (días)",
        gridcolor="rgba(255,255,255,0.06)",
        row=n_resources,
        col=1,
    )

    return fig
