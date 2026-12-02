from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


st.set_page_config(
    page_title="Executive BI Dashboard",
    page_icon="📊",
    layout="wide",
)

DATA_PATH = Path(__file__).parent / "data" / "superstore.csv"


TARGET_MARGIN = 12.0



@st.cache_data
def load_data(path):
    df = pd.read_csv(path, encoding="latin-1")
    df["Order Date"] = pd.to_datetime(df["Order Date"], format="%m/%d/%Y")
    df["Ship Date"] = pd.to_datetime(df["Ship Date"], format="%m/%d/%Y")
    return df


if not DATA_PATH.exists():
    st.error(f"Data file not found: {DATA_PATH}. Put superstore.csv inside the data folder.")
    st.stop()

df = load_data(DATA_PATH)


st.sidebar.header("🎛️ Filters")

min_date = df["Order Date"].min().date()
max_date = df["Order Date"].max().date()


default_start = max(min_date, date(max_date.year, 1, 1))

date_range = st.sidebar.date_input(
    "Order date range",
    value=(default_start, max_date),
    min_value=min_date,
    max_value=max_date,
)

all_regions = sorted(df["Region"].unique())
all_categories = sorted(df["Category"].unique())
all_segments = sorted(df["Segment"].unique())

regions = st.sidebar.multiselect("Region", all_regions, default=all_regions)
categories = st.sidebar.multiselect("Category", all_categories, default=all_categories)
segments = st.sidebar.multiselect("Segment", all_segments, default=all_segments)


if len(date_range) != 2:
    st.info("Please select both a start date and an end date.")
    st.stop()

start_date, end_date = date_range


base = df[
    (df["Region"].isin(regions))
    & (df["Category"].isin(categories))
    & (df["Segment"].isin(segments))
]

order_day = base["Order Date"].dt.date

filtered = base[(order_day >= start_date) & (order_day <= end_date)]


period_days = (end_date - start_date).days + 1
prev_end = start_date - timedelta(days=1)
prev_start = prev_end - timedelta(days=period_days - 1)
previous = base[(order_day >= prev_start) & (order_day <= prev_end)]


if filtered.empty:
    st.warning("No data matches the selected filters. Try widening your selection.")
    st.stop()



def calc_kpis(data):
    sales = data["Sales"].sum()
    profit = data["Profit"].sum()
    orders = data["Order ID"].nunique()
    margin = profit / sales * 100 if sales else 0
    return sales, profit, margin, orders


def pct_change(now, before):
    """Percent change as text like '+12.3%' (None if there is nothing to compare)."""
    if before == 0:
        return None
    return f"{(now - before) / abs(before) * 100:+.1f}%"


sales, profit, margin, orders = calc_kpis(filtered)
has_prev = not previous.empty
if has_prev:
    p_sales, p_profit, p_margin, p_orders = calc_kpis(previous)


st.title("📊 Executive BI Dashboard")
st.caption("Superstore sales, 2014-2017")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "💰 Revenue",
    f"${sales:,.0f}",
    delta=pct_change(sales, p_sales) if has_prev else None,
)
c2.metric(
    "📈 Profit",
    f"${profit:,.0f}",
    delta=pct_change(profit, p_profit) if has_prev else None,
)
c3.metric(
    "🎯 Profit Margin",
    f"{margin:.1f}%",
    delta=f"{margin - p_margin:+.1f} pp" if has_prev else None,
)
c4.metric(
    "🧾 Orders",
    f"{orders:,}",
    delta=pct_change(orders, p_orders) if has_prev else None,
)

if has_prev:
    st.caption(f"Change vs. the previous period ({prev_start} to {prev_end}). pp = percentage points.")
else:
    st.caption("No earlier data to compare with for this date range.")


st.subheader("🧠 Automated Insights")


gap = margin - TARGET_MARGIN
if gap >= 0:
    st.success(
        f"✅ Profit margin is **{margin:.1f}%**, which is {gap:.1f} pp above the {TARGET_MARGIN:.0f}% target."
    )
else:
    st.warning(
        f"⚠️ Profit margin is **{margin:.1f}%**, which is {abs(gap):.1f} pp below the {TARGET_MARGIN:.0f}% target."
    )


profit_by_sub = filtered.groupby("Sub-Category")["Profit"].sum().sort_values()
worst_name = profit_by_sub.index[0]
worst_value = profit_by_sub.iloc[0]
if worst_value < 0:
    st.error(
        f"🔻 **{worst_name}** is the biggest loss-maker: **${abs(worst_value):,.0f}** lost in this period."
    )
else:
    st.success("✅ Every sub-category is profitable in this period.")


heavy = filtered[filtered["Discount"] >= 0.20]
if not heavy.empty:
    heavy_share = len(heavy) / len(filtered) * 100
    heavy_profit = heavy["Profit"].sum()
    if heavy_profit < 0:
        st.error(
            f"💸 **{heavy_share:.0f}%** of order lines have a discount of 20% or more, "
            f"and together they lost **${abs(heavy_profit):,.0f}**."
        )
    else:
        st.info(
            f"💸 **{heavy_share:.0f}%** of order lines have a discount of 20% or more, "
            f"and together they made **${heavy_profit:,.0f}**."
        )


st.sidebar.divider()
st.sidebar.download_button(
    label="⬇️ Download filtered data (CSV)",
    data=filtered.to_csv(index=False).encode("utf-8-sig"),
    file_name="filtered_superstore.csv",
    mime="text/csv",
)


GREEN = "#2e9e6b"
RED = "#d64550"
BLUE = "#3b6fd4"


st.subheader("📅 Trend: Revenue and Profit by month")

monthly = (
    filtered.groupby(filtered["Order Date"].dt.to_period("M").dt.to_timestamp())[["Sales", "Profit"]]
    .sum()
    .reset_index()
)

fig_trend = px.line(
    monthly,
    x="Order Date",
    y=["Sales", "Profit"],
    markers=True,
    labels={"value": "USD", "variable": "", "Order Date": "Month"},
    color_discrete_map={"Sales": BLUE, "Profit": GREEN},
    template="plotly_white",
)
fig_trend.update_layout(hovermode="x unified", legend_title_text="")
fig_trend.update_yaxes(tickprefix="$", tickformat=",.0f")
st.plotly_chart(fig_trend)

left, right = st.columns(2)


with left:
    st.subheader("🏷️ Comparison: Profit by Sub-Category")

    by_sub = (
        filtered.groupby("Sub-Category", as_index=False)["Profit"]
        .sum()
        .sort_values("Profit")
    )
    by_sub["Result"] = by_sub["Profit"].apply(lambda v: "Profit" if v >= 0 else "Loss")

    fig_sub = px.bar(
        by_sub,
        x="Profit",
        y="Sub-Category",
        orientation="h",
        color="Result",
        color_discrete_map={"Profit": GREEN, "Loss": RED},
        template="plotly_white",
    )
    fig_sub.update_layout(showlegend=False, yaxis_title="")
    fig_sub.update_xaxes(tickprefix="$", tickformat=",.0f")
    st.plotly_chart(fig_sub)


with right:
    st.subheader("🔗 Relationship: Discount vs Profit")

    fig_rel = px.scatter(
        filtered,
        x="Discount",
        y="Profit",
        color="Category",
        opacity=0.5,
        hover_data=["Sub-Category", "Sales"],
        template="plotly_white",
    )
    fig_rel.add_hline(y=0, line_dash="dot", line_color="gray")
    fig_rel.update_xaxes(tickformat=".0%")
    fig_rel.update_yaxes(tickprefix="$", tickformat=",.0f")
    st.plotly_chart(fig_rel)

with st.expander("Preview filtered data"):
    st.write(f"Rows after filtering: **{len(filtered):,}** out of {len(df):,}")
    st.dataframe(filtered.head(10))
