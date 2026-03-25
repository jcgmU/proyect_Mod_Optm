"""
Hero Section con imagen de fondo, overlay y contenido principal.
"""
from __future__ import annotations

import base64
from pathlib import Path

import streamlit as st


def _get_image_base64(image_path: str) -> str:
    """Codifica una imagen a base64 para usar en CSS inline."""
    path = Path(image_path)
    if path.exists():
        data = path.read_bytes()
        return base64.b64encode(data).decode()
    return ""


def render() -> None:
    """Renderiza la sección Hero con fondo de imagen y overlay."""
    # Intentar cargar la imagen de fondo
    hero_image_path = Path(__file__).parent.parent.parent / "static" / "hero_bg.jpg"
    fallback_path = Path(__file__).parent.parent.parent / "Gemini_Generated_Image_ojpu4eojpu4eojpu.png"

    img_path = hero_image_path if hero_image_path.exists() else fallback_path
    bg_style = ""

    if img_path.exists():
        b64 = _get_image_base64(str(img_path))
        ext = img_path.suffix.lstrip(".")
        mime = "jpeg" if ext == "jpg" else ext
        bg_style = f"background-image: url('data:image/{mime};base64,{b64}');"

    st.markdown(
        f"""
        <div class="hero-wrapper">
            <div class="hero-bg" style="{bg_style}">
                <div class="hero-overlay"></div>
                <div class="hero-content">
                    <div class="hero-badge">MILP &bull; Pyomo &bull; Streamlit</div>
                    <h1 class="hero-title">RCPSP Optimizer</h1>
                    <p class="hero-subtitle">
                        Planificación óptima de proyectos con restricciones de recursos
                        mediante Programación Lineal Entera Mixta
                    </p>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
