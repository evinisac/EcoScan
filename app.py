"""EcoScan demo app (Streamlit).

A thin UI over the ecoscan library: scan a waste photo or an electricity bill with a
vision LLM and show what it found, including the recycling / carbon-footprint impact.

Run:
    streamlit run app.py
"""
from __future__ import annotations

import os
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
    page_title="EcoScan — AI Waste & Carbon Auditor",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------------------------------------------------------- custom styling & decor
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600&display=swap');

    /* Botanical & Teal Design Tokens */
    :root {
        --eco-emerald: #10b981;
        --eco-forest: #059669;
        --eco-deep: #064e3b;
        --eco-teal: #0d9488;
        --eco-cyan: #06b6d4;
        --eco-amber: #f59e0b;
        --eco-coral: #f43f5e;
        --eco-violet: #8b5cf6;
    }

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* Subtle ambient dot-matrix & radial glow canvas */
    .stApp {
        background-image:
            radial-gradient(circle at 12% 8%, rgba(16, 185, 129, 0.09) 0%, transparent 38%),
            radial-gradient(circle at 88% 18%, rgba(6, 182, 212, 0.08) 0%, transparent 40%),
            radial-gradient(rgba(16, 185, 129, 0.14) 1px, transparent 1px);
        background-size: 100% 100%, 100% 100%, 24px 24px;
    }

    .block-container {
        padding-top: 1.75rem;
        padding-bottom: 3.5rem;
        max-width: 1240px;
    }

    /* Decorative Hero Banner with layered gradients & SVG botanical rings */
    .hero-banner {
        position: relative;
        overflow: hidden;
        background: linear-gradient(125deg, #064e3b 0%, #0f766e 52%, #0e7490 100%);
        color: #ffffff;
        border-radius: 1.25rem;
        padding: 1.85rem 2.15rem;
        margin-bottom: 1.65rem;
        box-shadow: 0 14px 32px -8px rgba(6, 78, 59, 0.35);
        border: 1px solid rgba(52, 211, 153, 0.35);
    }
    .hero-banner::before {
        content: "";
        position: absolute;
        top: -45%;
        right: -8%;
        width: 340px;
        height: 340px;
        border-radius: 50%;
        background: radial-gradient(circle, rgba(52, 211, 153, 0.28) 0%, transparent 70%);
        pointer-events: none;
    }
    .hero-banner::after {
        content: "♻️";
        position: absolute;
        right: 2.2rem;
        bottom: -0.6rem;
        font-size: 5.8rem;
        opacity: 0.14;
        transform: rotate(-14deg);
        pointer-events: none;
    }
    .hero-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        background: rgba(255, 255, 255, 0.15);
        backdrop-filter: blur(6px);
        border: 1px solid rgba(255, 255, 255, 0.28);
        color: #a7f3d0;
        font-size: 0.74rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        margin-bottom: 0.65rem;
    }
    .hero-title {
        font-size: 2.15rem;
        font-weight: 800;
        margin: 0 0 0.35rem 0;
        letter-spacing: -0.025em;
        color: #ffffff;
    }
    .hero-subtitle {
        font-size: 1rem;
        color: #d1fae5;
        margin: 0;
        max-width: 680px;
        line-height: 1.5;
    }

    /* Section Header Pills */
    .section-header {
        display: flex;
        align-items: center;
        gap: 0.55rem;
        font-size: 1.08rem;
        font-weight: 700;
        margin-bottom: 0.85rem;
        padding-bottom: 0.45rem;
        border-bottom: 2px solid rgba(16, 185, 129, 0.25);
    }
    .step-badge {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 1.55rem;
        height: 1.55rem;
        border-radius: 0.5rem;
        background: linear-gradient(135deg, #10b981, #0d9488);
        color: white;
        font-size: 0.82rem;
        font-weight: 800;
        box-shadow: 0 3px 8px rgba(16, 185, 129, 0.3);
    }

    /* Result summary callout */
    .big-summary {
        position: relative;
        font-size: 1.08rem;
        font-weight: 600;
        line-height: 1.55;
        padding: 1.15rem 1.35rem 1.15rem 1.5rem;
        border-radius: 0.9rem;
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.14) 0%, rgba(6, 182, 212, 0.09) 100%);
        border: 1px solid rgba(16, 185, 129, 0.32);
        border-left: 6px solid #10b981;
        box-shadow: 0 6px 18px -6px rgba(16, 185, 129, 0.18);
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
        border: 1px solid rgba(128, 128, 128, 0.18);
        transition: transform 0.18s ease, box-shadow 0.18s ease;
    }
    .kpi-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px -6px rgba(0, 0, 0, 0.12);
    }
    .kpi-emerald {
        background: linear-gradient(145deg, rgba(16, 185, 129, 0.16), rgba(5, 150, 105, 0.05));
        border-color: rgba(16, 185, 129, 0.35);
    }
    .kpi-cyan {
        background: linear-gradient(145deg, rgba(6, 182, 212, 0.16), rgba(14, 116, 144, 0.05));
        border-color: rgba(6, 182, 212, 0.35);
    }
    .kpi-amber {
        background: linear-gradient(145deg, rgba(245, 158, 11, 0.16), rgba(217, 119, 6, 0.05));
        border-color: rgba(245, 158, 11, 0.35);
    }
    .kpi-label {
        font-size: 0.75rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        opacity: 0.78;
        margin-bottom: 0.3rem;
    }
    .kpi-value {
        font-family: 'JetBrains Mono', monospace;
        font-size: 1.48rem;
        font-weight: 700;
        line-height: 1.2;
    }
    .kpi-emerald .kpi-value { color: #059669; }
    .kpi-cyan .kpi-value { color: #0891b2; }
    .kpi-amber .kpi-value { color: #d97706; }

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
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.12);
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
        background-color: rgba(6, 182, 212, 0.14);
        color: #0e7490;
        border: 1px solid rgba(6, 182, 212, 0.3);
    }
    .pathway-compost {
        background-color: rgba(16, 185, 129, 0.14);
        color: #047857;
        border: 1px solid rgba(16, 185, 129, 0.3);
    }

    /* Impact Table */
    .impact-table {
        width: 100%;
        border-collapse: separate;
        border-spacing: 0;
        border: 1px solid rgba(16, 185, 129, 0.25);
        border-radius: 0.85rem;
        overflow: hidden;
        font-size: 0.9rem;
        box-shadow: 0 4px 14px -4px rgba(0, 0, 0, 0.06);
        margin-bottom: 1.25rem;
    }
    .impact-table thead th {
        background: linear-gradient(90deg, rgba(16, 185, 129, 0.18), rgba(6, 182, 212, 0.14));
        text-align: left;
        font-weight: 700;
        font-size: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        padding: 0.75rem 0.9rem;
        border-bottom: 1px solid rgba(16, 185, 129, 0.28);
    }
    .impact-table td {
        padding: 0.68rem 0.9rem;
        vertical-align: middle;
    }
    .impact-table tbody tr:nth-child(even) {
        background-color: rgba(16, 185, 129, 0.03);
    }
    .impact-table tbody tr:not(:last-child) td {
        border-bottom: 1px solid rgba(128, 128, 128, 0.14);
    }
    .impact-table tbody tr:hover {
        background-color: rgba(16, 185, 129, 0.09);
    }
    .mono-num {
        font-family: 'JetBrains Mono', monospace;
        font-weight: 600;
        font-size: 0.85rem;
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
        box-shadow: 0 6px 16px -4px rgba(16, 185, 129, 0.45);
        transition: all 0.2s ease;
    }
    div.stButton > button[kind="primary"]:hover {
        transform: translateY(-1px);
        box-shadow: 0 10px 22px -4px rgba(16, 185, 129, 0.55);
    }

    /* Sidebar Brand & History Cards */
    .sidebar-brand {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.16), rgba(6, 182, 212, 0.14));
        border: 1px solid rgba(16, 185, 129, 0.3);
        border-radius: 0.85rem;
        padding: 0.85rem 1rem;
        margin-bottom: 1rem;
        text-align: center;
    }
    .sidebar-brand-title {
        font-weight: 800;
        font-size: 1.1rem;
        color: #059669;
        margin: 0;
    }
    .sidebar-brand-sub {
        font-size: 0.75rem;
        opacity: 0.78;
        margin: 0.15rem 0 0 0;
    }

    .history-card {
        padding: 0.65rem 0.8rem;
        border-radius: 0.65rem;
        background: linear-gradient(90deg, rgba(16, 185, 129, 0.09), rgba(6, 182, 212, 0.05));
        border: 1px solid rgba(16, 185, 129, 0.22);
        border-left: 4px solid #10b981;
        margin-bottom: 0.6rem;
        font-size: 0.83rem;
        line-height: 1.38;
    }
    .history-card.bill {
        background: linear-gradient(90deg, rgba(6, 182, 212, 0.1), rgba(139, 92, 246, 0.05));
        border-color: rgba(6, 182, 212, 0.25);
        border-left-color: #06b6d4;
    }
    .history-tag {
        font-size: 0.68rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #059669;
        display: block;
        margin-bottom: 0.2rem;
    }
    .history-card.bill .history-tag {
        color: #0891b2;
    }

    /* Empty State Feature Cards */
    .empty-hero {
        border: 1.5px dashed rgba(16, 185, 129, 0.4);
        border-radius: 1rem;
        padding: 1.75rem 1.5rem;
        background: linear-gradient(145deg, rgba(16, 185, 129, 0.06), rgba(6, 182, 212, 0.04));
        text-align: center;
    }
    .feature-pills {
        display: flex;
        justify-content: center;
        gap: 0.65rem;
        flex-wrap: wrap;
        margin-top: 1rem;
    }
    .feature-pill {
        background: rgba(16, 185, 129, 0.12);
        border: 1px solid rgba(16, 185, 129, 0.28);
        padding: 0.35rem 0.75rem;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------------------------------- secrets helper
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

with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-brand">
            <p class="sidebar-brand-title">🌿 EcoScan Studio</p>
            <p class="sidebar-brand-sub">Vision-Powered Sustainability Audit</p>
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
        <div class="hero-pill">🌱 AI Environmental Auditor</div>
        <div class="hero-title">EcoScan</div>
        <p class="hero-subtitle">
            Snap or upload waste items and utility bills to quantify recycling savings,
            energy recovery, and grid carbon footprints in seconds.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------------------------------- main layout: input + results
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
                with st.spinner("Analyzing with Gemini Vision..."):
                    result, err = scan_with_backend(image, backend)
                if err:
                    with input_col:
                        st.error(f"Scan failed: {err}")

    if result is not None:
        _record_history(result)
        st.session_state["last_result"] = result

if result is None:
    result = st.session_state.get("last_result")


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
                ("kpi-emerald", "🌍 CO2e Saved", f"{impact.total_co2e_saved_kg:.2f} kg"),
                ("kpi-cyan", "⚡ Energy Saved", f"{impact.total_energy_saved_kwh:.2f} kWh"),
                ("kpi-amber", "📦 Items Found", f"{item_count}"),
            ]
        )

    st.markdown("##### 🗂️ Detected Items")
    if not report or not report.items:
        st.caption("No items were found in this image.")
        return

    items_df = pd.DataFrame(
        [
            {
                "Item": it.name,
                "Material": it.material_detail or "—",
                "Category": it.category.replace("_", " ").title(),
                "Qty": it.quantity,
                "Est. Mass (g)": it.estimated_mass_g if it.estimated_mass_g is not None else "—",
                "Confidence": f"{it.confidence:.0%}",
            }
            for it in report.items
        ]
    )
    st.dataframe(items_df, hide_index=True, use_container_width=True)

    st.markdown("##### ♻️ Recycling & Composting Impact")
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
        "<th>Item</th><th>Pathway</th><th>Priority</th><th>Verdict</th>"
        "<th>CO2e Saved</th><th>Energy Saved</th></tr></thead><tbody>"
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
                ("kpi-cyan", "⚡ Consumption", f"{fp.kwh:g} kWh"),
                ("kpi-emerald", "🌫️ Grid Footprint", f"{fp.kg_co2:.1f} kg CO2"),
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

        # Build concise, human-readable rows for only the essential fields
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

    st.markdown("##### 🛡️ Verification Checks")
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
        st.warning("Needs manual review:\n" + reasons if reasons else "Needs manual review.")

    if result.kind == "waste":
        _render_waste(result)
    elif result.kind == "utility_bill":
        _render_bill(result)
    else:
        st.info("This image does not appear to be waste or a utility bill.")

    st.write("")
    with st.expander("📐 Methodology & Emission Factors"):
        st.markdown(
            "- **CO2e saved** = WARM net GHG factor for recycling × item mass\n"
            "- **Energy saved** = (virgin manufacturing energy − recycled manufacturing energy) × item mass\n"
            "- **Bill CO2** = kWh × CEA grid emission factor"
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
                <div style="font-size: 1.1rem; font-weight: 700; margin-bottom: 0.35rem;">
                    Ready to Audit Your Impact
                </div>
                <div style="font-size: 0.9rem; opacity: 0.8; max-width: 420px; margin: 0 auto;">
                    Upload a waste item or electricity bill on the left, or toggle
                    <strong>Demo mode</strong> in the sidebar to test built-in scenarios.
                </div>
                <div class="feature-pills">
                    <span class="feature-pill">♻️ Waste Classification</span>
                    <span class="feature-pill">⚡ Bill OCR & CO₂</span>
                    <span class="feature-pill">📊 WARM Savings</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )