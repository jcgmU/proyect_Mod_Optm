"""
Tema CSS "Dark Tech" completo para inyectar en Streamlit.
Paleta: teal #00D4AA, violet #7B61FF, red #FF4B6E, amber #FFB547.
"""


def get_css() -> str:
    """Retorna el bloque <style> completo para el tema Dark Tech."""
    return """
<style>
    /* ── Google Fonts ── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

    /* ── Global ── */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif !important;
    }
    .main .block-container {
        max-width: 1200px;
        padding-top: 0 !important;
    }

    /* ── Scrollbar ── */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: #0E1117; }
    ::-webkit-scrollbar-thumb { background: #00D4AA; border-radius: 3px; }

    /* ── Hero Section ── */
    .hero-wrapper {
        position: relative;
        width: 100vw;
        margin-left: calc(-50vw + 50%);
        overflow: hidden;
        border-radius: 0 0 24px 24px;
        margin-bottom: 2rem;
    }
    .hero-bg {
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        min-height: 420px;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .hero-overlay {
        position: absolute;
        inset: 0;
        background: rgba(14, 17, 23, 0.72);
        backdrop-filter: blur(6px);
        -webkit-backdrop-filter: blur(6px);
    }
    .hero-content {
        position: relative;
        z-index: 2;
        text-align: center;
        padding: 4rem 2rem;
    }
    .hero-title {
        font-size: 3.2rem;
        font-weight: 800;
        background: linear-gradient(135deg, #00D4AA 0%, #7B61FF 50%, #FF4B6E 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 0.5rem;
        letter-spacing: -1px;
    }
    .hero-subtitle {
        font-size: 1.15rem;
        color: rgba(250, 250, 250, 0.8);
        font-weight: 300;
        max-width: 700px;
        margin: 0 auto 1.5rem;
        line-height: 1.6;
    }
    .hero-badge {
        display: inline-block;
        padding: 0.4rem 1.2rem;
        background: rgba(0, 212, 170, 0.15);
        border: 1px solid rgba(0, 212, 170, 0.3);
        border-radius: 20px;
        font-size: 0.85rem;
        color: #00D4AA;
        font-weight: 500;
        letter-spacing: 0.5px;
    }

    /* ── Botones Gradient ── */
    .stButton > button {
        background: linear-gradient(135deg, #00D4AA 0%, #7B61FF 100%) !important;
        border: none !important;
        color: white !important;
        font-weight: 600 !important;
        padding: 0.7rem 2rem !important;
        border-radius: 12px !important;
        font-size: 1rem !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(0, 212, 170, 0.3) !important;
        width: 100%;
    }
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 25px rgba(0, 212, 170, 0.5) !important;
    }
    .stButton > button:active {
        transform: translateY(0) !important;
    }

    /* ── KPI Cards ── */
    .kpi-card {
        background: linear-gradient(135deg, rgba(0,212,170,0.08) 0%, rgba(123,97,255,0.08) 100%);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 16px;
        padding: 1.5rem;
        text-align: center;
        transition: transform 0.3s ease, border-color 0.3s ease;
    }
    .kpi-card:hover {
        transform: translateY(-3px);
        border-color: rgba(0,212,170,0.3);
    }
    .kpi-value {
        font-size: 2.4rem;
        font-weight: 700;
        background: linear-gradient(135deg, #00D4AA, #7B61FF);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    .kpi-label {
        font-size: 0.85rem;
        color: rgba(250,250,250,0.6);
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-top: 0.3rem;
    }

    /* ── Glassmorphism Cards (Skills) ── */
    .glass-card {
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        padding: 1.8rem;
        text-align: center;
        transition: all 0.3s ease;
        min-height: 220px;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
    }
    .glass-card:hover {
        transform: translateY(-5px);
        border-color: rgba(0, 212, 170, 0.4);
        box-shadow: 0 8px 30px rgba(0, 212, 170, 0.1);
    }
    .glass-icon {
        font-size: 2.5rem;
        margin-bottom: 0.8rem;
    }
    .glass-title {
        font-size: 1.1rem;
        font-weight: 600;
        color: #FAFAFA;
        margin-bottom: 0.5rem;
    }
    .glass-desc {
        font-size: 0.85rem;
        color: rgba(250, 250, 250, 0.6);
        line-height: 1.5;
    }

    /* ── Section Headers ── */
    .section-header {
        text-align: center;
        margin: 3rem 0 1.5rem;
    }
    .section-header h2 {
        font-size: 1.8rem;
        font-weight: 700;
        color: #FAFAFA;
    }
    .section-header .accent-line {
        width: 60px;
        height: 3px;
        background: linear-gradient(90deg, #00D4AA, #7B61FF);
        margin: 0.5rem auto 0;
        border-radius: 2px;
    }

    /* ── Sidebar Styling ── */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0E1117 0%, #151920 100%) !important;
        border-right: 1px solid rgba(255,255,255,0.06);
    }
    section[data-testid="stSidebar"] .stSlider label,
    section[data-testid="stSidebar"] .stRadio label {
        color: rgba(250,250,250,0.85) !important;
    }

    /* ── Divider ── */
    .custom-divider {
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(0,212,170,0.3), transparent);
        margin: 2rem 0;
    }

    /* ── Footer ── */
    .footer {
        text-align: center;
        padding: 2rem 0 1rem;
        color: rgba(250,250,250,0.35);
        font-size: 0.8rem;
    }
    .footer a {
        color: #00D4AA;
        text-decoration: none;
    }

    /* ── Hide Streamlit defaults ── */
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
    header[data-testid="stHeader"] {
        background: rgba(14, 17, 23, 0.8) !important;
        backdrop-filter: blur(10px);
    }

    /* ── Status badges ── */
    .status-optimal {
        display: inline-block;
        padding: 0.3rem 0.8rem;
        background: rgba(0, 212, 170, 0.15);
        border: 1px solid #00D4AA;
        border-radius: 8px;
        color: #00D4AA;
        font-weight: 600;
        font-size: 0.85rem;
    }
    .status-feasible {
        display: inline-block;
        padding: 0.3rem 0.8rem;
        background: rgba(255, 181, 71, 0.15);
        border: 1px solid #FFB547;
        border-radius: 8px;
        color: #FFB547;
        font-weight: 600;
        font-size: 0.85rem;
    }
    .status-infeasible {
        display: inline-block;
        padding: 0.3rem 0.8rem;
        background: rgba(255, 75, 110, 0.15);
        border: 1px solid #FF4B6E;
        border-radius: 8px;
        color: #FF4B6E;
        font-weight: 600;
        font-size: 0.85rem;
    }
</style>
"""
