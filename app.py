"""EV Charging Sessions in India — interactive EDA dashboard (Streamlit)."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import data_utils as du

st.set_page_config(page_title="EV Charging Analytics · India", page_icon="⚡",
                   layout="wide", initial_sidebar_state="expanded")

# ───────────────────────── Styling ─────────────────────────
ACCENT = "#D6AA68"
PALETTE = ["#D6AA68", "#8293A6", "#78A296", "#B87979", "#A395B8", "#78A6B0", "#C58B67", "#A0A0A0"]
STATUS_COLORS = {"Completed": "#78A296", "Interrupted": "#D6AA68", "Failed to Start": "#B87979"}
CHARGER_ORDER = ["Level 1 (Slow AC)", "Level 2 (AC)", "DC Fast Charger"]

st.markdown("""
<style>
.stApp{background:#050505;color:#f2f0ec}
[data-testid="stAppViewContainer"],[data-testid="stHeader"]{background:#050505}
.block-container{padding-top:1.6rem;max-width:1400px}
h1,h2,h3{letter-spacing:-.03em}
.hero{position:relative;overflow:hidden;padding:1.7rem 1.9rem 1.5rem;border-radius:4px;
  margin-bottom:1rem;background:#0a0a0a;border:1px solid #242321;border-top:2px solid #D6AA68}
.hero-kicker{display:flex;align-items:center;gap:.55rem;color:#aaa49a;font-size:.7rem;
  font-weight:700;letter-spacing:.19em;text-transform:uppercase;margin-bottom:.6rem}
.hero-mark{color:#D6AA68;font-size:1rem}
.hero h1{margin:0;font-size:clamp(2rem,4vw,3rem);line-height:1.08;font-weight:750;letter-spacing:-.055em}
.hero h1 span{color:#D6AA68}
.hero p{margin:.65rem 0 0;color:#a6a29c;font-size:.9rem;letter-spacing:.015em}
.kpi{background:#0b0b0b;border:1px solid #262523;border-radius:5px;padding:.9rem 1.1rem}
.kpi .l{font-size:.72rem;text-transform:uppercase;letter-spacing:.08em;color:#aaa49a}
.kpi .v{font-size:1.4rem;font-weight:700;margin-top:.15rem;white-space:nowrap}
.kpi .s{font-size:.72rem;color:#85817a;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.note{border-left:2px solid #D6AA68;background:#0b0b0b;padding:.7rem 1rem;border-radius:0 3px 3px 0;
  color:#c8c4bd;font-size:.9rem;margin:.4rem 0 1rem}
.note b{color:#D6AA68}
.sec{color:#aaa49a;font-size:.75rem;text-transform:uppercase;letter-spacing:.14em;margin:1.2rem 0 .3rem}
[data-testid="stSidebar"]{background:#080808;border-right:1px solid #262523}
div[data-testid="stTabs"] button{font-weight:600}
</style>""", unsafe_allow_html=True)


def style(fig: go.Figure, h: int = 420, legend: bool = True) -> go.Figure:
    fig.update_layout(template="plotly_dark", height=h, paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=10, r=10, t=50, b=10),
                      font=dict(family="Inter, sans-serif", size=13), showlegend=legend,
                      title=dict(font=dict(size=16), x=0.0),
                      colorway=PALETTE, legend=dict(title_text="", orientation="h", y=-0.2))
    fig.update_xaxes(gridcolor="#292724", zeroline=False)
    fig.update_yaxes(gridcolor="#292724", zeroline=False)
    for ax in (fig.layout.xaxis, fig.layout.yaxis):   # human-friendly axis titles
        t = ax.title.text if ax.title is not None else None
        if t and ("_" in t or t.islower()):
            ax.title.text = pretty(t)
    return fig


def show(fig, h=420, legend=True):
    st.plotly_chart(style(fig, h, legend), width="stretch", config={"displaylogo": False})


def note(text: str):
    st.markdown(f'<div class="note">{text}</div>', unsafe_allow_html=True)


def kpi(col, label, value, sub=""):
    col.markdown(f'<div class="kpi"><div class="l">{label}</div><div class="v">{value}</div>'
                 f'<div class="s">{sub}</div></div>', unsafe_allow_html=True)


def pretty(c: str) -> str:
    return (c.replace("_", " ").replace(" inr", " (INR)").replace("kWh", "(kWh)")
            .replace(" min", " (min)").replace(" km", " (km)").replace(" percent", " (%)").title()
            .replace("Kwh", "kWh").replace("Inr", "INR"))


# ───────────────────────── Data ─────────────────────────
@st.cache_data(show_spinner="Loading & cleaning data…")
def load_raw(path: str) -> pd.DataFrame:
    return pd.read_csv(path)


@st.cache_data(show_spinner="Cleaning data…")
def get_clean(raw: pd.DataFrame):
    return du.clean(raw)


def get_data():
    with st.sidebar:
        st.markdown("### ⚡ EV Charging Analytics")
        up = st.file_uploader("Upload dataset (CSV)", type="csv",
                              help="Optional. Otherwise eda_ev_charging_dataset.csv next to app.py is used.")
    if up is not None:
        raw = pd.read_csv(up)
    else:
        p = du.find_default_csv()
        if p is None:
            st.markdown('<div class="hero"><div class="hero-kicker"><span class="hero-mark">⚡</span>India · Electric Mobility</div>'
                        '<h1>EV Charging <span>Analytics</span></h1>'
                        '<p>Dataset not found.</p></div>', unsafe_allow_html=True)
            st.info(f"Place **{du.DEFAULT_CSV}** in the same folder as `app.py` (or in `data/`), "
                    "or upload the CSV from the sidebar.")
            st.stop()
        raw = load_raw(str(p))
    missing = du.validate_columns(raw)
    if missing:
        st.error(f"The CSV is missing required columns: {', '.join(missing)}")
        st.stop()
    return get_clean(raw)


df_all, report = get_data()
NUM_COLS = ["battery_capacity_kWh", "start_soc_percent", "end_soc_percent", "energy_consumed_kWh",
            "charging_duration_min", "price_per_kWh_inr", "total_cost_inr", "queue_wait_time_min",
            "station_total_ports", "ports_in_use_at_start", "station_utilization_percent",
            "distance_to_next_station_km", "station_age_years"]
CAT_COLS = ["city", "state", "region", "charger_level", "connector_type", "network_operator",
            "vehicle_type", "weather_condition", "renewable_source_flag", "fault_reported",
            "session_status", "is_weekend"]

# ───────────────────────── Sidebar: nav + filters ─────────────────────────
PAGES = ["🏠 Overview", "🧹 Data Quality", "📊 Univariate", "🔗 Bivariate",
         "🧩 Multivariate", "📐 Pivot Tables", "💡 Insights"]
with st.sidebar:
    page = st.radio("Navigate", PAGES, label_visibility="collapsed")
    st.markdown("---")
    st.markdown("**Filters** (apply to every page except Data Quality)")
    years = sorted(df_all["year"].unique())
    f_year = st.multiselect("Year", years, default=years)
    f_region = st.multiselect("Region", sorted(df_all["region"].unique()), default=sorted(df_all["region"].unique()))
    city_opts = sorted(df_all[df_all["region"].isin(f_region)]["city"].unique())
    f_city = st.multiselect("City", city_opts, default=city_opts)
    f_veh = st.multiselect("Vehicle type", sorted(df_all["vehicle_type"].unique()),
                           default=sorted(df_all["vehicle_type"].unique()))
    f_chg = st.multiselect("Charger level", CHARGER_ORDER, default=CHARGER_ORDER)
    f_stat = st.multiselect("Session status", sorted(df_all["session_status"].unique()),
                            default=sorted(df_all["session_status"].unique()))

df = df_all[df_all["year"].isin(f_year) & df_all["region"].isin(f_region) & df_all["city"].isin(f_city)
            & df_all["vehicle_type"].isin(f_veh) & df_all["charger_level"].isin(f_chg)
            & df_all["session_status"].isin(f_stat)]

with st.sidebar:
    st.caption(f"{len(df):,} of {len(df_all):,} sessions selected")

st.markdown(
    f'<div class="hero"><div class="hero-kicker"><span class="hero-mark">⚡</span>India · Electric Mobility</div>'
    f'<h1>EV Charging <span>Sessions in India</span></h1>'
    f'<p>Exploratory data analysis dashboard · {len(df_all):,} cleaned sessions · '
    f'{df_all["city"].nunique()} cities · {df_all["session_date"].min():%b %Y} – {df_all["session_date"].max():%b %Y}</p></div>',
    unsafe_allow_html=True)

if df.empty and page != PAGES[1]:
    st.warning("No sessions match the current filters. Widen the filters in the sidebar.")
    st.stop()


def sample(d: pd.DataFrame, n=10000):
    return d.sample(min(n, len(d)), random_state=42)


# ═════════════════════════ OVERVIEW ═════════════════════════
if page == PAGES[0]:
    c = st.columns(6)
    comp = (df["session_status"] == "Completed").mean() * 100
    kpi(c[0], "Sessions", f"{len(df):,}", f"{df['station_id'].nunique():,} stations")
    kpi(c[1], "Energy delivered", f"{df['energy_consumed_kWh'].sum()/1000:,.1f} MWh", f"median {df['energy_consumed_kWh'].median():.1f} kWh/session")
    kpi(c[2], "Revenue", f"₹{df['total_cost_inr'].sum()/1e6:,.2f} M", f"median ₹{df['total_cost_inr'].median():,.0f}/session")
    kpi(c[3], "Completion rate", f"{comp:.1f}%", f"{(df['session_status']=='Failed to Start').mean()*100:.1f}% failed to start")
    kpi(c[4], "Median duration", f"{df['charging_duration_min'].median():.0f} min", "robust to outliers")
    kpi(c[5], "Avg price ₹/kWh", f"₹{df['price_per_kWh_inr'].mean():.2f}", f"{(df['renewable_source_flag']=='Yes').mean()*100:.0f}% renewable")

    st.markdown('<div class="sec">Demand over time</div>', unsafe_allow_html=True)
    a, b = st.columns([3, 1.4])
    ts = df.groupby(df["session_date"].dt.to_period("M").dt.to_timestamp()).size().reset_index(name="Sessions")
    ts.columns = ["Month", "Sessions"]
    with a:
        show(px.area(ts, x="Month", y="Sessions", title="Monthly charging sessions"), 360, False)
    sc = df["session_status"].value_counts().reset_index()
    sc.columns = ["Status", "Sessions"]
    b.plotly_chart(style(px.pie(sc, names="Status", values="Sessions", hole=.62, color="Status",
                                color_discrete_map=STATUS_COLORS, title="Session outcome"), 360),
                   width="stretch", config={"displaylogo": False})

    a, b = st.columns(2)
    cc = df["city"].value_counts().head(10).reset_index()
    cc.columns = ["City", "Sessions"]
    with a:
        show(px.bar(cc.sort_values("Sessions"), x="Sessions", y="City", orientation="h", title="Top 10 cities by sessions"), 380, False)
    vc = df["vehicle_type"].value_counts().reset_index()
    vc.columns = ["Vehicle", "Sessions"]
    with b:
        show(px.bar(vc.sort_values("Sessions"), x="Sessions", y="Vehicle", orientation="h", title="Sessions by vehicle type",
                    color_discrete_sequence=[PALETTE[1]]), 380, False)
    hh = df.groupby("hour_of_day").size().reset_index(name="Sessions")
    peak = hh.loc[hh["Sessions"].idxmax(), "hour_of_day"]
    show(px.bar(hh, x="hour_of_day", y="Sessions", title="Charging demand by hour of day",
                color_discrete_sequence=[PALETTE[2]]), 320, False)
    note(f"<b>Reading this page:</b> demand peaks at <b>{int(peak):02d}:00</b>; "
         f"<b>{cc.iloc[0]['City']}</b> is the busiest city ({cc.iloc[0]['Sessions']:,} sessions).")

# ═════════════════════════ DATA QUALITY ═════════════════════════
elif page == PAGES[1]:
    st.caption("This page always uses the full dataset (filters are ignored) and reproduces the cleaning steps from the notebook.")
    c = st.columns(5)
    kpi(c[0], "Raw rows", f"{report['rows_raw']:,}")
    kpi(c[1], "Duplicates removed", f"{report['duplicates']:,}", "exact duplicate rows")
    kpi(c[2], "Invalid end SoC > 100%", f"{report['invalid_soc']:,}", "set to median")
    kpi(c[3], "Negative energy", f"{report['negative_energy']:,}", "set to median")
    kpi(c[4], "Missing after cleaning", f"{report['missing_after']:,}", f"{report['rows_clean']:,} rows kept")

    t1, t2, t3 = st.tabs(["Missing values", "Outliers (IQR)", "Class balance"])
    with t1:
        m = report["missing_after_dedup"].reset_index()
        m.columns = ["Column", "Missing", "Percent"]
        a, b = st.columns([2, 1.3])
        with a:
            if m.empty:
                st.success("No missing values in the raw data.")
            else:
                show(px.bar(m.sort_values("Percent"), x="Percent", y="Column", orientation="h",
                            title="Missing values by column (%, before imputation)", text="Percent"), 380, False)
        with b:
            st.dataframe(m, width="stretch", hide_index=True)
            note("<b>Treatment:</b> numeric columns → <b>median</b> (robust to extreme values); "
                 "categorical columns → <b>mode</b>. Rows are kept instead of dropped.")
    with t2:
        o = du.outlier_summary(df_all, NUM_COLS)
        st.dataframe(o.round(2), width="stretch", hide_index=True)
        col = st.selectbox("Inspect distribution", NUM_COLS, format_func=pretty, key="dq_box")
        show(px.box(df_all, x=col, points=False, title=f"Boxplot — {pretty(col)}"), 260, False)
        note("Outliers are <b>flagged, not removed</b>: values like a 283 kWh e-bus session are real, "
             "so the dashboard uses medians and log scales rather than deleting them.")
    with t3:
        sc = df_all["session_status"].value_counts().reset_index()
        sc.columns = ["Status", "Sessions"]
        sc["Share %"] = (sc["Sessions"] / sc["Sessions"].sum() * 100).round(2)
        a, b = st.columns(2)
        with a:
            show(px.bar(sc, x="Status", y="Sessions", color="Status", color_discrete_map=STATUS_COLORS,
                        title="Session status (imbalanced)", text="Share %"), 360, False)
        with b:
            st.dataframe(sc, width="stretch", hide_index=True)
            note("About 86% of sessions complete. Compare outcome <b>rates</b>, not raw counts, between groups.")

# ═════════════════════════ UNIVARIATE ═════════════════════════
elif page == PAGES[2]:
    st.subheader("Univariate analysis — one variable at a time")
    t1, t2, t3 = st.tabs(["Numerical", "Categorical", "Time"])
    with t1:
        c1, c2, c3 = st.columns([2, 1, 1])
        col = c1.selectbox("Variable", NUM_COLS, index=3, format_func=pretty)
        log = c2.toggle("Log scale", help="Useful for heavily skewed variables (energy, duration, cost).")
        clip = c3.toggle("Clip top 1%", help="Hides the extreme tail so the main shape is visible.")
        s = df[col]
        if clip:
            s = s[s <= s.quantile(.99)]
        bins = st.slider("Bins", 10, 100, 40)
        a, b = st.columns([3, 2])
        with a:
            fig = px.histogram(s, x=col, nbins=bins, marginal="box", title=f"Distribution of {pretty(col)}")
            if log:
                fig.update_xaxes(type="log")
            show(fig, 440, False)
        with b:
            d = df[col].describe().to_frame("value").round(2)
            d.loc["skew"] = round(df[col].skew(), 2)
            st.dataframe(d, width="stretch", height=360)
        skew = df[col].skew()
        note(f"<b>Shape:</b> mean {df[col].mean():,.2f} vs median {df[col].median():,.2f} · skew {skew:.2f} — "
             + ("strongly right-skewed (a few very large values pull the mean up); prefer the median or log scale."
                if skew > 1 else "fairly symmetric." if abs(skew) < .5 else "moderately skewed."))
    with t2:
        c1, c2 = st.columns([2, 1])
        col = c1.selectbox("Variable", CAT_COLS, index=0, format_func=pretty)
        topn = c2.slider("Show top N", 3, 20, 12)
        vc = df[col].astype(str).value_counts().head(topn).reset_index()
        vc.columns = [pretty(col), "Sessions"]
        vc["Share %"] = (vc["Sessions"] / len(df) * 100).round(2)
        a, b = st.columns([3, 2])
        with a:
            show(px.bar(vc.sort_values("Sessions"), x="Sessions", y=pretty(col), orientation="h",
                        text="Share %", title=f"Sessions by {pretty(col)}"), 460, False)
        with b:
            st.dataframe(vc, width="stretch", hide_index=True, height=420)
        note(f"<b>{vc.iloc[0][pretty(col)]}</b> is the largest group with {vc.iloc[0]['Share %']}% of sessions.")
    with t3:
        a, b = st.columns(2)
        y = df.groupby("year").size().reset_index(name="Sessions")
        with a:
            show(px.bar(y, x="year", y="Sessions", title="Sessions per year", text="Sessions"), 340, False)
        m = df.groupby("month").size().reset_index(name="Sessions")
        with b:
            show(px.line(m, x="month", y="Sessions", markers=True, title="Sessions by calendar month"), 340, False)
        a, b = st.columns(2)
        h = df.groupby("hour_of_day").size().reset_index(name="Sessions")
        with a:
            show(px.bar(h, x="hour_of_day", y="Sessions", title="Sessions by hour of day"), 340, False)
        d = df["day_name"].value_counts().reindex(du.DAY_ORDER).reset_index()
        d.columns = ["Day", "Sessions"]
        with b:
            show(px.bar(d, x="Day", y="Sessions", title="Sessions by weekday"), 340, False)

# ═════════════════════════ BIVARIATE ═════════════════════════
elif page == PAGES[3]:
    st.subheader("Bivariate analysis — relationships between two variables")
    names = ["Vehicle type × Energy", "Charger level × Duration", "City × Sessions", "Duration × Energy",
             "Price × Total cost", "Weather × Status", "Fault × Status", "Hour × Weekend",
             "Vehicle × Charger", "Operator × Price", "🔧 Custom explorer"]
    choice = st.selectbox("Choose an analysis", names)
    log = False
    if choice in names[:2]:
        log = st.toggle("Log scale (y-axis)", value=True)

    if choice == names[0]:
        fig = px.box(df, x="vehicle_type", y="energy_consumed_kWh", color="vehicle_type", title="Energy consumption by vehicle type")
        if log: fig.update_yaxes(type="log")
        show(fig, 460, False)
        g = df.groupby("vehicle_type")["energy_consumed_kWh"].mean().sort_values()
        note(f"<b>{g.index[-1]}</b> averages {g.iloc[-1]:,.1f} kWh/session vs {g.iloc[0]:,.2f} kWh for <b>{g.index[0]}</b> — "
             f"a {g.iloc[-1]/g.iloc[0]:,.0f}× gap.")
    elif choice == names[1]:
        fig = px.box(df, x="charger_level", y="charging_duration_min", color="charger_level",
                     category_orders={"charger_level": CHARGER_ORDER}, title="Charging duration by charger level")
        if log: fig.update_yaxes(type="log")
        show(fig, 460, False)
        g = df.groupby("charger_level")["charging_duration_min"].mean().sort_values()
        note(f"Slowest: <b>{g.index[-1]}</b> ({g.iloc[-1]:,.0f} min avg). Fastest: <b>{g.index[0]}</b> ({g.iloc[0]:,.0f} min).")
    elif choice == names[2]:
        c = df["city"].value_counts().reset_index(); c.columns = ["City", "Sessions"]
        show(px.bar(c, x="City", y="Sessions", title="Charging sessions by city"), 460, False)
        note(f"<b>{c.iloc[0]['City']}</b> leads with {c.iloc[0]['Sessions']:,} sessions — demand is geographically concentrated.")
    elif choice == names[3]:
        s = sample(df)
        fig = px.scatter(s, x="charging_duration_min", y="energy_consumed_kWh", opacity=.4, color="charger_level",
                         category_orders={"charger_level": CHARGER_ORDER}, title="Duration vs energy (10k-session sample)")
        fig.update_xaxes(type="log"); fig.update_yaxes(type="log")
        show(fig, 480)
        note(f"Pearson correlation (full filtered data): <b>{df['charging_duration_min'].corr(df['energy_consumed_kWh']):.3f}</b>. Axes are log-scaled.")
    elif choice == names[4]:
        s = sample(df)
        fig = px.scatter(s, x="price_per_kWh_inr", y="total_cost_inr", opacity=.4, title="Price per kWh vs total cost (sample)")
        fig.update_yaxes(type="log")
        show(fig, 480, False)
        note(f"Correlation: <b>{df['price_per_kWh_inr'].corr(df['total_cost_inr']):.3f}</b>. Total cost depends on energy as well as unit price.")
    elif choice in (names[5], names[6]):
        key = "weather_condition" if choice == names[5] else "fault_reported"
        ct = pd.crosstab(df[key], df["session_status"], normalize="index") * 100
        fig = px.bar(ct.reset_index().melt(id_vars=key, var_name="Status", value_name="%"), x=key, y="%",
                     color="Status", color_discrete_map=STATUS_COLORS, barmode="group",
                     title=f"Session status mix by {pretty(key)} (row %)")
        show(fig, 440)
        rng = ct["Completed"].max() - ct["Completed"].min()
        note(f"Completion rate varies by only <b>{rng:.2f} pp</b> across {pretty(key)} groups — a weak differentiator.")
    elif choice == names[7]:
        h = df.groupby(["hour_of_day", "is_weekend"]).size().reset_index(name="Sessions")
        h["Day type"] = h["is_weekend"].map({True: "Weekend", False: "Weekday"})
        show(px.line(h, x="hour_of_day", y="Sessions", color="Day type", markers=True, title="Sessions by hour: weekday vs weekend"), 440)
        pk = h.loc[h.groupby("Day type")["Sessions"].idxmax()]
        note("Peak hour — " + " · ".join(f"<b>{r['Day type']}</b>: {int(r['hour_of_day']):02d}:00" for _, r in pk.iterrows()))
    elif choice == names[8]:
        ct = pd.crosstab(df["vehicle_type"], df["charger_level"])[CHARGER_ORDER]
        show(px.bar(ct.reset_index().melt(id_vars="vehicle_type", value_name="Sessions"), x="vehicle_type", y="Sessions",
                    color="charger_level", barmode="group", category_orders={"charger_level": CHARGER_ORDER},
                    title="Vehicle type vs charger level"), 440)
    elif choice == names[9]:
        fig = px.box(df, x="network_operator", y="price_per_kWh_inr", color="network_operator", title="Price per kWh by network operator")
        show(fig, 460, False)
        g = df.groupby("network_operator")["price_per_kWh_inr"].mean().sort_values()
        note(f"Highest mean price: <b>{g.index[-1]}</b> (₹{g.iloc[-1]:.2f}); lowest: <b>{g.index[0]}</b> (₹{g.iloc[0]:.2f}).")
    else:
        st.markdown("Pick any two variables — the chart type adapts automatically.")
        c1, c2, c3 = st.columns(3)
        allv = NUM_COLS + CAT_COLS
        x = c1.selectbox("X variable", allv, index=allv.index("vehicle_type"), format_func=pretty)
        y = c2.selectbox("Y variable", allv, index=allv.index("energy_consumed_kWh"), format_func=pretty)
        agg = c3.selectbox("Summary (cat × num)", ["mean", "median", "sum"])
        xn, yn = x in NUM_COLS, y in NUM_COLS
        if x == y:
            st.info("Choose two different variables.")
        elif xn and yn:
            show(px.scatter(sample(df), x=x, y=y, opacity=.4, trendline=None, title=f"{pretty(y)} vs {pretty(x)}"), 480, False)
            st.caption(f"Pearson r = {df[x].corr(df[y]):.3f}")
        elif xn != yn:
            cat, num = (y, x) if xn else (x, y)
            g = df.groupby(cat)[num].agg(agg).reset_index().sort_values(num)
            show(px.bar(g, x=num if xn else cat, y=cat if xn else num, orientation="h" if xn else "v",
                        title=f"{agg.title()} {pretty(num)} by {pretty(cat)}"), 460, False)
        else:
            ct = pd.crosstab(df[x], df[y], normalize="index") * 100
            show(px.imshow(ct.round(1), text_auto=True, aspect="auto", color_continuous_scale="Teal",
                           title=f"{pretty(y)} share within each {pretty(x)} (row %)"), 480, False)

# ═════════════════════════ MULTIVARIATE ═════════════════════════
elif page == PAGES[4]:
    st.subheader("Multivariate analysis — three or more variables together")
    names = ["Vehicle × Charger × Energy", "City × Status × Count", "Hour × Day type × Sessions",
             "Region × Charger × Utilization", "Vehicle × Weather × Status", "Energy × Cost × Vehicle",
             "Queue × Utilization × Status", "Correlation heatmap", "🔧 Custom 3-variable explorer"]
    choice = st.selectbox("Choose an analysis", names)
    if choice == names[0]:
        log = st.toggle("Log scale (y-axis)", value=True)
        fig = px.box(df, x="vehicle_type", y="energy_consumed_kWh", color="charger_level",
                     category_orders={"charger_level": CHARGER_ORDER}, title="Energy by vehicle type and charger level")
        if log: fig.update_yaxes(type="log")
        show(fig, 500)
        p = df.pivot_table(index="vehicle_type", columns="charger_level", values="energy_consumed_kWh", aggfunc="mean")
        st_ = p.stack().sort_values()
        note(f"Highest mean: <b>{st_.index[-1][0]} + {st_.index[-1][1]}</b> ({st_.iloc[-1]:,.1f} kWh). "
             f"Lowest: <b>{st_.index[0][0]} + {st_.index[0][1]}</b> ({st_.iloc[0]:,.2f} kWh).")
    elif choice == names[1]:
        mode = st.radio("Show", ["Counts", "Rate (%)"], horizontal=True)
        ct = pd.crosstab(df["city"], df["session_status"])
        if mode == "Rate (%)":
            ct = ct.div(ct.sum(axis=1), axis=0) * 100
        ct = ct.loc[df["city"].value_counts().index]
        fig = px.bar(ct.reset_index().melt(id_vars="city", var_name="Status", value_name="v"), x="city", y="v", color="Status",
                     color_discrete_map=STATUS_COLORS, title=f"Session outcomes by city ({mode.lower()})", labels={"v": mode})
        show(fig, 480)
        if "Failed to Start" in ct:
            r = (pd.crosstab(df["city"], df["session_status"], normalize="index") * 100)["Failed to Start"].sort_values()
            note(f"Highest failed-to-start <b>rate</b>: <b>{r.index[-1]}</b> ({r.iloc[-1]:.2f}%). Counts favour big cities; rates are the fair comparison.")
    elif choice == names[2]:
        h = pd.crosstab(df["hour_of_day"], df["is_weekend"].map({True: "Weekend", False: "Weekday"}))
        show(px.imshow(h.T, aspect="auto", color_continuous_scale="Teal", labels=dict(x="Hour", y="", color="Sessions"),
                       title="Sessions by hour and day type"), 300, False)
        d = pd.crosstab(df["day_name"], df["hour_of_day"]).reindex(du.DAY_ORDER)
        show(px.imshow(d, aspect="auto", color_continuous_scale="Teal", labels=dict(x="Hour", y="", color="Sessions"),
                       title="Sessions by weekday and hour"), 360, False)
    elif choice == names[3]:
        p = df.pivot_table(index="region", columns="charger_level", values="station_utilization_percent", aggfunc="mean")[CHARGER_ORDER]
        show(px.imshow(p.round(1), text_auto=True, aspect="auto", color_continuous_scale="Viridis",
                       title="Average station utilization (%) by region and charger level"), 420, False)
        s = p.stack().sort_values()
        note(f"Spread is narrow: {s.iloc[0]:.1f}% → {s.iloc[-1]:.1f}%. Highest: <b>{s.index[-1][0]} / {s.index[-1][1]}</b>.")
    elif choice == names[4]:
        ct = pd.crosstab([df["vehicle_type"], df["weather_condition"]], df["session_status"], normalize="index") * 100
        metric = st.selectbox("Outcome", list(ct.columns), index=list(ct.columns).index("Failed to Start") if "Failed to Start" in ct else 0)
        hm = ct[metric].unstack().round(2)
        show(px.imshow(hm, text_auto=True, aspect="auto", color_continuous_scale="Magma_r",
                       title=f"{metric} rate (%) by vehicle type and weather"), 420, False)
        s = hm.stack().sort_values()
        note(f"Range {s.iloc[0]:.2f}%–{s.iloc[-1]:.2f}%: an association worth monitoring, not proof of cause.")
    elif choice == names[5]:
        s = sample(df)
        fig = px.scatter(s, x="energy_consumed_kWh", y="total_cost_inr", color="vehicle_type", opacity=.55,
                         title="Energy vs total cost by vehicle type (10k sample)")
        fig.update_xaxes(type="log"); fig.update_yaxes(type="log")
        show(fig, 500)
        note(f"Overall correlation energy ↔ cost: <b>{df['energy_consumed_kWh'].corr(df['total_cost_inr']):.3f}</b>. Axes are log-scaled.")
    elif choice == names[6]:
        fig = px.scatter(sample(df), x="queue_wait_time_min", y="station_utilization_percent", color="session_status",
                         color_discrete_map=STATUS_COLORS, opacity=.45, title="Queue wait vs utilization by status")
        show(fig, 480)
        note(f"Correlation: <b>{df['queue_wait_time_min'].corr(df['station_utilization_percent']):.3f}</b> — effectively no linear link.")
    elif choice == names[7]:
        cols = NUM_COLS + ["hour_of_day", "year", "month", "quarter"]
        corr = df[cols].corr()
        fig = px.imshow(corr.round(2), text_auto=True, aspect="auto", zmin=-1, zmax=1, color_continuous_scale="RdBu_r",
                        title="Correlation matrix of numeric variables")
        show(fig, 720, False)
        pairs = corr.where(np.triu(np.ones(corr.shape), 1).astype(bool)).stack().sort_values(key=abs, ascending=False).head(3)
        note("Strongest pairs: " + " · ".join(f"<b>{a} ↔ {b}</b> ({v:.2f})" for (a, b), v in pairs.items()))
    else:
        c1, c2, c3, c4 = st.columns(4)
        x = c1.selectbox("X (categorical)", CAT_COLS, index=CAT_COLS.index("vehicle_type"), format_func=pretty)
        y = c2.selectbox("Y (numeric)", NUM_COLS, index=NUM_COLS.index("energy_consumed_kWh"), format_func=pretty)
        z = c3.selectbox("Colour by (categorical)", [c for c in CAT_COLS if c != x], index=2, format_func=pretty)
        agg = c4.selectbox("Summary", ["mean", "median", "sum", "count"])
        g = df.groupby([x, z], observed=True)[y].agg(agg).reset_index()
        show(px.bar(g, x=x, y=y, color=z, barmode="group", title=f"{agg.title()} {pretty(y)} by {pretty(x)} and {pretty(z)}"), 480)

# ═════════════════════════ PIVOT TABLES ═════════════════════════
elif page == PAGES[5]:
    st.subheader("Pivot tables")
    t1, t2 = st.tabs(["Ready-made pivots", "🔧 Build your own"])
    with t1:
        names = ["City × Vehicle (mean energy)", "Charger × Vehicle (mean duration)", "Region × Status (count)",
                 "Network operator pricing", "City utilization", "City × Status (count + rate)",
                 "Vehicle × Status (rate %)", "Charger level energy", "Operator revenue", "Weather × Status (rate %)"]
        n = st.selectbox("Pivot", names)
        heat = None
        if n == names[0]:
            p = df.pivot_table(index="city", columns="vehicle_type", values="energy_consumed_kWh", aggfunc="mean"); heat = "Teal"
        elif n == names[1]:
            p = df.pivot_table(index="charger_level", columns="vehicle_type", values="charging_duration_min", aggfunc="mean").reindex(CHARGER_ORDER); heat = "Teal"
        elif n == names[2]:
            p = df.pivot_table(index="region", columns="session_status", values="session_id", aggfunc="count", fill_value=0)
        elif n == names[3]:
            p = df.pivot_table(index="network_operator", values=["price_per_kWh_inr", "total_cost_inr", "energy_consumed_kWh"], aggfunc="mean")
        elif n == names[4]:
            p = df.pivot_table(index="city", values="station_utilization_percent", aggfunc=["mean", "median", "max"])
            p.columns = [f"{a} utilization %" for a, _ in p.columns]
        elif n == names[5]:
            p = df.pivot_table(index="city", columns="session_status", values="session_id", aggfunc="count", fill_value=0)
            p["Failed %"] = (p.get("Failed to Start", 0) / p.sum(axis=1) * 100)
        elif n == names[6]:
            p = pd.crosstab(df["vehicle_type"], df["session_status"], normalize="index") * 100; heat = "Teal"
        elif n == names[7]:
            p = df.pivot_table(index="charger_level", values="energy_consumed_kWh", aggfunc=["mean", "median", "max"]).reindex(CHARGER_ORDER)
            p.columns = [f"{a} kWh" for a, _ in p.columns]
        elif n == names[8]:
            p = df.pivot_table(index="network_operator", values="total_cost_inr", aggfunc=["sum", "mean", "count"])
            p.columns = [f"{a} (INR)" if a != "count" else "sessions" for a, _ in p.columns]
            p = p.sort_values("sum (INR)", ascending=False)
        else:
            p = pd.crosstab(df["weather_condition"], df["session_status"], normalize="index") * 100; heat = "Teal"
        p = p.round(2)
        st.dataframe(p.style.background_gradient(cmap="Blues" if heat else None, axis=None) if heat else p,
                     width="stretch")
        st.download_button("⬇ Download pivot as CSV", p.to_csv().encode(), file_name="pivot.csv", mime="text/csv")
        if n == names[8]:
            show(px.bar(p.reset_index().sort_values("sum (INR)"), x="sum (INR)", y="network_operator", orientation="h",
                        title="Total revenue by network operator"), 380, False)
        elif p.shape[1] <= 6 and n not in names[3:5] and heat is None:
            show(px.bar(p.reset_index().melt(id_vars=p.index.name, var_name="Series", value_name="Value"),
                        x=p.index.name, y="Value", color="Series", barmode="group", title=n), 400)
    with t2:
        c1, c2, c3, c4 = st.columns(4)
        idx = c1.selectbox("Rows", CAT_COLS, index=CAT_COLS.index("city"), format_func=pretty)
        col = c2.selectbox("Columns", ["(none)"] + [c for c in CAT_COLS if c != idx], format_func=lambda c: c if c == "(none)" else pretty(c))
        val = c3.selectbox("Values", NUM_COLS, index=NUM_COLS.index("energy_consumed_kWh"), format_func=pretty)
        agg = c4.selectbox("Aggregation", ["mean", "median", "sum", "count", "max", "min"])
        p = df.pivot_table(index=idx, columns=None if col == "(none)" else col, values=val, aggfunc=agg).round(2)
        st.dataframe(p, width="stretch")
        if col != "(none)":
            show(px.imshow(p, text_auto=True, aspect="auto", color_continuous_scale="Teal", title=f"{agg.title()} {pretty(val)}"), 460, False)
        st.download_button("⬇ Download as CSV", p.to_csv().encode(), file_name="custom_pivot.csv", mime="text/csv")

# ═════════════════════════ INSIGHTS ═════════════════════════
else:
    st.subheader("Key insights")
    st.markdown('<div class="sec">Live — computed from your current filters</div>', unsafe_allow_html=True)
    ev = df.groupby("vehicle_type")["energy_consumed_kWh"].mean().sort_values()
    ch = df.groupby("charger_level")["charging_duration_min"].mean().sort_values()
    hh = df.groupby("hour_of_day").size()
    cr = df[["battery_capacity_kWh", "energy_consumed_kWh", "total_cost_inr"]].corr()
    live = [
        f"<b>Demand is concentrated:</b> {df['city'].value_counts().index[0]} has {df['city'].value_counts().iloc[0]/len(df)*100:.1f}% of sessions.",
        f"<b>Vehicle type drives energy:</b> {ev.index[-1]} averages {ev.iloc[-1]:,.1f} kWh vs {ev.iloc[0]:,.2f} kWh for {ev.index[0]}.",
        f"<b>Charger tech drives duration:</b> {ch.index[-1]} averages {ch.iloc[-1]:,.0f} min vs {ch.iloc[0]:,.0f} min for {ch.index[0]}.",
        f"<b>Evening peak:</b> busiest hour is {int(hh.idxmax()):02d}:00 ({hh.max():,} sessions).",
        f"<b>Battery ↔ energy correlation:</b> {cr.loc['battery_capacity_kWh','energy_consumed_kWh']:.2f}; energy ↔ cost: {cr.loc['energy_consumed_kWh','total_cost_inr']:.2f}.",
        f"<b>Reliability:</b> {(df['session_status']=='Completed').mean()*100:.1f}% completed, {(df['session_status']=='Interrupted').mean()*100:.1f}% interrupted, "
        f"{(df['session_status']=='Failed to Start').mean()*100:.1f}% failed to start.",
    ]
    for t in live:
        note(t)
    st.markdown('<div class="sec">Conclusions from the full notebook analysis</div>', unsafe_allow_html=True)
    for t in [
        "Charging demand is geographically concentrated — Delhi records the highest session volume.",
        "Vehicle type is strongly associated with energy demand (E-Bus highest, 2-Wheeler lowest).",
        "Charger technology is strongly associated with duration (Level 1 slowest, DC Fast fastest).",
        "Battery capacity and energy consumed have the strongest numerical relationship (r ≈ 0.89); energy and cost follow (r ≈ 0.77).",
        "Demand peaks in the evening (~19:00) on both weekdays and weekends.",
        "Weather, fault status and vehicle type show only small differences in session outcomes.",
        "Station utilization is fairly consistent across region–charger combinations.",
        "Queue wait and utilization are almost uncorrelated, so other factors likely explain waiting time.",
        "Operator revenue reflects both scale and pricing; compare it with session count and mean cost.",
        "Always read counts and percentages together — big cities and operators dominate raw counts.",
    ]:
        st.markdown(f"- {t}")
    st.caption("Associations shown here are not proof of causation.")

st.markdown("<br>", unsafe_allow_html=True)
st.caption("EV Charging EDA · built with Streamlit & Plotly")
