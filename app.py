import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------
st.set_page_config(
    page_title="Nexus Distribution Intelligence",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --------------------------------------------------
# MODERN DARK UI
# --------------------------------------------------
st.markdown("""
<style>
html, body, [data-testid="stAppViewContainer"] {
    background: radial-gradient(circle at top left, #1b1f2e, #0f111a);
    color: white;
    overflow: hidden;
}
header, footer, #MainMenu {visibility: hidden;}
.block-container {padding: 1rem 2rem !important;}

.kpi-card {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 14px;
    padding: 14px;
}
.kpi-title {
    font-size: 0.7rem;
    color: #888;
    text-transform: uppercase;
    font-weight: 700;
}
.kpi-value {
    font-size: 1.4rem;
    font-weight: 800;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# GENERATE DISTRIBUTION DATA
# --------------------------------------------------
@st.cache_data
def generate_data():
    np.random.seed(42)

    territories = ["South", "Central", "North"]
    reps = ["Ali", "Ahmed", "Usman", "Hassan"]
    customers = [f"Customer {i}" for i in range(1, 31)]
    products = ["Oil", "Flour", "Rice", "Sugar", "Beverages"]

    dates = pd.date_range(end=datetime.today(), periods=60)

    data = []

    for _ in range(1500):
        date = np.random.choice(dates)
        territory = np.random.choice(territories)
        rep = np.random.choice(reps)
        customer = np.random.choice(customers)
        product = np.random.choice(products)

        revenue = np.random.randint(50000, 300000)
        cost = revenue * np.random.uniform(0.65, 0.85)
        receivable_days = np.random.randint(0, 120)
        target = np.random.randint(80000, 250000)
        inventory_units = np.random.randint(50, 1000)

        data.append([
            date, territory, rep, customer,
            product, revenue, cost,
            receivable_days, target, inventory_units
        ])

    df = pd.DataFrame(data, columns=[
        "Date", "Territory", "Sales Rep", "Customer",
        "Product", "Revenue", "Cost",
        "Receivable Days", "Target", "Inventory Units"
    ])

    df["Profit"] = df["Revenue"] - df["Cost"]
    df["Margin %"] = (df["Profit"] / df["Revenue"]) * 100

    return df

df = generate_data()

# --------------------------------------------------
# HEADER
# --------------------------------------------------
h1, f1, f2 = st.columns([3,1,1])

with h1:
    st.markdown("<h2>NEXUS <span style='color:#00d4ff;'>DISTRIBUTION</span></h2>", unsafe_allow_html=True)
    st.caption("Cash Flow & Performance Intelligence System")

with f1:
    selected_territory = st.selectbox(
        "Territory",
        ["All"] + list(df["Territory"].unique()),
        label_visibility="collapsed"
    )

with f2:
    selected_rep = st.selectbox(
        "Sales Rep",
        ["All"] + list(df["Sales Rep"].unique()),
        label_visibility="collapsed"
    )

# --------------------------------------------------
# FILTER LOGIC
# --------------------------------------------------
filtered = df.copy()

if selected_territory != "All":
    filtered = filtered[filtered["Territory"] == selected_territory]

if selected_rep != "All":
    filtered = filtered[filtered["Sales Rep"] == selected_rep]

# --------------------------------------------------
# KPI CALCULATIONS
# --------------------------------------------------
total_revenue = filtered["Revenue"].sum()
total_profit = filtered["Profit"].sum()
margin = filtered["Margin %"].mean()

outstanding_receivables = filtered.loc[
    filtered["Receivable Days"] > 0, "Revenue"
].sum()

avg_collection_days = filtered["Receivable Days"].mean()

total_target = filtered["Target"].sum()
achievement = (total_revenue / total_target) * 100 if total_target else 0

# --------------------------------------------------
# KPI ROW
# --------------------------------------------------
k1, k2, k3, k4, k5 = st.columns(5)

def render_kpi(col, title, value, suffix=""):
    with col:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">{title}</div>
            <div class="kpi-value">{value} <span style='font-size: 0.75rem'>{suffix}</span></div>
        </div>
        """, unsafe_allow_html=True)

render_kpi(k1, "Revenue", f"{total_revenue/1e6:.2f}M", "PKR")
render_kpi(k2, "Gross Margin", f"{margin:.1f}", "%")
render_kpi(k3, "Outstanding Receivables", f"{outstanding_receivables/1e6:.2f}M", "PKR")
render_kpi(k4, "Avg Collection Days", f"{avg_collection_days:.0f}")
render_kpi(k5, "Target Achievement", f"{achievement:.0f}", "%")

st.html("<br>")
st.html("<br>")

# --------------------------------------------------
# MAIN GRID
# --------------------------------------------------
c1, c2, c3 = st.columns([2,1,1])

# -------- Sales vs Target Trend --------
with c1:
    trend = filtered.groupby("Date")[["Revenue","Target"]].sum().reset_index()

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=trend["Date"], y=trend["Revenue"],
        mode='lines', name='Revenue',
        line=dict(color="#00d4ff")
    ))
    fig.add_trace(go.Scatter(
        x=trend["Date"], y=trend["Target"],
        mode='lines', name='Target',
        line=dict(color="#ff4b4b", dash="dash")
    ))

    fig.update_layout(
        height=350,
        margin=dict(l=0,r=0,t=0,b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor="#222")
    )

    st.plotly_chart(fig, use_container_width=True)

# -------- Receivables Aging --------
with c2:
    aging = pd.cut(
        filtered["Receivable Days"],
        bins=[-1,30,60,90,120],
        labels=["0-30","31-60","61-90","90+"]
    )

    aging_df = aging.value_counts().reset_index()
    aging_df.columns = ["Bucket","Count"]

    fig_pie = px.pie(
        aging_df,
        names="Bucket",
        values="Count",
        hole=0.6,
        color_discrete_sequence=px.colors.sequential.Reds
    )

    fig_pie.update_layout(
        height=300,
        margin=dict(l=0,r=0,t=0,b=0),
        showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(fig_pie, use_container_width=True)

# -------- Top Overdue Customers --------
with c3:
    overdue = filtered[filtered["Receivable Days"] > 60] \
        .groupby("Customer")["Revenue"] \
        .sum() \
        .sort_values(ascending=False) \
        .head(5)

    st.markdown("#### High Risk Customers")

    for cust, value in overdue.items():
        st.markdown(f"""
        <div style="background:rgba(255,255,255,0.03);
                    border-left:3px solid #ff4b4b;
                    padding:8px;
                    margin-bottom:6px;
                    border-radius:6px;">
            <div style="display:flex;justify-content:space-between;">
                <span style="font-size:0.8rem;">{cust}</span>
                <span style="color:#ff4b4b;font-weight:700;">
                    {value/1e6:.2f}M
                </span>
            </div>
        </div>
        """, unsafe_allow_html=True)
