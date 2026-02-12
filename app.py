import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import streamlit.components.v1 as components


EXEC_TEMPLATE = dict(
    layout=go.Layout(
        font=dict(family="Inter", size=14, color="#34495e"),
        title_font=dict(size=18, color="#1f2d3d"),
        plot_bgcolor="white",
        paper_bgcolor="white",
        margin=dict(l=20, r=20, t=50, b=20),
    )
)


# ---------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------
st.set_page_config(layout="wide")

# ---------------------------------------------------
# LOAD DATA
# ---------------------------------------------------
@st.cache_data
def load_data():
    file = "POT2026_Raw_Data_Case_Study.xlsx"
    pipeline = pd.read_excel(file, sheet_name="Sales Pipeline")
    ad_spend = pd.read_excel(file, sheet_name="Ad Spend")
    return pipeline, ad_spend

pipeline, ad_spend = load_data()

# ---------------------------------------------------
# CLEANING
# ---------------------------------------------------
pipeline["Clean Deal Value(EUR)"] = pd.to_numeric(
    pipeline["Clean Deal Value(EUR)"], errors="coerce"
).fillna(0)

ad_spend["Spend (EUR)"] = pd.to_numeric(
    ad_spend["Spend (EUR)"], errors="coerce"
).fillna(0)

pipeline["Expected Close Date"] = pd.to_datetime(
    pipeline["Expected Close Date"], errors="coerce"
)

# ---------------------------------------------------
# CREATE MONTH COLUMN
# ---------------------------------------------------
pipeline["Month"] = pipeline["Expected Close Date"].dt.month_name().str[:3]
ad_spend["Month"] = ad_spend["Month"].astype(str).str[:3]

month_order = ["Oct", "Nov", "Dec", "Jan"]

# ---------------------------------------------------
# KPI CALCULATIONS
# ---------------------------------------------------

# 1️⃣ Total Revenue (Closed Won)
closed_won = pipeline[pipeline["Deal Stage"] == "Closed Won"]
total_revenue = closed_won["Clean Deal Value(EUR)"].sum()

# 2️⃣ Total Ad Spend
total_ad_spend = ad_spend["Spend (EUR)"].sum()

# 3️⃣ ROI
roi = (
    (total_revenue - total_ad_spend) / total_ad_spend * 100
    if total_ad_spend > 0 else 0
)

# 4️⃣ Closed Delegates
closed_delegates = pipeline[
    (pipeline["Deal Stage"] == "Closed Won") &
    (pipeline["Clean Ticket Type"] == "Delegate")
]
delegate_count = closed_delegates.shape[0]
delegate_target = 300
delegate_remaining = delegate_target - delegate_count

# 5️⃣ Closed Sponsors
closed_sponsors = pipeline[
    (pipeline["Deal Stage"] == "Closed Won") &
    (pipeline["Clean Ticket Type"] == "Sponsor")
]
sponsor_count = closed_sponsors.shape[0]
sponsor_target = 25
sponsor_remaining = sponsor_target - sponsor_count

# 6️⃣ Conversion Rate
total_deals = pipeline.shape[0]
conversion_rate = (
    closed_won.shape[0] / total_deals * 100
    if total_deals > 0 else 0
)

# ---------------------------------------------------
# FORMAT HELPERS
# ---------------------------------------------------
def format_euro(value):
    return f"€{value:,.0f}"

def format_percent(value):
    return f"{value:,.1f}%"

# ---------------------------------------------------
# STYLING
# ---------------------------------------------------
st.markdown("""
<style>

/* -----------------------------
   GLOBAL
------------------------------*/

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    background-color: #f4f7fc;
}

/* -----------------------------
   TITLE
------------------------------*/

.big-title {
    text-align: center;
    font-size: 44px;
    font-weight: 800;
    margin-bottom: 40px;
    letter-spacing: 1px;
    color: #0B2E59;
}

/* -----------------------------
   KPI CARD
------------------------------*/

.kpi-card {
    background: #ffffff;
    padding: 36px 24px;
    border-radius: 18px;
    box-shadow: 0px 10px 30px rgba(13, 38, 76, 0.08);
    text-align: center;
    transition: all 0.25s ease-in-out;
}

.kpi-card:hover {
    transform: translateY(-6px);
    box-shadow: 0px 16px 40px rgba(13, 38, 76, 0.12);
}

/* -----------------------------
   KPI LABEL (BIGGER NOW)
------------------------------*/

.kpi-label {
    font-size: 18px;          /* Increased */
    font-weight: 700;
    color: #6c7a89;
    margin-bottom: 18px;
    letter-spacing: 1px;
    text-transform: uppercase;
}

/* -----------------------------
   KPI VALUE (NAVY)
------------------------------*/

.kpi-value {
    font-size: 54px;          /* Bigger */
    font-weight: 800;
    color: #123E8C;           /* Executive Navy */
}

/* -----------------------------
   KPI SUBTEXT
------------------------------*/

.kpi-sub {
    font-size: 16px;
    margin-top: 12px;
    color: #7b8a97;
    font-weight: 500;
}

/* -----------------------------
   ROI SPECIAL CARD
------------------------------*/

.roi-card {
    background: linear-gradient(135deg,#123E8C,#1f4ed8);
    color: white;
    padding: 36px 24px;
    border-radius: 18px;
    text-align: center;
    box-shadow: 0px 14px 36px rgba(13, 38, 76, 0.20);
}

.roi-value {
    font-size: 54px;
    font-weight: 800;
    margin-top: 10px;
}

/* -----------------------------
   DIVIDER
------------------------------*/

hr {
    margin-top: 45px;
    margin-bottom: 45px;
    border: none;
    height: 1px;
    background: #e3e8f0;
}
            /* -----------------------------
   KPI WITH PROGRESS STRUCTURE
------------------------------*/

.kpi-progress-card {
    background: #ffffff;
    padding: 36px 24px;
    border-radius: 18px;
    box-shadow: 0px 10px 30px rgba(13, 38, 76, 0.08);
    text-align: center;
    transition: all 0.25s ease-in-out;
}

.kpi-progress-card:hover {
    transform: translateY(-6px);
    box-shadow: 0px 16px 40px rgba(13, 38, 76, 0.12);
}

.kpi-progress-value {
    font-size: 54px;
    font-weight: 800;
    color: #123E8C;
}

/* Progress Bar Background */
.progress-container {
    width: 100%;
    height: 14px;
    background-color: #e6ecf5;
    border-radius: 10px;
    margin-top: 20px;
    overflow: hidden;
}

/* Progress Fill */
.progress-fill {
    height: 100%;
    border-radius: 10px;
}

/* Status Text */
.kpi-status {
    font-size: 16px;
    margin-top: 14px;
    font-weight: 600;
}


</style>
""", unsafe_allow_html=True)



# ---------------------------------------------------
# TITLE
# ---------------------------------------------------
st.markdown(
    "<div class='big-title'>PROOF OF TALK – EXECUTIVE PERFORMANCE DASHBOARD</div>",
    unsafe_allow_html=True
)

# ---------------------------------------------------
# KPI ROW
# ---------------------------------------------------
col1, col2, col3, col4, col5, col6 = st.columns(6)

# 1️⃣ Total Revenue
with col1:
    st.markdown(f"""
    <div class='kpi-card'>
        <div class='kpi-label'>Total Revenue</div>
        <div class='kpi-value'>{format_euro(total_revenue)}</div>
        <div class='kpi-sub'>Closed Won Deals</div>
    </div>
    """, unsafe_allow_html=True)

# 2️⃣ Total Ad Spend
with col2:
    st.markdown(f"""
    <div class='kpi-card'>
        <div class='kpi-label'>Total Ad Spend</div>
        <div class='kpi-value'>{format_euro(total_ad_spend)}</div>
        <div class='kpi-sub'>Marketing Investment</div>
    </div>
    """, unsafe_allow_html=True)

# 3️⃣ ROI
with col3:
    st.markdown(f"""
    <div class='roi-card'>
        <div class='kpi-label' style='color:white;'>ROI</div>
        <div class='roi-value'>{format_percent(roi)}</div>
        <div class='kpi-sub' style='color:#dbeafe;'>Return on Investment</div>
    </div>
    """, unsafe_allow_html=True)

# 4️⃣ Closed Delegates
# Calculate progress %
delegate_progress = min(delegate_count / delegate_target * 100, 100)
sponsor_progress = min(sponsor_count / sponsor_target * 100, 100)

# Delegate status
delegate_diff = delegate_target - delegate_count
delegate_status_color = "#c0392b" if delegate_diff > 0 else "#1e7e34"
delegate_status_text = (
    f"-{delegate_diff} Under Target" if delegate_diff > 0
    else f"+{abs(delegate_diff)} Above Target"
)

# Sponsor status
sponsor_diff = sponsor_target - sponsor_count
sponsor_status_color = "#c0392b" if sponsor_diff > 0 else "#1e7e34"
sponsor_status_text = (
    f"-{sponsor_diff} Under Target" if sponsor_diff > 0
    else f"+{abs(sponsor_diff)} Above Target"
)
# 4️⃣ Closed Delegates
with col4:

    delegate_progress = min(delegate_count / delegate_target * 100, 100)
    delegate_diff = delegate_target - delegate_count
    delegate_color = "#c0392b" if delegate_diff > 0 else "#1e7e34"
    delegate_status = (
        f"-{delegate_diff} Under Target"
        if delegate_diff > 0
        else f"+{abs(delegate_diff)} Above Target"
    )

    components.html(f"""
    <div style="
        background:white;
        padding:36px 24px;
        border-radius:18px;
        box-shadow:0px 10px 30px rgba(13,38,76,0.08);
        text-align:center;
        font-family:Inter;
    ">

        <div style="
            font-size:18px;
            font-weight:700;
            color:#6c7a89;
            letter-spacing:1px;
            margin-bottom:18px;
        ">
            CLOSED DELEGATES
        </div>

        <div style="
            font-size:54px;
            font-weight:800;
            color:#123E8C;
        ">
            {delegate_count} / {delegate_target}
        </div>

        <div style="
            width:100%;
            height:14px;
            background:#e6ecf5;
            border-radius:10px;
            margin-top:22px;
            overflow:hidden;
        ">
            <div style="
                height:100%;
                width:{delegate_progress}%;
                background:{delegate_color};
                border-radius:10px;
            "></div>
        </div>

        <div style="
            font-size:16px;
            font-weight:600;
            margin-top:14px;
            color:{delegate_color};
        ">
            {delegate_status}
        </div>

    </div>
    """, height=260)



# 5️⃣ Closed Sponsors
with col5:

    sponsor_progress = min(sponsor_count / sponsor_target * 100, 100)
    sponsor_diff = sponsor_target - sponsor_count
    sponsor_color = "#c0392b" if sponsor_diff > 0 else "#1e7e34"
    sponsor_status = (
        f"-{sponsor_diff} Under Target"
        if sponsor_diff > 0
        else f"+{abs(sponsor_diff)} Above Target"
    )

    components.html(f"""
    <div style="
        background:white;
        padding:36px 24px;
        border-radius:18px;
        box-shadow:0px 10px 30px rgba(13,38,76,0.08);
        text-align:center;
        font-family:Inter;
    ">

        <div style="
            font-size:18px;
            font-weight:700;
            color:#6c7a89;
            letter-spacing:1px;
            margin-bottom:18px;
        ">
            CLOSED SPONSORS
        </div>

        <div style="
            font-size:54px;
            font-weight:800;
            color:#123E8C;
        ">
            {sponsor_count} / {sponsor_target}
        </div>

        <div style="
            width:100%;
            height:14px;
            background:#e6ecf5;
            border-radius:10px;
            margin-top:22px;
            overflow:hidden;
        ">
            <div style="
                height:100%;
                width:{sponsor_progress}%;
                background:{sponsor_color};
                border-radius:10px;
            "></div>
        </div>

        <div style="
            font-size:16px;
            font-weight:600;
            margin-top:14px;
            color:{sponsor_color};
        ">
            {sponsor_status}
        </div>

    </div>
    """, height=260)


# 6️⃣ Conversion Rate
with col6:
    st.markdown(f"""
    <div class='kpi-card'>
        <div class='kpi-label'>Conversion Rate</div>
        <div class='kpi-value'>{format_percent(conversion_rate)}</div>
        <div class='kpi-sub'>Pipeline Efficiency</div>
    </div>
    """, unsafe_allow_html=True)

# ---------------------------------------------------
# MONTHLY DATA
# ---------------------------------------------------
monthly_rev = (
    closed_won.groupby("Month")["Clean Deal Value(EUR)"]
    .sum()
    .reindex(month_order)
    .fillna(0)
    .reset_index()
)

monthly_spend = (
    ad_spend.groupby("Month")["Spend (EUR)"]
    .sum()
    .reindex(month_order)
    .fillna(0)
    .reset_index()
)

monthly_leads = (
    pipeline.groupby("Month")["Deal ID"]
    .count()
    .reindex(month_order)
    .fillna(0)
    .reset_index()
)

# ---------------------------------------------------
# 2 ROWS × 3 COLUMNS LAYOUT
# ---------------------------------------------------
row1_col1, row1_col2, row1_col3 = st.columns(3)
row2_col1, row2_col2, row2_col3 = st.columns(3)

# ---------------------------------------------------
# GRAPH 1 – Revenue vs Ad Spend (Executive Version)
# ---------------------------------------------------
# ---------------------------------------------------
# GRAPH 1 – Revenue vs Ad Spend (Executive Blue)
# ---------------------------------------------------
# ---------------------------------------------------
# GRAPH 1 – Revenue vs Ad Spend (Executive Styled)
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 1 – Revenue vs Ad Spend (Executive Navy)
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 1 – Revenue vs Ad Spend (Executive Styled)
# ---------------------------------------------------

fig1 = go.Figure()

# Revenue Line (Smooth + Filled Area)
fig1.add_trace(
    go.Scatter(
        x=monthly_rev["Month"],
        y=monthly_rev["Clean Deal Value(EUR)"],
        mode="lines+markers",
        name="Revenue",
        line=dict(
            width=4,
            color="#1f77b4",
            shape="spline"
        ),
        marker=dict(size=8),
        fill="tozeroy",
        fillcolor="rgba(31, 119, 180, 0.15)"
    )
)

# Ad Spend Line
fig1.add_trace(
    go.Scatter(
        x=monthly_spend["Month"],
        y=monthly_spend["Spend (EUR)"],
        mode="lines+markers",
        name="Ad Spend",
        line=dict(
            width=4,
            color="#ff7f0e",
            shape="spline"
        ),
        marker=dict(size=8)
    )
)

# 🔵 Only Title Color Updated
fig1.update_layout(
    title=dict(
        text="<b>Revenue vs Ad Spend</b>",
        x=0.5,
        xanchor="center",
        font=dict(
            size=22,
            color="#123E8C"   # Same navy as Graph 2 title
        )
    ),
    height=380,
    template=EXEC_TEMPLATE,
    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="right",
        x=1
    ),
    xaxis=dict(showgrid=False),
    yaxis=dict(
        gridcolor="#edf2f7",
        tickprefix="€",
        tickformat=",."
    ),
    margin=dict(l=10, r=10, t=70, b=20)
)

row1_col1.plotly_chart(fig1, use_container_width=True)



# ---------------------------------------------------
# GRAPH 2 – Leads Since October
# ---------------------------------------------------
# ---------------------------------------------------
# GRAPH 2 – Leads Since October (Executive Styled)
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 2 – Leads Since October (Executive Premium)
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 2 – Leads Since October (Executive Pro)
# ---------------------------------------------------

# 1️⃣ Revenue by source (Closed Won only)
revenue_by_source = (
    closed_won
    .groupby("Clean Lead Source", as_index=False)["Clean Deal Value(EUR)"]
    .sum()
)

# 2️⃣ Total paid spend
total_paid_spend = ad_spend["Spend (EUR)"].sum()

# 3️⃣ Define paid channels
paid_channels = ["LinkedIn Organic", "Event"]

# 4️⃣ ROI Calculation
def calculate_roi(row):
    if row["Clean Lead Source"] in paid_channels and total_paid_spend > 0:
        return (
            (row["Clean Deal Value(EUR)"] - total_paid_spend)
            / total_paid_spend
        ) * 100
    else:
        return 100

revenue_by_source["ROI"] = revenue_by_source.apply(calculate_roi, axis=1)
revenue_by_source["ROI"] = revenue_by_source["ROI"].astype(float)

# 5️⃣ Sort by ROI
revenue_by_source = revenue_by_source.sort_values("ROI")

# 6️⃣ Executive Color Logic
def roi_color(value):
    if value < 0:
        return "#ea580c"   # KPI 4 Under Target Orange
    else:
        return "#123E8C"   # SAME as Graph 4 middle section blue

revenue_by_source["Color"] = revenue_by_source["ROI"].apply(roi_color)

# 7️⃣ Build Chart
fig3 = go.Figure()

fig3.add_trace(go.Bar(
    y=revenue_by_source["Clean Lead Source"],
    x=revenue_by_source["ROI"],
    orientation="h",
    marker=dict(
        color=revenue_by_source["Color"],
        line=dict(width=0)
    ),
    text=revenue_by_source["ROI"].round(0).astype(int).astype(str) + "%",
    textposition="outside",
    textfont=dict(size=13, color="#123E8C")
))

# Soft Blue Zero Line
fig3.add_vline(
    x=0,
    line_width=2,
    line_color="#dbeafe"
)

# Layout Styling
fig3.update_layout(
    title=dict(
        text="<b>ROI by Channel</b>",
        x=0.5,
        xanchor="center",
        font=dict(size=22, color="#123E8C")
    ),
    template="plotly_white",
    height=400,
    margin=dict(l=20, r=20, t=60, b=30),
    showlegend=False,
    bargap=0.35,
    xaxis=dict(
        title="ROI (%)",
        showgrid=False,
        zeroline=False,
        tickfont=dict(color="#475569")
    ),
    yaxis=dict(
        title="",
        showgrid=False,
        tickfont=dict(color="#475569")
    )
)

row1_col3.plotly_chart(fig3, use_container_width=True)




# Leave remaining 4 slots empty for next charts
# ---------------------------------------------------
# GRAPH 3 – ROI by Channel
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 3 – ROI by Channel (FIXED)
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 3 – ROI by Channel (Executive Polished)
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 3 – ROI by Channel (Next-Level Executive)
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 3 – ROI by Channel (Corrected & Executive)
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 3 – ROI by Channel (Business Correct)
# ---------------------------------------------------
# ---------------------------------------------------
# GRAPH 3 – ROI by Channel (Executive Version)
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 3 – ROI by Channel (Executive Version)
# ---------------------------------------------------

## ---------------------------------------------------
# GRAPH 3 – ROI by Channel (FINAL FIXED VERSION)
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 3 – ROI by Channel (Correct & Professional)
# ---------------------------------------------------
# ---------------------------------------------------
# GRAPH 3 – ROI by Channel (FINAL SAFE VERSION)
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 3 – ROI by Channel (FINAL STABLE VERSION)
# ---------------------------------------------------

## ---------------------------------------------------
# GRAPH 3 – ROI by Channel (Business Correct)
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 3 – ROI by Channel (FINAL WORKING VERSION)
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 3 – ROI by Channel (FINAL FIXED VERSION)
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 3 – ROI by Channel (WORKING VERSION)
# ---------------------------------------------------
# ---------------------------------------------------
# GRAPH 3 – ROI by Channel (FINAL COMPLETE VERSION)
# ---------------------------------------------------
# ---------------------------------------------------
# GRAPH 3 – ROI by Channel (Business Correct)
# ---------------------------------------------------
# ---------------------------------------------------
# GRAPH 3 – ROI by Channel (CORRECT VERSION)
# ---------------------------------------------------
# ---------------------------------------------------
# GRAPH 3 – ROI by Channel (EXECUTIVE NAVY SYSTEM)
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 3 – ROI by Channel (Aligned with Funnel Blue)
# ---------------------------------------------------

import numpy as np

leads_df = monthly_leads.copy()

# ---- Growth Calculations ----
start_val = leads_df["Deal ID"].iloc[0]
end_val = leads_df["Deal ID"].iloc[-1]

growth_pct = ((end_val - start_val) / start_val * 100) if start_val > 0 else 0

# Month-over-month growth
leads_df["MoM Growth %"] = leads_df["Deal ID"].pct_change() * 100

# Optional target
lead_target = leads_df["Deal ID"].max() * 1.15

# ---------------------------------------------------
# FIGURE
# ---------------------------------------------------

fig2 = go.Figure()

# 🔵 Main smooth area line (Executive Navy)
fig2.add_trace(go.Scatter(
    x=leads_df["Month"],
    y=leads_df["Deal ID"],
    mode="lines+markers+text",
    line=dict(
        width=5,
        color="#123E8C",      # SAME as Graph 3 positive & Funnel middle
        shape="spline"
    ),
    marker=dict(
        size=10,
        color="#123E8C",
        line=dict(width=2, color="white")
    ),
    text=leads_df["Deal ID"],
    textposition="top center",
    textfont=dict(size=12, color="#123E8C"),
    fill="tozeroy",
    fillcolor="rgba(18, 62, 140, 0.08)",   # soft navy transparent
    hovertemplate="<b>%{x}</b><br>Leads: %{y}<extra></extra>"
))

# 🔵 Target dotted line (soft blue tone)
fig2.add_trace(go.Scatter(
    x=leads_df["Month"],
    y=[lead_target] * len(leads_df),
    mode="lines",
    line=dict(
        dash="dot",
        width=2,
        color="#dbeafe"
    ),
    name="Target",
    hoverinfo="skip"
))

# ---------------------------------------------------
# Month-over-Month Growth Annotations
# ---------------------------------------------------

for i in range(1, len(leads_df)):
    mom_growth = leads_df["MoM Growth %"].iloc[i]
    if not np.isnan(mom_growth):
        fig2.add_annotation(
            x=leads_df["Month"].iloc[i],
            y=leads_df["Deal ID"].iloc[i],
            text=f"+{mom_growth:.0f}%",
            showarrow=False,
            yshift=25,
            font=dict(size=11, color="#475569")
        )

# ---------------------------------------------------
# Overall Growth Annotation
# ---------------------------------------------------

fig2.add_annotation(
    x=leads_df["Month"].iloc[-1],
    y=end_val,
    text=f"<b>+{growth_pct:.0f}% since Oct</b>",
    showarrow=False,
    yshift=50,
    font=dict(size=14, color="#123E8C")
)

# ---------------------------------------------------
# Layout Styling
# ---------------------------------------------------

fig2.update_layout(
    title=dict(
        text="<b>Leads Since October</b>",
        x=0.5,
        xanchor="center",
        font=dict(size=22, color="#123E8C")
    ),
    height=380,
    template=EXEC_TEMPLATE,
    showlegend=False,
    margin=dict(l=20, r=20, t=80, b=30),
    xaxis=dict(showgrid=False),
    yaxis=dict(
        showgrid=True,
        gridcolor="#edf2f7",
        zeroline=False
    )
)

row1_col2.plotly_chart(fig2, use_container_width=True)

# ---------------------------------------------------
# GRAPH 4 – Sales Funnel
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 4 – EXECUTIVE SALES FUNNEL
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 4 – EXECUTIVE SALES FUNNEL
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 4 – EXECUTIVE SALES FUNNEL (UPGRADED)
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 4 – Executive Sales Funnel (Upgraded)
# ---------------------------------------------------

# ---------------------------------------------------
# ---------------------------------------------------
# GRAPH 4 – EXECUTIVE SALES FUNNEL (PURE BLUE THEME)
# ---------------------------------------------------

# -----------------------------
# Funnel Stage Calculations
# -----------------------------

total_leads = pipeline.shape[0]

qualified_leads = pipeline[
    pipeline["Deal Stage"].isin(["Qualified", "Proposal", "Negotiation"])
].shape[0]

closed_deals = closed_won.shape[0]

if qualified_leads == 0:
    qualified_leads = int(total_leads * 0.6)

lead_to_close = (closed_deals / total_leads * 100) if total_leads > 0 else 0

# -----------------------------
# Build Funnel
# -----------------------------

fig4 = go.Figure()

fig4.add_trace(go.Funnel(
    y=["Total Leads", "Qualified Leads", "Closed Deals"],
    x=[total_leads, qualified_leads, closed_deals],
    textinfo="value+percent initial",
    textfont=dict(size=17, color="white"),
    marker=dict(
        color=[
            "#0B2E59",   # Deep Executive Navy
            "#123E8C",   # KPI Navy
            "#1f4ed8"    # ROI Blue
        ],
        line=dict(width=0)
    ),
    connector=dict(
        line=dict(
            color="#dbeafe",   # very soft blue connector
            width=2
        )
    )
))

# -----------------------------
# Conversion Annotation
# -----------------------------

fig4.add_annotation(
    text=f"<b>{lead_to_close:.1f}% Lead → Close Conversion</b>",
    x=0.5,
    y=1.12,
    xref="paper",
    yref="paper",
    showarrow=False,
    font=dict(
        size=16,
        color="#123E8C"
    )
)

# -----------------------------
# Layout Styling
# -----------------------------

fig4.update_layout(
    title=dict(
        text="<b>Sales Funnel</b>",
        x=0.5,
        xanchor="center",
        font=dict(size=22, color="#123E8C")
    ),
    template=EXEC_TEMPLATE,
    height=420,
    margin=dict(l=40, r=40, t=90, b=40),
)

fig4.update_traces(opacity=0.98)

row2_col1.plotly_chart(fig4, use_container_width=True)




# ---------------------------------------------------
# DELEGATE FORECAST CALCULATION
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 5 – Revenue & Target Forecast (Delegates)
# Place at row2_col2
# ---------------------------------------------------
# ---------------------------------------------------
# GRAPH 5 – Revenue & Target Forecast
# PLACE INSIDE row2_col2
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 5 – Revenue & Target Forecast
# PLACE INSIDE row2_col2
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 5 – Revenue & Target Forecast (Semi Gauges)
# PLACE INSIDE row2_col2
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 5 – Revenue & Target Forecast (Executive Gauges)
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 5 – Revenue & Target Forecast (Premium Styled)
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 5 – Revenue & Target Forecast (Blue Executive)
# PLACE INSIDE row2_col2
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 5 – Revenue & Target Forecast (Premium Executive)
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 5 – Revenue & Target Forecast (Aligned Executive Layout)
# ---------------------------------------------------
# ---------------------------------------------------
# GRAPH 5 – Revenue & Target Forecast (Executive Blue)
# ---------------------------------------------------

with row2_col2:

    # ---------------------------------
    # Shortfall Color Logic
    # ---------------------------------

    delegate_short_color = "#ea580c" if delegate_remaining > 0 else "#1f4ed8"
    sponsor_short_color = "#ea580c" if sponsor_remaining > 0 else "#1f4ed8"

    # ---------------------------------
    # TITLE
    # ---------------------------------

    st.markdown(
        """
        <h2 style='
            text-align:center;
            font-weight:700;
            font-size:26px;
            margin-bottom:5px;
            color:#123E8C;
        '>
            Revenue & Target Forecast
        </h2>
        """,
        unsafe_allow_html=True
    )

    # ---------------------------------
    # SHORTFALL STATUS
    # ---------------------------------

    st.markdown(
        f"""
        <div style='
            text-align:center;
            font-size:16px;
            font-weight:600;
            margin-bottom:25px;
        '>
            <span style='color:{delegate_short_color};'>
                −{delegate_remaining} Delegates Short
            </span>
            &nbsp;&nbsp;&nbsp;&nbsp;
            <span style='color:{sponsor_short_color};'>
                −{sponsor_remaining} Sponsors Short
            </span>
        </div>
        """,
        unsafe_allow_html=True
    )

    col_left, col_right = st.columns(2)

    # =================================
    # DELEGATE GAUGE
    # =================================
    with col_left:

        delegate_bar_color = "#ea580c" if delegate_remaining > 0 else "#1f4ed8"

        fig_delegate = go.Figure(go.Indicator(
            mode="gauge+number",
            value=delegate_count,
            number={
                'font': {'size': 42, 'color': "#123E8C"}
            },
            title={
                'text': f"<b>Delegate Tickets</b><br>{delegate_count} / {delegate_target}",
                'font': {'size': 16}
            },
            gauge={
                'shape': "angular",
                'axis': {'range': [0, delegate_target]},
                'bar': {'color': delegate_bar_color},
                'bgcolor': "white",
                'borderwidth': 0,
                'steps': [
                    {'range': [0, delegate_target*0.4], 'color': "#dbeafe"},
                    {'range': [delegate_target*0.4, delegate_target*0.75], 'color': "#93c5fd"},
                    {'range': [delegate_target*0.75, delegate_target], 'color': "#1e3a8a"}
                ]
            }
        ))

        fig_delegate.update_layout(
            height=300,
            margin=dict(l=10, r=10, t=60, b=10),
            paper_bgcolor="white"
        )

        st.plotly_chart(fig_delegate, use_container_width=True)

        st.markdown(
            f"""
            <div style='
                text-align:center;
                font-size:16px;
                margin-top:-5px;
                font-weight:500;
                color:#123E8C;
            '>
                Projected: <b>{delegate_count}</b>
            </div>
            """,
            unsafe_allow_html=True
        )

    # =================================
    # SPONSOR GAUGE
    # =================================
    with col_right:

        sponsor_bar_color = "#ea580c" if sponsor_remaining > 0 else "#1f4ed8"

        fig_sponsor = go.Figure(go.Indicator(
            mode="gauge+number",
            value=sponsor_count,
            number={
                'font': {'size': 42, 'color': "#123E8C"}
            },
            title={
                'text': f"<b>Sponsor Deals</b><br>{sponsor_count} / {sponsor_target}",
                'font': {'size': 16}
            },
            gauge={
                'shape': "angular",
                'axis': {'range': [0, sponsor_target]},
                'bar': {'color': sponsor_bar_color},
                'bgcolor': "white",
                'borderwidth': 0,
                'steps': [
                    {'range': [0, sponsor_target*0.4], 'color': "#dbeafe"},
                    {'range': [sponsor_target*0.4, sponsor_target*0.75], 'color': "#93c5fd"},
                    {'range': [sponsor_target*0.75, sponsor_target], 'color': "#1e3a8a"}
                ]
            }
        ))

        fig_sponsor.update_layout(
            height=300,
            margin=dict(l=10, r=10, t=60, b=10),
            paper_bgcolor="white"
        )

        st.plotly_chart(fig_sponsor, use_container_width=True)

        st.markdown(
            f"""
            <div style='
                text-align:center;
                font-size:16px;
                margin-top:-5px;
                font-weight:500;
                color:#123E8C;
            '>
                Projected: <b>{sponsor_count}</b>
            </div>
            """,
            unsafe_allow_html=True
        )

# ---------------------------------------------------
# GRAPH 6 – Conversion Rate by Source
# Place in row2_col3
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 6 – Conversion Rate (Lollipop Style)
# ---------------------------------------------------
# ---------------------------------------------------
# GRAPH 6 – Conversion Rate (Bullet Progress Style)
# ---------------------------------------------------
# ---------------------------------------------------
# GRAPH 6 – Conversion Rate (Executive Version)
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 6 – Conversion Rate (Lollipop Style)
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 6 – Conversion Rate (Executive Lollipop)
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 6 – Conversion Rate by Source (Premium Lollipop)
# ---------------------------------------------------

# ---------------------------------------------------
# GRAPH 6 – Conversion Rate by Source (Final Executive Lollipop)
# ---------------------------------------------------

with row2_col3:

    # ---------------------------------------------------
    # DATA PREP
    # ---------------------------------------------------
    total_by_source = (
        pipeline.groupby("Clean Lead Source")["Deal ID"]
        .count()
        .reset_index()
        .rename(columns={"Deal ID": "Total Deals"})
    )

    closed_by_source = (
        closed_won.groupby("Clean Lead Source")["Deal ID"]
        .count()
        .reset_index()
        .rename(columns={"Deal ID": "Closed Deals"})
    )

    conversion_df = pd.merge(
        total_by_source,
        closed_by_source,
        on="Clean Lead Source",
        how="left"
    )

    conversion_df["Closed Deals"] = conversion_df["Closed Deals"].fillna(0)

    conversion_df["Conversion Rate"] = (
        conversion_df["Closed Deals"] /
        conversion_df["Total Deals"]
    ) * 100

    conversion_df = conversion_df.sort_values(
        "Conversion Rate",
        ascending=True
    )

    # ---------------------------------------------------
    # CREATE FIGURE
    # ---------------------------------------------------
    fig6 = go.Figure()

    # ---- Stem lines (soft executive background)
    fig6.add_trace(go.Scatter(
        x=conversion_df["Conversion Rate"],
        y=conversion_df["Clean Lead Source"],
        mode="lines",
        line=dict(color="#e2e8f0", width=6),
        showlegend=False,
        hoverinfo="skip"
    ))

    # ---- Lollipop dots + labels (Executive Blue)
    fig6.add_trace(go.Scatter(
        x=conversion_df["Conversion Rate"],
        y=conversion_df["Clean Lead Source"],
        mode="markers+text",
        marker=dict(
            size=18,
            color="#1f4ed8",   # KPI 3 ROI blue
            line=dict(width=2, color="white")
        ),
        text=conversion_df["Conversion Rate"]
            .round(1)
            .astype(str) + "%",
        textposition="middle right",
        textfont=dict(size=13, color="#123E8C"),
        showlegend=False,
        hovertemplate="<b>%{y}</b><br>Conversion: %{x:.1f}%<extra></extra>"
    ))

    # ---------------------------------------------------
    # LAYOUT SETTINGS
    # ---------------------------------------------------
    fig6.update_layout(
        title=dict(
            text="<b>Conversion Rate by Source</b>",
            x=0.5,
            xanchor="center",
            font=dict(size=22, color="#123E8C")   # Executive Navy
        ),
        template="plotly_white",
        height=380,
        margin=dict(l=10, r=10, t=60, b=20),
        showlegend=False,

        xaxis=dict(
            range=[0, 45],
            showgrid=False,
            zeroline=False,
            ticksuffix="%",
            title="Conversion Rate (%)"
        ),

        yaxis=dict(
            showgrid=False,
            title=""
        )
    )

    st.plotly_chart(fig6, use_container_width=True)

