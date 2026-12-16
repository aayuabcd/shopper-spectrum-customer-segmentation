import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Shopper Spectrum | Intelligence",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- PREMIUM CSS ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');

:root {
    --bg: #080B16;
    --panel: #11172A;
    --panel2: #151D34;
    --text: #F4F6FF;
    --muted: #929BB8;
    --purple: #9B8CFF;
    --cyan: #51D9E8;
    --pink: #F28ACB;
    --border: rgba(255,255,255,.09);
}

.stApp {
    background:
      radial-gradient(ellipse at 10% 0%, rgba(101,77,220,.18), transparent 35%),
      radial-gradient(ellipse at 95% 15%, rgba(32,174,204,.12), transparent 30%),
      var(--bg);
    color: var(--text);
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    background: #0D1222;
    border-right: 1px solid var(--border);
}

[data-testid="stSidebar"] * {
    color: #E7E9F8;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

h1, h2, h3 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: #F7F8FF !important;
}

.hero {
    padding: 35px 38px;
    border: 1px solid rgba(155,140,255,.28);
    border-radius: 25px;
    background: linear-gradient(115deg, #1B2142 0%, #30235B 48%, #12394B 100%);
    box-shadow: 0 15px 50px rgba(0,0,0,.25);
    margin-bottom: 28px;
    position: relative;
    overflow: hidden;
}

.hero:after {
    content: "✦";
    position: absolute;
    right: 55px;
    top: -35px;
    font-size: 190px;
    color: rgba(255,255,255,.07);
}

.hero-tag {
    display: inline-block;
    padding: 7px 13px;
    border-radius: 30px;
    background: rgba(255,255,255,.12);
    border: 1px solid rgba(255,255,255,.15);
    color: #D9D2FF;
    font-size: 11px;
    letter-spacing: 1.5px;
    font-weight: 700;
}

.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(34px, 5vw, 52px);
    font-weight: 700;
    letter-spacing: -2px;
    margin: 15px 0 5px;
    color: white;
}

.hero-sub {
    color: #D0D4F2;
    font-size: 15px;
    max-width: 650px;
    line-height: 1.7;
}

.section-label {
    color: #A99CFF;
    font-size: 11px;
    letter-spacing: 2px;
    font-weight: 800;
    margin: 28px 0 12px;
}

.metric-card {
    background: linear-gradient(145deg, #171F38, #101629);
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 21px 22px;
    min-height: 125px;
    box-shadow: 0 8px 25px rgba(0,0,0,.14);
}

.metric-label {
    color: #A3ACC8;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: .5px;
}

.metric-value {
    font-family: 'Space Grotesk', sans-serif;
    color: #FFFFFF;
    font-size: clamp(22px, 2.5vw, 30px);
    font-weight: 700;
    margin-top: 13px;
    letter-spacing: -.8px;
}

.metric-icon {
    color: #A99CFF;
    font-size: 20px;
    float: right;
}

.panel {
    background: linear-gradient(145deg, #151D34, #101629);
    border: 1px solid var(--border);
    border-radius: 19px;
    padding: 20px;
    margin-bottom: 18px;
}

.panel-title {
    color: #F3F4FF;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 17px;
    font-weight: 600;
    margin-bottom: 4px;
}

.panel-caption {
    color: #929BB8;
    font-size: 12px;
    margin-bottom: 14px;
}

.segment-card {
    background: linear-gradient(145deg, #1A2340, #11182C);
    border: 1px solid rgba(155,140,255,.2);
    padding: 18px;
    border-radius: 16px;
    min-height: 112px;
}

.segment-number {
    color: #A99CFF;
    font-size: 11px;
    letter-spacing: 1px;
    font-weight: 800;
}

.segment-value {
    color: white;
    font-size: 27px;
    font-weight: 700;
    font-family: 'Space Grotesk', sans-serif;
    margin-top: 9px;
}

.segment-caption {
    color: #9BA5C3;
    font-size: 11px;
}

div[data-testid="stTabs"] button {
    color: #AEB7D2;
    font-weight: 600;
}

div[data-testid="stTabs"] button[aria-selected="true"] {
    color: #B7AAFF;
}

.stButton button, .stDownloadButton button {
    background: linear-gradient(100deg, #7563E8, #398EBD);
    color: white !important;
    border: none;
    border-radius: 10px;
    font-weight: 700;
}

.stButton button:hover, .stDownloadButton button:hover {
    border: 1px solid #B6A9FF;
    color: white !important;
}

[data-testid="stDataFrame"] {
    border: 1px solid var(--border);
    border-radius: 12px;
}

hr {
    border-color: var(--border);
}

footer {visibility: hidden;}
#MainMenu {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# ---------------- LOAD DATA ----------------
@st.cache_data
def load_data():
    transactions = pd.read_csv(
        "data/processed/cleaned_retail.csv",
        parse_dates=["InvoiceDate"]
    )
    customers = pd.read_csv("data/processed/customer_segments.csv")
    metrics = pd.read_csv("reports/clustering_metrics.csv")
    return transactions, customers, metrics


try:
    df, customers, metrics = load_data()
except Exception as error:
    st.error(f"Could not load project data: {error}")
    st.stop()


# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown("## ✦ SHOPPER SPECTRUM")
    st.caption("CUSTOMER INTELLIGENCE PLATFORM")
    st.divider()

    st.markdown("### Dashboard Filters")

    available_clusters = sorted(customers["Cluster"].unique())
    selected_clusters = st.multiselect(
        "Customer segments",
        available_clusters,
        default=available_clusters
    )

    available_countries = sorted(df["Country"].dropna().unique())
    selected_countries = st.multiselect(
        "Countries",
        available_countries,
        default=available_countries
    )

    st.divider()
    st.markdown("### About this project")
    st.caption(
        "An interactive retail analytics platform using "
        "RFM feature engineering and K-Means clustering."
    )
    st.markdown("**Technology**")
    st.caption("Python · Pandas · Scikit-learn · Plotly · Streamlit")

    st.divider()
    st.caption("SHOPPER SPECTRUM  |  2026")


# ---------------- FILTER DATA ----------------
filtered_customers = customers[
    customers["Cluster"].isin(selected_clusters)
].copy()

filtered_transactions = df[
    df["Country"].isin(selected_countries)
].copy()

filtered_transactions = filtered_transactions[
    filtered_transactions["CustomerID"].isin(
        filtered_customers["CustomerID"]
    )
]

# ---------------- HERO ----------------
st.markdown("""
<div class="hero">
    <span class="hero-tag">✦ RETAIL INTELLIGENCE · CUSTOMER ANALYTICS</span>
    <div class="hero-title">Shopper Spectrum</div>
    <div class="hero-sub">
        Discover customer behaviour. Understand purchasing patterns.
        Turn retail data into smarter business decisions through
        intelligent customer segmentation.
    </div>
</div>
""", unsafe_allow_html=True)


# ---------------- KPI CARDS ----------------
st.markdown('<div class="section-label">01 — BUSINESS OVERVIEW</div>',
            unsafe_allow_html=True)

total_customers = len(filtered_customers)
total_revenue = filtered_transactions["TotalAmount"].sum()
total_orders = filtered_transactions["InvoiceNo"].nunique()
avg_order = total_revenue / total_orders if total_orders else 0

kpis = [
    ("TOTAL CUSTOMERS", f"{total_customers:,}", "♙"),
    ("TOTAL REVENUE", f"£{total_revenue:,.2f}", "↗"),
    ("TOTAL ORDERS", f"{total_orders:,}", "▤"),
    ("AVERAGE ORDER VALUE", f"£{avg_order:,.2f}", "◈")
]

cols = st.columns(4)
for col, (label, value, icon) in zip(cols, kpis):
    with col:
        st.markdown(f"""
        <div class="metric-card">
            <span class="metric-icon">{icon}</span>
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
        </div>
        """, unsafe_allow_html=True)


# ---------------- CHART THEME ----------------
CHART_TEMPLATE = "plotly_dark"
COLORS = ["#9B8CFF", "#51D9E8", "#F28ACB", "#F5C76B",
          "#6FD6A5", "#7EA8FF", "#FF927E", "#B9A2FF"]

def style_chart(fig, height=340):
    fig.update_layout(
        template=CHART_TEMPLATE,
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans", color="#DDE2F5"),
        margin=dict(l=15, r=15, t=45, b=15),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color="#C4CBE0")
        )
    )
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(
        gridcolor="rgba(255,255,255,.08)",
        zeroline=False
    )
    return fig


# ---------------- TABS ----------------
overview, segmentation, explorer, model_tab = st.tabs([
    "✦ Overview",
    "◈ Segmentation",
    "♙ Customer Explorer",
    "⚙ Model Insights"
])


# ---------------- OVERVIEW TAB ----------------
with overview:
    st.markdown('<div class="section-label">02 — BUSINESS PERFORMANCE</div>',
                unsafe_allow_html=True)

    left, right = st.columns(2)

    with left:
        st.markdown('<div class="panel"><div class="panel-title">Revenue Trend</div><div class="panel-caption">Monthly sales performance</div>',
                    unsafe_allow_html=True)

        monthly = (
            filtered_transactions
            .assign(Month=lambda x: x["InvoiceDate"].dt.to_period("M").astype(str))
            .groupby("Month")["TotalAmount"]
            .sum()
            .reset_index()
        )

        fig = px.area(
            monthly, x="Month", y="TotalAmount",
            color_discrete_sequence=["#9B8CFF"],
            markers=True
        )
        fig.update_traces(
            fillcolor="rgba(155,140,255,.16)",
            line=dict(width=3)
        )
        st.plotly_chart(style_chart(fig), width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown('<div class="panel"><div class="panel-title">Sales by Country</div><div class="panel-caption">Top 10 markets by revenue</div>',
                    unsafe_allow_html=True)

        country_sales = (
            filtered_transactions.groupby("Country")["TotalAmount"]
            .sum().nlargest(10).reset_index()
            .sort_values("TotalAmount")
        )

        fig = px.bar(
            country_sales, x="TotalAmount", y="Country",
            orientation="h",
            color="TotalAmount",
            color_continuous_scale=["#34305F", "#51D9E8"]
        )
        fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(style_chart(fig), width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="section-label">03 — CUSTOMER VALUE</div>',
                unsafe_allow_html=True)

    left, right = st.columns(2)

    with left:
        st.markdown('<div class="panel"><div class="panel-title">Purchase Frequency vs Monetary Value</div><div class="panel-caption">Customer purchasing behaviour</div>',
                    unsafe_allow_html=True)

        fig = px.scatter(
            filtered_customers,
            x="Frequency",
            y="Monetary",
            color="Cluster",
            size="Monetary",
            hover_data=["CustomerID", "Recency"],
            color_discrete_sequence=COLORS
        )
        st.plotly_chart(style_chart(fig), width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown('<div class="panel"><div class="panel-title">Customer Recency Distribution</div><div class="panel-caption">Days since the latest purchase</div>',
                    unsafe_allow_html=True)

        fig = px.histogram(
            filtered_customers,
            x="Recency",
            color="Cluster",
            nbins=30,
            color_discrete_sequence=COLORS
        )
        st.plotly_chart(style_chart(fig), width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)


# ---------------- SEGMENTATION TAB ----------------
with segmentation:
    st.markdown('<div class="section-label">04 — CUSTOMER SEGMENTATION</div>',
                unsafe_allow_html=True)

    if filtered_customers.empty:
        st.info("Select at least one customer segment.")
    else:
        profile = (
            filtered_customers.groupby("Cluster")
            [["Recency", "Frequency", "Monetary"]]
            .mean().round(2).reset_index()
        )

        cols = st.columns(min(len(profile), 4))
        for col, (_, row) in zip(cols, profile.iterrows()):
            count = (filtered_customers["Cluster"] == row["Cluster"]).sum()
            with col:
                st.markdown(f"""
                <div class="segment-card">
                    <div class="segment-number">CUSTOMER SEGMENT {int(row['Cluster'])}</div>
                    <div class="segment-value">{count:,}</div>
                    <div class="segment-caption">Customers in this segment</div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("### Customer Distribution")
        left, right = st.columns(2)

        counts = (
            filtered_customers.groupby("Cluster")
            .size().reset_index(name="Customers")
        )

        with left:
            fig = px.pie(
                counts, names="Cluster", values="Customers",
                hole=.65, color_discrete_sequence=COLORS
            )
            fig.update_traces(
                textposition="inside",
                textinfo="percent+label"
            )
            st.plotly_chart(style_chart(fig), width="stretch")

        with right:
            fig = px.bar(
                counts, x="Cluster", y="Customers",
                color="Cluster", text="Customers",
                color_discrete_sequence=COLORS
            )
            st.plotly_chart(style_chart(fig), width="stretch")

        st.markdown("### RFM Segment Profiles")
        st.dataframe(profile, width="stretch", hide_index=True)

        st.markdown("### Revenue Contribution by Segment")
        revenue = (
            filtered_transactions.merge(
                filtered_customers[["CustomerID", "Cluster"]],
                on="CustomerID",
                how="inner"
            )
            .groupby("Cluster")["TotalAmount"]
            .sum().reset_index()
        )

        fig = px.bar(
            revenue, x="Cluster", y="TotalAmount",
            color="Cluster", text_auto=".2s",
            color_discrete_sequence=COLORS
        )
        st.plotly_chart(style_chart(fig), width="stretch")


# ---------------- CUSTOMER EXPLORER ----------------
with explorer:
    st.markdown('<div class="section-label">05 — CUSTOMER INTELLIGENCE</div>',
                unsafe_allow_html=True)

    st.markdown("### Explore your customers")
    st.caption("Search customer IDs and inspect their purchasing behaviour.")

    search_id = st.text_input("Search by Customer ID", placeholder="Example: 17850")

    display_customers = filtered_customers.copy()

    if search_id.strip():
        display_customers = display_customers[
            display_customers["CustomerID"].astype(str).str.contains(
                search_id.strip(), regex=False
            )
        ]

    st.markdown(f"**{len(display_customers):,} customers found**")

    st.dataframe(
        display_customers.sort_values("Monetary", ascending=False),
        width="stretch",
        hide_index=True
    )

    if not display_customers.empty and search_id.strip():
        selected = display_customers.iloc[0]

        st.markdown("### Customer Profile")
        a, b, c, d = st.columns(4)
        a.metric("Customer ID", int(selected["CustomerID"]))
        b.metric("Segment", int(selected["Cluster"]))
        c.metric("Frequency", int(selected["Frequency"]))
        d.metric("Monetary", f"£{selected['Monetary']:,.2f}")

        st.metric("Recency", f"{int(selected['Recency'])} days")

    st.download_button(
        "↓ Download Customer Segments",
        data=display_customers.to_csv(index=False).encode("utf-8"),
        file_name="shopper_spectrum_customers.csv",
        mime="text/csv"
    )


# ---------------- MODEL INSIGHTS ----------------
with model_tab:
    st.markdown('<div class="section-label">06 — MACHINE LEARNING PERFORMANCE</div>',
                unsafe_allow_html=True)

    best = metrics.loc[metrics["Silhouette Score"].idxmax()]

    a, b = st.columns(2)
    a.metric("Selected Clusters", int(best["Clusters"]))
    b.metric("Best Silhouette Score", f"{best['Silhouette Score']:.4f}")

    st.markdown("### Cluster Evaluation")
    st.caption("Compare inertia and silhouette scores across tested cluster counts.")

    left, right = st.columns(2)

    with left:
        fig = px.line(
            metrics, x="Clusters", y="Inertia",
            markers=True,
            color_discrete_sequence=["#9B8CFF"]
        )
        st.plotly_chart(style_chart(fig), width="stretch")

    with right:
        fig = px.line(
            metrics, x="Clusters", y="Silhouette Score",
            markers=True,
            color_discrete_sequence=["#51D9E8"]
        )
        st.plotly_chart(style_chart(fig), width="stretch")

    st.markdown("### Model Metrics")
    st.dataframe(metrics, width="stretch", hide_index=True)

    st.info(
        "The highest silhouette score among the tested cluster counts "
        "is reported above. It is a model-selection aid, not proof that "
        "the resulting customer segments are commercially optimal."
    )


# ---------------- FOOTER ----------------
st.divider()
st.markdown("""
<div style="text-align:center; padding:20px 0 5px;">
    <div style="font-family:Space Grotesk; color:#B9ADFF;
                font-size:18px; font-weight:700;">
        ✦ SHOPPER SPECTRUM
    </div>
    <div style="color:#818BAA; font-size:11px; margin-top:7px;">
        CUSTOMER SEGMENTATION · RETAIL ANALYTICS · MACHINE LEARNING
    </div>
    <div style="color:#626D8D; font-size:10px; margin-top:7px;">
        Built with Python · Pandas · Scikit-learn · Plotly · Streamlit
    </div>
</div>
""", unsafe_allow_html=True)
