"""EcoScan — A Smart Platform for Environmental Impact & Recycling (Streamlit UI).

NIT Tiruchirappalli | Department of Energy and Environment
Course: ENIR11 - Energy and Environmental Engineering | First Year B.Tech - CSE (A) | Group 09

Run:
    streamlit run app.py
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Optional

import pandas as pd
import streamlit as st
from PIL import Image

from ecoscan import (
    BillFields,
    ScanResult,
    WasteItem,
    WasteReport,
    analyze_image,
    assess_bill,
    assess_waste,
    make_backend,
)

# --------------------------------------------------------------------------- page setup
st.set_page_config(
    page_title="EcoScan — Scan. Understand. Act.",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------------------------------------------------------- dark nocturnal flowing gradient + dot grid CSS
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600;700&display=swap');

    :root {
        --eco-emerald: #10b981;
        --eco-mint: #34d399;
        --eco-teal: #0d9488;
        --eco-cyan: #22d3ee;
        --eco-amber: #fbbf24;
    }

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* Deep nocturnal flowing gradient + emerald dot-matrix grid (dots on top layer) */
    @keyframes ecoGradientFlow {
        0% {
            background-position: 0 0, 0% 50%;
        }
        50% {
            background-position: 0 0, 100% 50%;
        }
        100% {
            background-position: 0 0, 0% 50%;
        }
    }

    .stApp {
        background-color: #050a0e !important;
        color: #e6f4ef;
        background-image:
            radial-gradient(rgba(52, 211, 153, 0.24) 1px, transparent 1px),
            linear-gradient(
                125deg,
                #041510 0%,
                #063529 22%,
                #072b36 45%,
                #0d1b33 68%,
                #092e24 85%,
                #04130f 100%
            );
        background-size: 24px 24px, 280% 280%;
        animation: ecoGradientFlow 12s ease-in-out infinite;
    }

    [data-testid="stAppViewContainer"],
    [data-testid="stHeader"] {
        background: transparent !important;
    }

    [data-testid="stSidebar"] {
        background-color: rgba(6, 15, 20, 0.90) !important;
        border-right: 1px solid rgba(52, 211, 153, 0.22);
    }

    .block-container {
        padding-top: 1.65rem;
        padding-bottom: 3.5rem;
        max-width: 1260px;
    }

    /* Hero Banner */
    .hero-banner {
        position: relative;
        overflow: hidden;
        background: linear-gradient(125deg, rgba(6, 78, 59, 0.92) 0%, rgba(15, 118, 110, 0.88) 52%, rgba(14, 116, 144, 0.88) 100%);
        color: #ffffff;
        border-radius: 1.25rem;
        padding: 1.85rem 2.15rem;
        margin-bottom: 1.35rem;
        box-shadow: 0 16px 36px -8px rgba(0, 0, 0, 0.55);
        border: 1px solid rgba(52, 211, 153, 0.42);
    }
    .hero-banner::before {
        content: "";
        position: absolute;
        top: -45%;
        right: -8%;
        width: 340px;
        height: 340px;
        border-radius: 50%;
        background: radial-gradient(circle, rgba(52, 211, 153, 0.30) 0%, transparent 70%);
        pointer-events: none;
    }
    .hero-banner::after {
        content: "♻️";
        position: absolute;
        right: 2.2rem;
        bottom: -0.6rem;
        font-size: 5.8rem;
        opacity: 0.16;
        transform: rotate(-14deg);
        pointer-events: none;
    }
    .hero-meta-row {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 0.5rem;
        margin-bottom: 0.65rem;
    }
    .hero-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        background: rgba(255, 255, 255, 0.14);
        backdrop-filter: blur(6px);
        border: 1px solid rgba(255, 255, 255, 0.28);
        color: #a7f3d0;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        padding: 0.24rem 0.75rem;
        border-radius: 999px;
    }
    .hero-title-row {
        display: flex;
        align-items: baseline;
        flex-wrap: wrap;
        gap: 0.85rem;
        margin-bottom: 0.35rem;
    }
    .hero-title {
        font-size: 2.25rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.025em;
        color: #ffffff;
    }
    .hero-tagline {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.95rem;
        font-weight: 700;
        color: #6ee7b7;
        letter-spacing: 0.04em;
    }
    .hero-subtitle {
        font-size: 0.98rem;
        color: #d1fae5;
        margin: 0;
        max-width: 780px;
        line-height: 1.52;
    }

    /* Section Header Pills */
    .section-header {
        display: flex;
        align-items: center;
        gap: 0.55rem;
        font-size: 1.08rem;
        font-weight: 700;
        color: #ecfdf5;
        margin-bottom: 0.85rem;
        padding-bottom: 0.45rem;
        border-bottom: 2px solid rgba(52, 211, 153, 0.28);
    }
    .step-badge {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 1.6rem;
        height: 1.6rem;
        border-radius: 0.5rem;
        background: linear-gradient(135deg, #10b981, #0d9488);
        color: white;
        font-size: 0.8rem;
        font-weight: 800;
        box-shadow: 0 3px 10px rgba(16, 185, 129, 0.35);
    }

    /* Info & Objective Cards */
    .info-grid {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 1rem;
        margin: 0.85rem 0 1.4rem 0;
    }
    .info-card {
        background: rgba(10, 22, 28, 0.76);
        backdrop-filter: blur(8px);
        border: 1px solid rgba(52, 211, 153, 0.28);
        border-radius: 1rem;
        padding: 1.15rem 1.25rem;
        box-shadow: 0 8px 24px -8px rgba(0, 0, 0, 0.45);
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .info-card:hover {
        transform: translateY(-3px);
        border-color: rgba(52, 211, 153, 0.6);
    }
    .info-card-icon {
        font-size: 1.55rem;
        margin-bottom: 0.4rem;
    }
    .info-card-title {
        font-size: 1rem;
        font-weight: 700;
        margin-bottom: 0.35rem;
        color: #34d399;
    }
    .info-card-body {
        font-size: 0.88rem;
        line-height: 1.52;
        color: #d1fae5;
        opacity: 0.92;
    }

    /* 6-Stage Architecture Pipeline */
    .pipeline-grid {
        display: grid;
        grid-template-columns: repeat(6, 1fr);
        gap: 0.65rem;
        margin: 0.85rem 0 1.4rem 0;
    }
    .pipeline-step {
        background: linear-gradient(155deg, rgba(16, 185, 129, 0.14), rgba(6, 182, 212, 0.08));
        border: 1px solid rgba(52, 211, 153, 0.32);
        border-radius: 0.85rem;
        padding: 0.85rem 0.85rem;
    }
    .pipeline-num {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.68rem;
        font-weight: 700;
        color: #22d3ee;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-bottom: 0.2rem;
    }
    .pipeline-title {
        font-weight: 800;
        font-size: 0.84rem;
        color: #ecfdf5;
        margin-bottom: 0.25rem;
        letter-spacing: 0.01em;
    }
    .pipeline-desc {
        font-size: 0.77rem;
        line-height: 1.4;
        color: #cbd5e1;
    }

    /* Validation Benchmark Cards */
    .bench-grid {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 0.9rem;
        margin-bottom: 1rem;
    }
    .bench-card {
        background: linear-gradient(145deg, rgba(16, 185, 129, 0.16), rgba(8, 22, 28, 0.85));
        border: 1px solid rgba(52, 211, 153, 0.35);
        border-left: 5px solid #10b981;
        border-radius: 0.9rem;
        padding: 1rem 1.2rem;
    }
    .bench-score {
        font-family: 'JetBrains Mono', monospace;
        font-size: 1.85rem;
        font-weight: 800;
        color: #34d399;
        line-height: 1.1;
    }
    .bench-label {
        font-size: 0.92rem;
        font-weight: 700;
        color: #ecfdf5;
        margin-top: 0.25rem;
    }
    .bench-sub {
        font-size: 0.8rem;
        color: #94a3b8;
        margin-top: 0.15rem;
    }

    /* Team Roster Cards */
    .team-grid {
        display: grid;
        grid-template-columns: repeat(5, 1fr);
        gap: 0.7rem;
        margin: 0.75rem 0 1.25rem 0;
    }
    .team-card {
        background: rgba(10, 22, 28, 0.78);
        border: 1px solid rgba(52, 211, 153, 0.25);
        border-radius: 0.8rem;
        padding: 0.8rem 0.85rem;
        text-align: center;
    }
    .team-name {
        font-weight: 700;
        font-size: 0.85rem;
        color: #ecfdf5;
        line-height: 1.3;
    }
    .team-roll {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.74rem;
        color: #34d399;
        margin-top: 0.25rem;
    }

    /* Result summary callout */
    .big-summary {
        position: relative;
        font-size: 1.05rem;
        font-weight: 600;
        line-height: 1.55;
        color: #ecfdf5;
        padding: 1.15rem 1.35rem 1.15rem 1.5rem;
        border-radius: 0.9rem;
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.18) 0%, rgba(6, 182, 212, 0.12) 100%);
        border: 1px solid rgba(52, 211, 153, 0.38);
        border-left: 6px solid #10b981;
        box-shadow: 0 8px 22px -6px rgba(0, 0, 0, 0.4);
        margin-bottom: 1.25rem;
    }

    /* Custom Colorful KPI Cards */
    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 0.85rem;
        margin-bottom: 1.35rem;
    }
    .kpi-card {
        border-radius: 0.9rem;
        padding: 0.95rem 1.05rem;
        border: 1px solid rgba(255, 255, 255, 0.12);
        transition: transform 0.18s ease, box-shadow 0.18s ease;
    }
    .kpi-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 24px -6px rgba(0, 0, 0, 0.45);
    }
    .kpi-emerald {
        background: linear-gradient(145deg, rgba(16, 185, 129, 0.20), rgba(6, 24, 20, 0.82));
        border-color: rgba(52, 211, 153, 0.38);
    }
    .kpi-cyan {
        background: linear-gradient(145deg, rgba(6, 182, 212, 0.20), rgba(7, 22, 30, 0.82));
        border-color: rgba(34, 211, 238, 0.38);
    }
    .kpi-amber {
        background: linear-gradient(145deg, rgba(245, 158, 11, 0.20), rgba(26, 20, 10, 0.82));
        border-color: rgba(251, 191, 36, 0.38);
    }
    .kpi-label {
        font-size: 0.74rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #cbd5e1;
        margin-bottom: 0.3rem;
    }
    .kpi-value {
        font-family: 'JetBrains Mono', monospace;
        font-size: 1.48rem;
        font-weight: 700;
        line-height: 1.2;
    }
    .kpi-emerald .kpi-value { color: #34d399; }
    .kpi-cyan .kpi-value { color: #22d3ee; }
    .kpi-amber .kpi-value { color: #fbbf24; }

    /* Priority & Category Badges */
    .badge {
        display: inline-flex;
        align-items: center;
        gap: 0.3rem;
        padding: 0.22rem 0.7rem;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 700;
        color: white;
        white-space: nowrap;
        letter-spacing: 0.02em;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.25);
    }
    .badge-high { background: linear-gradient(135deg, #10b981, #047857); }
    .badge-moderate { background: linear-gradient(135deg, #f59e0b, #b45309); }
    .badge-low { background: linear-gradient(135deg, #64748b, #475569); }
    .badge-none { background: linear-gradient(135deg, #94a3b8, #64748b); }

    .pathway-pill {
        display: inline-block;
        padding: 0.18rem 0.6rem;
        border-radius: 0.45rem;
        font-size: 0.78rem;
        font-weight: 600;
    }
    .pathway-recycle {
        background-color: rgba(6, 182, 212, 0.22);
        color: #67e8f9;
        border: 1px solid rgba(34, 211, 238, 0.35);
    }
    .pathway-compost {
        background-color: rgba(16, 185, 129, 0.22);
        color: #6ee7b7;
        border: 1px solid rgba(52, 211, 153, 0.35);
    }

    /* Impact Table */
    .impact-table {
        width: 100%;
        border-collapse: separate;
        border-spacing: 0;
        background-color: rgba(8, 18, 24, 0.78);
        color: #e6f4ef;
        border: 1px solid rgba(52, 211, 153, 0.30);
        border-radius: 0.85rem;
        overflow: hidden;
        font-size: 0.9rem;
        box-shadow: 0 6px 18px -4px rgba(0, 0, 0, 0.35);
        margin-bottom: 1.25rem;
    }
    .impact-table thead th {
        background: linear-gradient(90deg, rgba(16, 185, 129, 0.24), rgba(6, 182, 212, 0.18));
        text-align: left;
        font-weight: 700;
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: #a7f3d0;
        padding: 0.75rem 0.9rem;
        border-bottom: 1px solid rgba(52, 211, 153, 0.32);
    }
    .impact-table td {
        padding: 0.68rem 0.9rem;
        vertical-align: middle;
    }
    .impact-table tbody tr:nth-child(even) {
        background-color: rgba(16, 185, 129, 0.05);
    }
    .impact-table tbody tr:not(:last-child) td {
        border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    }
    .impact-table tbody tr:hover {
        background-color: rgba(16, 185, 129, 0.14);
    }
    .mono-num {
        font-family: 'JetBrains Mono', monospace;
        font-weight: 600;
        font-size: 0.85rem;
        color: #6ee7b7;
    }

    /* Primary Button Gradient Override */
    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #10b981 0%, #0d9488 50%, #0891b2 100%);
        border: none;
        color: white;
        font-weight: 700;
        letter-spacing: 0.02em;
        padding: 0.65rem 1.25rem;
        border-radius: 0.75rem;
        box-shadow: 0 6px 18px -4px rgba(16, 185, 129, 0.5);
        transition: all 0.2s ease;
    }
    div.stButton > button[kind="primary"]:hover {
        transform: translateY(-1px);
        box-shadow: 0 10px 24px -4px rgba(16, 185, 129, 0.65);
    }

    /* Sidebar Brand & History Cards */
    .sidebar-brand {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.18), rgba(6, 182, 212, 0.14));
        border: 1px solid rgba(52, 211, 153, 0.32);
        border-radius: 0.85rem;
        padding: 0.85rem 1rem;
        margin-bottom: 1rem;
        text-align: center;
    }
    .sidebar-brand-title {
        font-weight: 800;
        font-size: 1.1rem;
        color: #34d399;
        margin: 0;
    }
    .sidebar-brand-sub {
        font-size: 0.74rem;
        color: #cbd5e1;
        margin: 0.2rem 0 0 0;
    }

    .history-card {
        padding: 0.65rem 0.8rem;
        border-radius: 0.65rem;
        background: linear-gradient(90deg, rgba(16, 185, 129, 0.12), rgba(6, 182, 212, 0.06));
        border: 1px solid rgba(52, 211, 153, 0.26);
        border-left: 4px solid #10b981;
        margin-bottom: 0.6rem;
        font-size: 0.82rem;
        color: #e6f4ef;
        line-height: 1.38;
    }
    .history-card.bill {
        background: linear-gradient(90deg, rgba(6, 182, 212, 0.14), rgba(139, 92, 246, 0.06));
        border-color: rgba(34, 211, 238, 0.28);
        border-left-color: #22d3ee;
    }
    .history-tag {
        font-size: 0.68rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #34d399;
        display: block;
        margin-bottom: 0.2rem;
    }
    .history-card.bill .history-tag {
        color: #22d3ee;
    }

    /* Empty State Feature Cards */
    .empty-hero {
        border: 1.5px dashed rgba(52, 211, 153, 0.42);
        border-radius: 1rem;
        padding: 1.85rem 1.5rem;
        background: rgba(10, 22, 28, 0.72);
        text-align: center;
        color: #e6f4ef;
    }
    .feature-pills {
        display: flex;
        justify-content: center;
        gap: 0.65rem;
        flex-wrap: wrap;
        margin-top: 1rem;
    }
    .feature-pill {
        background: rgba(16, 185, 129, 0.16);
        border: 1px solid rgba(52, 211, 153, 0.34);
        color: #a7f3d0;
        padding: 0.35rem 0.75rem;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 600;
    }

    @media (max-width: 1024px) {
        .pipeline-grid {
            grid-template-columns: repeat(3, 1fr);
        }
        .team-grid {
            grid-template-columns: repeat(2, 1fr);
        }
    }
    @media (max-width: 768px) {
        .info-grid, .pipeline-grid, .bench-grid, .kpi-grid, .team-grid {
            grid-template-columns: 1fr;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------------------------------- secrets & LCA data loaders
def _get_api_key() -> Optional[str]:
    """Retrieve GEMINI_API_KEY from st.secrets, falling back to environment variables."""
    try:
        if "GEMINI_API_KEY" in st.secrets:
            val = str(st.secrets["GEMINI_API_KEY"]).strip()
            if val:
                return val
    except Exception:
        pass

    env_val = os.environ.get("GEMINI_API_KEY", "").strip()
    return env_val or None


# Unit conversion constants matching lca.py (US short ton -> kg, million BTU -> kWh)
KG_PER_SHORT_TON = 907.18474
KWH_PER_MILLION_BTU = 293.07107
KWH_PER_MJ = 0.27777778


def _infer_category(key: str, entry: dict) -> str:
    if entry.get("pathway") == "composting" or "composting" in key:
        return "Organics & Composting"
    if any(k in key for k in ("aluminum", "steel", "metal")):
        return "Metals"
    if any(k in key for k in ("hdpe", "pet", "ldpe", "pp", "pvc", "plastic")):
        return "Plastics"
    if any(k in key for k in ("paper", "newspaper", "corrugated")):
        return "Paper & Cardboard"
    if any(k in key for k in ("cpu", "display", "electronics", "peripherals", "hard_copy")):
        return "E-Waste & Electronics"
    if "battery" in key:
        return "Batteries"
    if "glass" in key:
        return "Glass"
    return "Other Materials"


@st.cache_data
def _load_lca_database() -> tuple[dict, pd.DataFrame]:
    """Load lca_factors.json from disk and normalize EPA WARM + direct factors to per-kg units."""
    candidates = [
        Path(__file__).resolve().parent / "lca_factors.json",
        Path(__file__).resolve().parent / "ecoscan" / "lca_factors.json",
        Path.cwd() / "lca_factors.json",
    ]
    raw_data: dict = {}
    for p in candidates:
        if p.exists():
            raw_data = json.loads(p.read_text(encoding="utf-8"))
            break

    sources_map = raw_data.get("sources", {})
    materials = raw_data.get("materials", {})
    rows = []

    for key, mat in materials.items():
        label = mat.get("label", key.replace("_", " ").title())
        pathway = mat.get("pathway", "recycling").capitalize()
        category = _infer_category(key, mat)

        co2_saved_kg_per_kg: Optional[float] = None
        energy_saved_kwh_per_kg: Optional[float] = None
        source_code = ""
        note = ""

        if "ghg" in mat and mat["ghg"]:
            net_mt = mat["ghg"].get("net")
            if net_mt is not None:
                co2_saved_kg_per_kg = round((-float(net_mt) * 1000.0) / KG_PER_SHORT_TON, 3)
            source_code = mat["ghg"].get("source", "")

        if "energy" in mat and mat["energy"]:
            en = mat["energy"]
            v_tot = float(en["virgin"].get("process", 0.0)) + float(en["virgin"].get("transport", 0.0))
            r_tot = float(en["recycled"].get("process", 0.0)) + float(en["recycled"].get("transport", 0.0))
            saved_mmbtu_per_ton = v_tot - r_tot
            energy_saved_kwh_per_kg = round(
                (saved_mmbtu_per_ton * KWH_PER_MILLION_BTU) / KG_PER_SHORT_TON, 3
            )

        if "direct" in mat and mat["direct"]:
            d = mat["direct"]
            source_code = d.get("source", source_code)
            note = d.get("note", "")
            if d.get("co2e_saved_kg_per_kg") is not None:
                co2_saved_kg_per_kg = round(float(d["co2e_saved_kg_per_kg"]), 3)
            elif d.get("virgin_mtco2e_per_short_ton") is not None and d.get("recycling_kg_co2e_per_kg") is not None:
                virgin_kg_per_kg = (float(d["virgin_mtco2e_per_short_ton"]) * 1000.0) / KG_PER_SHORT_TON
                co2_saved_kg_per_kg = round(virgin_kg_per_kg - float(d["recycling_kg_co2e_per_kg"]), 3)

            if d.get("energy_saved_mj_per_kg") is not None:
                energy_saved_kwh_per_kg = round(float(d["energy_saved_mj_per_kg"]) * KWH_PER_MJ, 3)

        source_name = sources_map.get(source_code, {}).get("name", source_code or "—")

        rows.append(
            {
                "Key": key,
                "Material": label,
                "Category": category,
                "Pathway": pathway,
                "CO2e Saved (kg / kg)": co2_saved_kg_per_kg,
                "Energy Saved (kWh / kg)": energy_saved_kwh_per_kg,
                "Reference Source": source_name,
                "Notes": note,
            }
        )

    df = pd.DataFrame(rows)
    if not df.empty:
        df = df.sort_values(by="CO2e Saved (kg / kg)", ascending=False, na_position="last").reset_index(drop=True)
    return raw_data, df


# --------------------------------------------------------------------------- session state
if "history" not in st.session_state:
    st.session_state.history = []  # list of {"summary": str, "kind": str}, most recent first


def _record_history(result: ScanResult) -> None:
    st.session_state.history.insert(0, {"summary": result.summary, "kind": result.kind})
    st.session_state.history = st.session_state.history[:5]


# --------------------------------------------------------------------------- demo samples
def _by_category(items: list[WasteItem]) -> dict:
    """Items and total estimated mass per category — the same aggregation analyze_image does."""
    out: dict = {}
    for it in items:
        d = out.setdefault(it.category, {"items": 0.0, "estimated_mass_g": 0.0})
        d["items"] += it.quantity
        if it.estimated_mass_g:
            d["estimated_mass_g"] += it.estimated_mass_g * it.quantity
    return out


def _impact_tail(summary: str, result: ScanResult) -> str:
    """Append the same kind of impact/footprint sentence analyze_image adds, from real computed numbers."""
    if result.footprint:
        summary += (
            f" About {result.footprint.kg_co2:.0f} kg CO2 from the grid at "
            f"{result.footprint.grid_kg_co2_per_kwh:g} kg/kWh (CEA)."
        )
    if result.impact and result.impact.total_co2e_saved_kg > 0:
        im = result.impact
        e = f" and {im.total_energy_saved_kwh:.2f} kWh" if im.total_energy_saved_kwh else ""
        summary += f" Recycling instead of making new could save about {im.total_co2e_saved_kg:.2f} kg CO2e{e}."
    return summary


def _demo_pet_bottle() -> ScanResult:
    item = WasteItem(
        name="crushed PET water bottle",
        evidence="clear ridged plastic, #1 resin triangle, ridged body",
        material_detail="PET",
        category="plastic",
        disposal="recycle",
        condition="crushed",
        waste_state="discarded",
        quantity=1,
        estimated_mass_g=25,
        confidence=0.95,
    )
    report = WasteReport(
        scene_summary="A single crushed PET water bottle on a table.",
        items=[item],
        primary_category="plastic",
        by_category=_by_category([item]),
    )
    result = ScanResult(
        kind="waste",
        waste=report,
        impact=assess_waste(report),
        summary="Found crushed PET water bottle (plastic).",
        route_reason="Bundled demo sample.",
        model="demo",
    )
    result.summary = _impact_tail(result.summary, result)
    return result


def _demo_old_laptop() -> ScanResult:
    item = WasteItem(
        name="old laptop",
        evidence="keyboard, aluminium lid, scratched screen",
        material_detail="aluminium and plastic",
        category="e_waste",
        disposal="e_waste_drop_off",
        condition="worn, no longer used",
        waste_state="discarded",
        quantity=1,
        estimated_mass_g=2000,
        confidence=0.85,
    )
    report = WasteReport(
        scene_summary="An old laptop sitting on a desk.",
        items=[item],
        primary_category="e_waste",
        by_category=_by_category([item]),
    )
    result = ScanResult(
        kind="waste",
        waste=report,
        impact=assess_waste(report),
        summary="Found old laptop (e_waste).",
        route_reason="Bundled demo sample.",
        model="demo",
    )
    result.summary = _impact_tail(result.summary, result)
    return result


def _demo_electricity_bill() -> ScanResult:
    bill = BillFields(
        bill_type="electricity",
        provider="Sample Electricity Board",
        bill_date="2020-01-17",
        due_date="2020-01-27",
        period_from="2019-12-01",
        period_to="2019-12-31",
        units_consumed=379,
        unit="kWh",
        total_amount_due=2837.58,
        currency="INR",
    )
    footprint = assess_bill(bill)
    result = ScanResult(
        kind="utility_bill",
        bill=bill,
        footprint=footprint,
        summary=(
            f"Electricity bill: {bill.units_consumed:g} kWh, total "
            f"{bill.total_amount_due:g} {bill.currency}, due {bill.due_date}."
        ),
        route_reason="Bundled demo sample.",
        model="demo",
    )
    result.summary = _impact_tail(result.summary, result)
    return result


def scan_with_backend(image, backend):
    """Run analyze_image and turn any exception into a plain message instead of a traceback.

    Returns (result, error_message); exactly one of the two is None.
    """
    try:
        return analyze_image(image, backend=backend), None
    except Exception as e:
        return None, str(e)


DEMO_SAMPLES = {
    "🍶 PET bottle (waste)": _demo_pet_bottle,
    "💻 Old laptop (e-waste)": _demo_old_laptop,
    "⚡ Electricity bill: 379 kWh, 2837.58 INR": _demo_electricity_bill,
}

# --------------------------------------------------------------------------- sidebar
configured_key = _get_api_key()
lca_raw, lca_df = _load_lca_database()

with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-brand">
            <p class="sidebar-brand-title">🌿 EcoScan Studio</p>
            <p class="sidebar-brand-sub">NIT Trichy · ENIR11 · Group 09</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("##### ⚙️ Engine Settings")
    if configured_key:
        st.success("API key active via `st.secrets`", icon="🔐")
    else:
        st.warning("`GEMINI_API_KEY` missing in `st.secrets`", icon="⚠️")

    model_name = st.text_input("Vision model", value="gemini-3.5-flash-lite")
    demo_mode = st.toggle("Demo mode (offline samples)", value=not bool(configured_key))

    demo_choice = None
    if demo_mode:
        demo_choice = st.selectbox("Sample scenario", list(DEMO_SAMPLES.keys()))

    st.divider()
    header_col, clear_col = st.columns([3, 1.2])
    header_col.markdown("##### 🕒 History")
    if st.session_state.history and clear_col.button("Clear", use_container_width=True):
        st.session_state.history = []
        st.rerun()

    if not st.session_state.history:
        st.caption("No scans recorded yet.")
    else:
        for h in st.session_state.history:
            is_bill = h["kind"] == "utility_bill"
            card_cls = "history-card bill" if is_bill else "history-card"
            icon = "⚡" if is_bill else "♻️"
            kind_label = h["kind"].replace("_", " ")
            st.markdown(
                f'<div class="{card_cls}">'
                f'<span class="history-tag">{icon} {kind_label}</span>'
                f'{h["summary"]}'
                f"</div>",
                unsafe_allow_html=True,
            )


# --------------------------------------------------------------------------- hero header
st.markdown(
    """
    <div class="hero-banner">
        <div class="hero-meta-row">
            <span class="hero-pill">🏛️ NIT Tiruchirappalli · Dept. of Energy & Environment</span>
            <span class="hero-pill">📘 ENIR11 · Group 09</span>
        </div>
        <div class="hero-title-row">
            <div class="hero-title">EcoScan</div>
            <div class="hero-tagline">Scan. Understand. Act.</div>
        </div>
        <p class="hero-subtitle">
            A Smart Platform for Environmental Impact & Recycling — upload waste photos or electricity bills
            to identify materials, verify consumption fields, and estimate recycling benefits and grid CO₂ emissions.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------------------------------- top-level navigation tabs
scanner_tab, about_tab, materials_tab = st.tabs(
    ["🔍 Live Scanner", "📖 About, Architecture & Results", "📊 Materials & LCA Factors"]
)


# --------------------------------------------------------------------------- display helpers
def _badge(tier: str) -> str:
    cls = {"high": "badge-high", "moderate": "badge-moderate", "low": "badge-low"}.get(tier, "badge-none")
    dot = {"high": "●", "moderate": "◐", "low": "○"}.get(tier, "•")
    label = tier.capitalize() if tier else "N/A"
    return f'<span class="badge {cls}">{dot} {label}</span>'


def _kpi_row(cards: list[tuple[str, str, str]]) -> None:
    """Render a 3-column row of tinted KPI cards: (theme_class, label, value)."""
    html_cards = "".join(
        f'<div class="kpi-card {theme}">'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f"</div>"
        for theme, label, value in cards
    )
    st.markdown(f'<div class="kpi-grid">{html_cards}</div>', unsafe_allow_html=True)


def _render_waste(result: ScanResult) -> None:
    report = result.waste
    impact = result.impact

    if impact is not None:
        item_count = int(sum(it.quantity for it in report.items)) if report and report.items else 0
        _kpi_row(
            [
                ("kpi-emerald", "🌍 Est. CO2e Saved", f"{impact.total_co2e_saved_kg:.2f} kg"),
                ("kpi-cyan", "⚡ Est. Energy Saved", f"{impact.total_energy_saved_kwh:.2f} kWh"),
                ("kpi-amber", "📦 Items Identified", f"{item_count}"),
            ]
        )

    st.markdown("##### 🗂️ Identified Waste Items")
    if not report or not report.items:
        st.caption("No items were found in this image.")
        return

    items_df = pd.DataFrame(
        [
            {
                "Item": it.name,
                "Material": it.material_detail or "—",
                "Category": it.category.replace("_", " ").title(),
                "Disposal Route": it.disposal.replace("_", " ").title() if getattr(it, "disposal", None) else "—",
                "Qty": it.quantity,
                "Est. Mass (g)": it.estimated_mass_g if it.estimated_mass_g is not None else "—",
                "Confidence": f"{it.confidence:.0%}",
            }
            for it in report.items
        ]
    )
    st.dataframe(items_df, hide_index=True, use_container_width=True)

    st.markdown("##### ♻️ Recycling & Composting Assessment")
    if impact is None:
        st.caption("No impact could be computed.")
        return

    rows = []
    for it in impact.items:
        is_compost = it.pathway == "composting"
        pathway_html = (
            '<span class="pathway-pill pathway-compost">🌱 Composting</span>'
            if is_compost
            else '<span class="pathway-pill pathway-recycle">♻️ Recycling</span>'
        )
        if it.status == "computed":
            co2 = f'<span class="mono-num">{it.co2e_saved_kg:.2f} kg</span>'
            energy = (
                f'<span class="mono-num">{it.energy_saved_kwh:.2f} kWh</span>'
                if it.energy_saved_kwh is not None
                else "—"
            )
        else:
            reason = it.note or it.verdict or "no estimate"
            co2 = f"— ({reason})"
            energy = "—"
        rows.append(
            f"<tr>"
            f"<td><strong>{it.name}</strong></td>"
            f"<td>{pathway_html}</td>"
            f"<td>{_badge(it.worth_recycling)}</td>"
            f"<td>{it.verdict}</td>"
            f"<td>{co2}</td>"
            f"<td>{energy}</td>"
            f"</tr>"
        )
    table_html = (
        '<table class="impact-table"><thead><tr>'
        "<th>Item</th><th>Pathway</th><th>Priority</th><th>Guidance</th>"
        "<th>Est. CO2e Saved</th><th>Est. Energy Saved</th></tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table>"
    )
    st.markdown(table_html, unsafe_allow_html=True)

    chart_items = [it for it in impact.items if it.status == "computed" and it.co2e_saved_kg is not None]
    if len(chart_items) > 1:
        st.markdown("##### 📊 CO2e Saved Breakdown")
        chart_df = pd.DataFrame(
            {
                "Item": [it.name for it in chart_items],
                "CO2e saved (kg)": [it.co2e_saved_kg for it in chart_items],
            }
        ).set_index("Item")
        st.bar_chart(chart_df, color="#10b981")


def _render_bill(result: ScanResult) -> None:
    bill = result.bill
    fp = result.footprint

    if fp is not None:
        daily = f"{fp.kg_co2_per_day:.2f} kg/d" if fp.kg_co2_per_day is not None else "—"
        _kpi_row(
            [
                ("kpi-cyan", "⚡ Units Consumed", f"{fp.kwh:g} kWh"),
                ("kpi-emerald", "🌫️ Est. Grid CO₂", f"{fp.kg_co2:.1f} kg CO₂"),
                ("kpi-amber", "📅 Daily Rate", daily),
            ]
        )
    elif result.footprint_reason:
        st.info(result.footprint_reason)

    st.markdown("##### 🧾 Key Bill Details")
    if bill is None:
        st.caption("No bill data could be read.")
    else:
        raw = bill.model_dump(exclude_none=True)
        rows: list[dict[str, str]] = []

        if "bill_type" in raw:
            rows.append({"Field": "Bill Type", "Value": str(raw["bill_type"]).replace("_", " ").title()})
        if "provider" in raw:
            rows.append({"Field": "Provider", "Value": str(raw["provider"])})
        if "units_consumed" in raw:
            unit = raw.get("unit", "")
            rows.append({"Field": "Consumption", "Value": f"{raw['units_consumed']:g} {unit}".strip()})
        if "total_amount_due" in raw:
            currency = raw.get("currency", "")
            rows.append({"Field": "Total Amount Due", "Value": f"{raw['total_amount_due']:g} {currency}".strip()})
        if "period_from" in raw or "period_to" in raw:
            p_from = raw.get("period_from", "—")
            p_to = raw.get("period_to", "—")
            rows.append({"Field": "Billing Period", "Value": f"{p_from} → {p_to}"})
        if "bill_date" in raw:
            rows.append({"Field": "Bill Date", "Value": str(raw["bill_date"])})
        if "due_date" in raw:
            rows.append({"Field": "Due Date", "Value": str(raw["due_date"])})

        if rows:
            st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
        else:
            st.caption("No core bill fields were detected.")

        if bill.illegible:
            st.caption("Illegible fields on bill: " + ", ".join(bill.illegible))

    st.markdown("##### 🛡️ Bill Verification & OCR Checks")
    icons = {"ok": "✅", "warn": "⚠️", "fail": "❌", "unverified": "❓", "skipped": "➖"}
    if not result.checks:
        st.caption("No verification checks were run for this bill (demo sample).")
    else:
        for c in result.checks:
            st.markdown(f"{icons.get(c.status, '')} **{c.name}** — {c.detail}")


def render_result(result: ScanResult) -> None:
    st.markdown(
        '<div class="section-header"><span class="step-badge">2</span> Environmental Impact Report</div>',
        unsafe_allow_html=True,
    )
    st.markdown(f'<div class="big-summary">{result.summary}</div>', unsafe_allow_html=True)

    if result.needs_review:
        reasons = "\n".join(f"- {r}" for r in result.review_reasons)
        st.warning("Flagged for manual review:\n" + reasons if reasons else "Flagged for manual review.")

    if result.kind == "waste":
        _render_waste(result)
    elif result.kind == "utility_bill":
        _render_bill(result)
    else:
        st.info("This image does not appear to be a supported waste item or utility bill.")

    st.write("")
    with st.expander("📐 Formulas, Assumptions & Caveats"):
        st.markdown(
            "- **Estimated Material Mass** = AI-estimated mass per item × Quantity\n"
            "- **CO₂e Benefit** = Estimated material mass × Applicable EPA WARM / project saving factor\n"
            "- **Energy Benefit** = Estimated material mass × Applicable energy-saving factor (where available)\n"
            "- **Electricity CO₂** = Units consumed (kWh) × CEA grid emission factor (`0.710 kg CO₂/kWh`)\n"
            "- *Note: Results are indicative estimates based on image-estimated mass and reference factors, not laboratory measurements.*"
        )
        if result.impact:
            if result.impact.sources:
                st.markdown("**Sources**")
                for s in result.impact.sources:
                    st.markdown(f"- {s}")
            if result.impact.caveats:
                st.markdown("**Caveats**")
                for cv in result.impact.caveats:
                    st.markdown(f"- {cv}")
        if result.footprint:
            st.markdown(f"**Footprint source:** {result.footprint.source}")
            if result.footprint.notes:
                st.markdown("**Footprint notes**")
                for n in result.footprint.notes:
                    st.markdown(f"- {n}")

    with st.expander("🧾 Raw JSON Output"):
        st.json(result.to_dict())


# --------------------------------------------------------------------------- TAB 1: LIVE SCANNER
with scanner_tab:
    input_col, output_col = st.columns([1, 1.38], gap="large")

    with input_col:
        st.markdown(
            '<div class="section-header"><span class="step-badge">1</span> Capture or Upload Input</div>',
            unsafe_allow_html=True,
        )
        upload_tab, camera_tab = st.tabs(["📁 Upload Image", "📷 Live Webcam"])

        with upload_tab:
            uploaded = st.file_uploader(
                "Drop a waste photo or utility bill",
                type=["png", "jpg", "jpeg", "webp"],
                label_visibility="collapsed",
            )
            if uploaded is not None:
                st.image(uploaded, caption="Uploaded image", use_container_width=True)

        with camera_tab:
            photo = st.camera_input("Take a photo with your webcam", label_visibility="collapsed")
            if photo is not None:
                st.image(photo, caption="Captured image", use_container_width=True)

        if demo_mode:
            st.info(f"Demo mode active — scanning loads **{demo_choice}**.", icon="🧪")

        scan_clicked = st.button("✨ Analyze Image", type="primary", use_container_width=True)

    result: Optional[ScanResult] = None
    if scan_clicked:
        if demo_mode:
            with st.spinner("Loading demo sample..."):
                result = DEMO_SAMPLES[demo_choice]()
        else:
            image_source = photo if photo is not None else uploaded
            if image_source is None:
                with input_col:
                    st.warning("Upload a photo or capture one with the camera first.")
            elif not configured_key:
                with input_col:
                    st.error(
                        "Missing `GEMINI_API_KEY`. Add it to `.streamlit/secrets.toml` "
                        "or enable **Demo mode** in the sidebar."
                    )
            else:
                try:
                    backend = make_backend(
                        "gemini",
                        model_name.strip() or "gemini-3.5-flash-lite",
                        api_key=configured_key,
                    )
                except Exception as e:
                    with input_col:
                        st.error(f"Could not initialize model backend: {e}")
                else:
                    image = Image.open(image_source)
                    with st.spinner("Running vision recognition & LCA engine..."):
                        result, err = scan_with_backend(image, backend)
                    if err:
                        with input_col:
                            st.error(f"Scan failed: {err}")

        if result is not None:
            _record_history(result)
            st.session_state["last_result"] = result

    if result is None:
        result = st.session_state.get("last_result")

    with output_col:
        if result is not None:
            render_result(result)
        else:
            st.markdown(
                '<div class="section-header"><span class="step-badge">2</span> Environmental Impact Report</div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                """
                <div class="empty-hero">
                    <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">🌿🔍</div>
                    <div style="font-size: 1.12rem; font-weight: 700; margin-bottom: 0.35rem;">
                        Scan. Understand. Act.
                    </div>
                    <div style="font-size: 0.9rem; color: #cbd5e1; max-width: 450px; margin: 0 auto;">
                        Upload a waste photo or electricity bill on the left, or toggle
                        <strong>Demo mode</strong> in the sidebar to inspect sample audits.
                    </div>
                    <div class="feature-pills">
                        <span class="feature-pill">♻️ Waste Recognition & Disposal</span>
                        <span class="feature-pill">⚡ Bill Reading & CO₂</span>
                        <span class="feature-pill">📊 EPA WARM & CEA Factors</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )


# --------------------------------------------------------------------------- TAB 2: ABOUT, ARCHITECTURE & RESULTS
with about_tab:
    st.markdown(
        '<div class="section-header"><span class="step-badge">i</span> Abstract & Core Objectives</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="info-grid">
            <div class="info-card">
                <div class="info-card-icon">🎯</div>
                <div class="info-card-title">Problem & Motivation</div>
                <div class="info-card-body">
                    The environmental impact of everyday waste and household electricity use is rarely visible
                    at the moment of disposal or billing. EcoScan combines waste image analysis, bill reading,
                    and reference-based impact estimates into one streamlined workflow.
                </div>
            </div>
            <div class="info-card">
                <div class="info-card-icon">♻️</div>
                <div class="info-card-title">Waste Recognition & Guidance</div>
                <div class="info-card-body">
                    Identifies likely waste categories (plastic, paper, glass, metal, batteries, e-waste, and
                    organics), suggests appropriate disposal routes, estimates CO₂e and energy benefits, and
                    flags low-confidence predictions for user review.
                </div>
            </div>
            <div class="info-card">
                <div class="info-card-icon">⚡</div>
                <div class="info-card-title">Electricity Bill Auditing</div>
                <div class="info-card-body">
                    Extracts units consumed (kWh), billing period, and amount due from utility bills—with
                    optional <strong>Tesseract OCR</strong> text cross-checking—and computes grid emissions
                    using the configured <strong>CEA 0.710 kg CO₂/kWh</strong> factor.
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="section-header"><span class="step-badge">⚙</span> System Architecture (6-Stage Data Flow)</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="pipeline-grid">
            <div class="pipeline-step">
                <div class="pipeline-num">Stage 01</div>
                <div class="pipeline-title">SCAN</div>
                <div class="pipeline-desc">Accepts an uploaded waste photo, electricity bill image, or webcam capture.</div>
            </div>
            <div class="pipeline-step">
                <div class="pipeline-num">Stage 02</div>
                <div class="pipeline-title">PRE-PROCESS</div>
                <div class="pipeline-desc">Prepares image resolution and orientation for multimodal vision analysis.</div>
            </div>
            <div class="pipeline-step">
                <div class="pipeline-num">Stage 03</div>
                <div class="pipeline-title">IDENTIFY / READ</div>
                <div class="pipeline-desc">Classifies waste materials & mass or extracts bill fields (+ optional Tesseract OCR cross-check).</div>
            </div>
            <div class="pipeline-step">
                <div class="pipeline-num">Stage 04</div>
                <div class="pipeline-title">APPLY FACTORS</div>
                <div class="pipeline-desc">Matches items to EPA WARM v16/v13 recycling factors or CEA v21.0 grid emission baselines.</div>
            </div>
            <div class="pipeline-step">
                <div class="pipeline-num">Stage 05</div>
                <div class="pipeline-title">ESTIMATE IMPACT</div>
                <div class="pipeline-desc">Computes indicative CO₂e savings, energy recovery (kWh), or electricity carbon footprint.</div>
            </div>
            <div class="pipeline-step">
                <div class="pipeline-num">Stage 06</div>
                <div class="pipeline-title">DISPLAY RESULTS</div>
                <div class="pipeline-desc">Presents disposal guidance, verification checks, caveats, and confidence flags.</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Experimental validation metrics from poster
    st.markdown(
        '<div class="section-header"><span class="step-badge">✓</span> Evaluation Results on Labelled Test Images</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="bench-grid">
            <div class="bench-card">
                <div class="bench-score">96.6%</div>
                <div class="bench-label">28 / 29 Waste Photos Correct</div>
                <div class="bench-sub">Evaluated across 5 material classes · 4/4 flagged photos were correct</div>
            </div>
            <div class="bench-card">
                <div class="bench-score">100%</div>
                <div class="bench-label">30 / 30 Bill Fields Correct</div>
                <div class="bench-sub">Evaluated across 5 electricity bills × 6 key extracted fields</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    val_df = pd.DataFrame(
        [
            {"Material Class": "Cardboard", "Correct": 6, "Total": 6, "Accuracy (%)": 100.0},
            {"Material Class": "Glass", "Correct": 5, "Total": 5, "Accuracy (%)": 100.0},
            {"Material Class": "Metal", "Correct": 7, "Total": 7, "Accuracy (%)": 100.0},
            {"Material Class": "Paper", "Correct": 5, "Total": 5, "Accuracy (%)": 100.0},
            {"Material Class": "Plastic", "Correct": 5, "Total": 6, "Accuracy (%)": 83.3},
        ]
    )
    st.dataframe(
        val_df,
        hide_index=True,
        use_container_width=True,
        column_config={
            "Accuracy (%)": st.column_config.ProgressColumn(
                "Class Accuracy",
                format="%.1f%%",
                min_value=0,
                max_value=100,
            )
        },
    )
    st.caption(
        "Indicative benchmark on small test sets (1 unflagged plastic item misclassified as glass). "
        "EPA WARM factors reflect US-based averages and include source-model transport stages."
    )

    # Team Credits from Poster
    st.markdown(
        '<div class="section-header"><span class="step-badge">👥</span> Team EcoScan — Group 09 (First Year B.Tech CSE-A)</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="team-grid">
            <div class="team-card">
                <div class="team-name">Shoubhit Kammani</div>
                <div class="team-roll">106126123</div>
            </div>
            <div class="team-card">
                <div class="team-name">Krishna Nandan Jeevan Kumar</div>
                <div class="team-roll">106126063</div>
            </div>
            <div class="team-card">
                <div class="team-name">Evin Juby Issac</div>
                <div class="team-roll">106126039</div>
            </div>
            <div class="team-card">
                <div class="team-name">Mullapudi Tejas Sainadh</div>
                <div class="team-roll">106126079</div>
            </div>
            <div class="team-card">
                <div class="team-name">Ramchandra Vishwajeet Biradar</div>
                <div class="team-roll">106126109</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# --------------------------------------------------------------------------- TAB 3: MATERIALS & LCA FACTORS
with materials_tab:
    st.markdown(
        '<div class="section-header"><span class="step-badge">📊</span> Material Recycling & Composting Factors (<code>lca_factors.json</code>)</div>',
        unsafe_allow_html=True,
    )
    st.caption(
        "EPA WARM figures (originally reported per US short ton) are normalized to **kg CO₂e saved per kg** "
        "and **kWh saved per kg** of material diverted from landfill."
    )

    if lca_df.empty:
        st.warning("Could not locate `lca_factors.json` in the app directory.")
    else:
        valid_energy = lca_df["Energy Saved (kWh / kg)"].dropna()
        top_mat = lca_df.iloc[0]

        _kpi_row(
            [
                ("kpi-emerald", "📚 Supported Materials", f"{len(lca_df)} materials"),
                (
                    "kpi-cyan",
                    "🏆 Highest CO₂e Offset",
                    f"{top_mat['CO2e Saved (kg / kg)']:.2f} kg/kg",
                ),
                (
                    "kpi-amber",
                    "⚡ Max Energy Saved",
                    f"{valid_energy.max():.2f} kWh/kg" if not valid_energy.empty else "—",
                ),
            ]
        )

        # Interactive Quick Impact Simulator
        with st.expander("🧮 Interactive Material Impact Simulator", expanded=True):
            sim_c1, sim_c2, sim_c3 = st.columns([1.6, 1, 1.4])
            with sim_c1:
                sim_mat_name = st.selectbox("Select material", lca_df["Material"].tolist())
            with sim_c2:
                sim_mass_g = st.number_input("Item mass (grams)", min_value=1, max_value=100000, value=250, step=25)
            with sim_c3:
                sel_row = lca_df[lca_df["Material"] == sim_mat_name].iloc[0]
                mass_kg = sim_mass_g / 1000.0
                est_co2 = (
                    f"{sel_row['CO2e Saved (kg / kg)'] * mass_kg:.3f} kg CO₂e"
                    if pd.notna(sel_row["CO2e Saved (kg / kg)"])
                    else "N/A"
                )
                est_en = (
                    f"{sel_row['Energy Saved (kWh / kg)'] * mass_kg:.3f} kWh"
                    if pd.notna(sel_row["Energy Saved (kWh / kg)"])
                    else "Not in WARM"
                )
                st.metric(
                    label=f"Estimated Savings ({sim_mass_g} g · {sel_row['Pathway']})",
                    value=est_co2,
                    delta=f"Energy: {est_en}",
                )

        # Interactive filters & bar chart
        f_col1, f_col2, f_col3 = st.columns([1.4, 1.2, 1])
        with f_col1:
            categories = ["All Categories"] + sorted(lca_df["Category"].unique().tolist())
            selected_cat = st.selectbox("Filter by material category", categories)
        with f_col2:
            metric_choice = st.selectbox(
                "Chart metric",
                ["CO2e Saved (kg / kg)", "Energy Saved (kWh / kg)"],
            )
        with f_col3:
            search_q = st.text_input("Search material", placeholder="e.g., aluminum, PET, battery")

        filtered_df = lca_df.copy()
        if selected_cat != "All Categories":
            filtered_df = filtered_df[filtered_df["Category"] == selected_cat]
        if search_q.strip():
            q = search_q.strip().lower()
            filtered_df = filtered_df[
                filtered_df["Material"].str.lower().str.contains(q)
                | filtered_df["Category"].str.lower().str.contains(q)
            ]

        chart_df = filtered_df.dropna(subset=[metric_choice]).copy()
        if not chart_df.empty:
            chart_df = chart_df.sort_values(by=metric_choice, ascending=False)
            st.markdown(f"##### 📈 {metric_choice} by Material")
            chart_color = "#10b981" if "CO2e" in metric_choice else "#22d3ee"
            st.bar_chart(
                chart_df.set_index("Material")[[metric_choice]],
                color=chart_color,
                height=380,
            )
        else:
            st.info(f"No materials in the current filter have published **{metric_choice}** values.")

        st.markdown("##### 📋 Complete Reference Factors Table")
        display_cols = [
            "Material",
            "Category",
            "Pathway",
            "CO2e Saved (kg / kg)",
            "Energy Saved (kWh / kg)",
            "Reference Source",
            "Notes",
        ]
        st.dataframe(
            filtered_df[display_cols],
            hide_index=True,
            use_container_width=True,
            column_config={
                "CO2e Saved (kg / kg)": st.column_config.NumberColumn(format="%.3f kg"),
                "Energy Saved (kWh / kg)": st.column_config.NumberColumn(format="%.3f kWh"),
            },
        )

        gaps = lca_raw.get("not_available", {})
        if gaps:
            with st.expander("⚠️ Known Material Coverage Gaps & Limitations"):
                for g_key, g_desc in gaps.items():
                    st.markdown(f"- **{g_key.replace('_', ' ').title()}:** {g_desc}")