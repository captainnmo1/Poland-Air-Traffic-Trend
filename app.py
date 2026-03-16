import streamlit as st
import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import seaborn as sns


# Page config

st.set_page_config(page_title="Poland Air Traffic Dashboard", layout="wide")

st.title("Poland Air Traffic Analysis Dashboard")
st.write(
    "This dashboard analyzes air traffic across Polish airports. "
    "It covers arrivals, departures, seasonality, growth trends, and the impact of COVID-19."
)


# Load data

@st.cache_data
def load_data():
    conn = sqlite3.connect("poland_air_traffic.db")
    df = pd.read_sql("SELECT * FROM air_traffic", conn)
    conn.close()
    return df

df = load_data()


# Sidebar filters

st.sidebar.header("Filters")

airport_choice = st.sidebar.selectbox(
    "Airport",
    ["All Airports"] + sorted(df["apt_name"].unique())
)

year_range = st.sidebar.slider(
    "Year range",
    int(df["year"].min()),
    int(df["year"].max()),
    (int(df["year"].min()), int(df["year"].max()))
)

months = st.sidebar.multiselect(
    "Months",
    sorted(df["month_num"].unique()),
    default=sorted(df["month_num"].unique())
)

top_n = st.sidebar.slider("Top N airports", 3, 10, 5)

growth_metric = st.sidebar.radio(
    "Growth metric",
    ["Absolute Growth", "Percentage Growth"]
)


# Filter data

filtered_df = df[
    (df["year"] >= year_range[0]) &
    (df["year"] <= year_range[1]) &
    (df["month_num"].isin(months))
]

if airport_choice != "All Airports":
    filtered_df = filtered_df[filtered_df["apt_name"] == airport_choice]

if filtered_df.empty:
    st.warning("No data available for selected filters.")
    st.stop()



# Tabs

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "Overview",
    "Arrivals & Departures",
    "Seasonality",
    "COVID-19 Impact",
    "Growth Analysis",
    "Raw Data"
])


# TAB 1: Overview

with tab1:
    st.subheader("Key Indicators")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Flights", int(filtered_df["flt_tot_1"].sum()))
    c2.metric("Total Departures", int(filtered_df["flt_dep_1"].sum()))
    c3.metric("Total Arrivals", int(filtered_df["flt_arr_1"].sum()))
    c4.metric("Airports", filtered_df["apt_name"].nunique())

    st.subheader("Total Flights per Year")

    yearly_total = filtered_df.groupby("year")["flt_tot_1"].sum()

    fig, ax = plt.subplots()
    ax.plot(yearly_total.index, yearly_total.values, marker="o")
    ax.set_xlabel("Year")
    ax.set_ylabel("Flights")
    ax.set_title("Yearly Total Flight Activity")
    st.pyplot(fig)


# TAB 2: Arrivals & Departures

with tab2:
    st.subheader("Arrivals vs Departures Over Time")

    yearly_movements = filtered_df.groupby("year")[["flt_dep_1", "flt_arr_1"]].sum()

    fig, ax = plt.subplots()
    ax.plot(yearly_movements.index, yearly_movements["flt_dep_1"], label="Departures", marker="o")
    ax.plot(yearly_movements.index, yearly_movements["flt_arr_1"], label="Arrivals", marker="o")
    ax.set_xlabel("Year")
    ax.set_ylabel("Flights")
    ax.set_title("Arrivals and Departures per Year")
    ax.legend()
    st.pyplot(fig)

    st.subheader("Arrivals vs Departures by Airport")

    arr_dep_airport = filtered_df.groupby("apt_name")[["flt_dep_1", "flt_arr_1"]].sum()

    fig, ax = plt.subplots(figsize=(10, 5))
    arr_dep_airport.plot(kind="bar", ax=ax)
    ax.set_xlabel("Airport")
    ax.set_ylabel("Flights")
    ax.set_title("Arrivals and Departures by Airport")
    ax.tick_params(axis="x", rotation=90)
    st.pyplot(fig)


# TAB 3: Seasonality

with tab3:
    st.subheader("Seasonality Analysis")

    monthly_avg = filtered_df.groupby("month_num")["flt_tot_1"].mean()

    col1, col2 = st.columns(2)

    with col1:
        fig, ax = plt.subplots()
        ax.bar(monthly_avg.index, monthly_avg.values)
        ax.set_xlabel("Month")
        ax.set_ylabel("Flights")
        ax.set_title("Average Monthly Flights")
        ax.set_xticks(range(1, 13))
        st.pyplot(fig)

    with col2:
        fig, ax = plt.subplots()
        ax.plot(monthly_avg.index, monthly_avg.values, marker="o")
        ax.set_xlabel("Month")
        ax.set_ylabel("Flights")
        ax.set_title("Seasonal Trend")
        ax.set_xticks(range(1, 13))
        st.pyplot(fig)


# TAB 4: COVID-19 Impact

with tab4:
    st.subheader("Impact of COVID-19 on Air Traffic")

    yearly_total = filtered_df.groupby("year")["flt_tot_1"].sum()

    fig, ax = plt.subplots()
    ax.plot(yearly_total.index, yearly_total.values, marker="o")

    # Highlight COVID period
    ax.axvspan(2019, 2021, color="red", alpha=0.15, label="COVID-19 period")

    ax.set_xlabel("Year")
    ax.set_ylabel("Flights")
    ax.set_title("COVID-19 Impact on Total Flights")
    ax.legend()

    st.pyplot(fig)

    st.write(
        "The shaded area highlights the COVID-19 period (2019–2021), "
        "during which air traffic experienced a sharp decline followed by gradual recovery."
    )


# TAB 5: Growth Analysis

with tab5:
    @st.cache_data
    def load_growth():
        conn = sqlite3.connect("poland_air_traffic.db")
        query = """
        WITH yearly AS (
            SELECT apt_name, year, SUM(flt_tot_1) AS flights
            FROM air_traffic
            GROUP BY apt_name, year
        ),
        bounds AS (
            SELECT apt_name, MIN(year) AS y_start, MAX(year) AS y_end
            FROM yearly
            GROUP BY apt_name
        )
        SELECT
            y1.apt_name,
            y1.flights AS flights_first_year,
            y2.flights AS flights_last_year,
            (y2.flights - y1.flights) AS absolute_growth,
            CASE
                WHEN y1.flights > 0 THEN
                    ROUND((y2.flights - y1.flights) * 100.0 / y1.flights, 2)
                ELSE 0
            END AS percentage_growth
        FROM bounds b
        JOIN yearly y1 ON b.apt_name = y1.apt_name AND b.y_start = y1.year
        JOIN yearly y2 ON b.apt_name = y2.apt_name AND b.y_end = y2.year;
        """
        g = pd.read_sql(query, conn)
        conn.close()
        return g

    growth_df = load_growth()

    st.subheader("Airport Growth Summary")
    st.dataframe(growth_df, use_container_width=True)

    st.subheader("Airport Growth Ranking")

    if growth_metric == "Absolute Growth":
        plot_df = growth_df.sort_values("absolute_growth", ascending=False).head(top_n)
        y_col = "absolute_growth"
        y_label = "Flights"
    else:
        plot_df = growth_df.sort_values("percentage_growth", ascending=False).head(top_n)
        y_col = "percentage_growth"
        y_label = "Percentage Growth (%)"

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.bar(plot_df["apt_name"], plot_df[y_col])
    ax.set_xlabel("Airport")
    ax.set_ylabel(y_label)
    ax.set_title(f"Top {top_n} Airports by {growth_metric}")
    ax.tick_params(axis="x", rotation=45)
    st.pyplot(fig)


# TAB 6: Raw Data

with tab6:
    st.subheader("Raw Data Preview")
    st.dataframe(filtered_df.head(200), use_container_width=True)
