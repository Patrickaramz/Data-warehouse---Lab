import streamlit as st

from connect_data_warehouse import query_flights

# Försenat = > 15 min (is_delayed i fct_flights); NULL för kommande flyg ignoreras av COUNT/AVG


@st.cache_data(ttl=600)
def run_query(query="SELECT * FROM mart_flight_punctuality;"):
    return query_flights(query)


def layout():
    df = run_query()

    st.title("Svensk flygtrafik & punktlighet")
    st.write("Uppföljning av ankomst och avgångstider under de senaste dagarna. Försening definieras enligt branschstandard som mer än 15 minuter efter planerad tid.")

       # Rubrik med perioden till höger, perioden styr allt på sidan
    cols = st.columns([3, 2], vertical_alignment="bottom")

    with cols[0]:
        st.markdown("## Flyg")

    with cols[1]:
        dates = st.date_input(
            "Period",
            value=(df["FLIGHT_DATE"].min(), df["FLIGHT_DATE"].max()),
            min_value=df["FLIGHT_DATE"].min(),
            max_value=df["FLIGHT_DATE"].max(),
            label_visibility="collapsed",
        )
    if len(dates) < 2:  # vänta tills både start och slutdatum är valda
        st.stop()

    start, end = dates
    df = df[(df["FLIGHT_DATE"] >= start) & (df["FLIGHT_DATE"] <= end)]
    period = f"WHERE flight_date BETWEEN '{start}' AND '{end}'"

    completed = int(df["IS_DELAYED"].notna().sum())
    delayed = int((df["IS_DELAYED"] == True).sum())

    cols = st.columns(3)

    with cols[0]:
        st.metric(label="Genomförda flyg", value=completed)

    with cols[1]:
        st.metric(label="Försenade", value=f"{delayed / completed:.0%}" if completed else "–")

    with cols[2]:
        st.metric(label="Inställda", value=int((df["STATUS"] == "CAN").sum()))

    cols = st.columns(2)

    with cols[0]:
        st.markdown("### Per flygplats")
        st.dataframe(
            run_query(
                f"""
                                SELECT
                    REPLACE(airport_name, ' Airport', '') AS "Flygplats",
                    COUNT(is_delayed) AS "Flyg",
                    ROUND(AVG(is_delayed::int) * 100)::int AS "Försenade %"
                FROM mart_flight_punctuality
                {period}
                GROUP BY airport_name
                ORDER BY "Flyg" DESC;
                """
            ),
            hide_index=True,
        )

    with cols[1]:
        st.markdown("### Försenade per flygbolag (%)")
        st.bar_chart(
            run_query(
                f"""
                SELECT
                    airline_name,
                    ROUND(AVG(is_delayed::int) * 100)::int AS forsenade_procent
                FROM mart_flight_punctuality
                {period}
                GROUP BY airline_name
                ORDER BY COUNT(is_delayed) DESC
                LIMIT 10;
                """
            ),
            x="AIRLINE_NAME",
            y="FORSENADE_PROCENT",
            x_label="",
            y_label="Andel försenade flyg (%)",
            horizontal=True,
            sort="-FORSENADE_PROCENT",
        )
        st.caption("De 10 flygbolagen med flest genomförda flyg i perioden.")

    st.markdown("## Flygdata")
    cols = st.columns(3)

    with cols[0]:
        airport = st.selectbox("Flygplats:", ["Alla"] + sorted(df["AIRPORT_NAME"].unique()))

    with cols[1]:
        airline = st.selectbox("Flygbolag:", ["Alla"] + sorted(df["AIRLINE_NAME"].unique()))

    with cols[2]:
        search = st.text_input("Flygnummer:")

    only_delayed = st.checkbox("Visa bara försenade flyg")

    flights = df[df["FLIGHT_NUMBER"].str.contains(search, case=False)]
    if airport != "Alla":
        flights = flights[flights["AIRPORT_NAME"] == airport]
    if airline != "Alla":
        flights = flights[flights["AIRLINE_NAME"] == airline]
    if only_delayed:
        flights = flights[flights["IS_DELAYED"] == True]

    st.caption(f"Visar {min(len(flights), 50)} av {len(flights)} flyg. Använd filtren för att hitta fler.")
    st.dataframe(
        flights.sort_values("SCHEDULED_TIME")
        .head(50)[
            [
                "FLIGHT_DATE",
                "FLIGHT_NUMBER",
                "AIRLINE_NAME",
                "DIRECTION",
                "AIRPORT_NAME",
                "OTHER_AIRPORT_NAME",
                "STATUS",
                "SCHEDULED_TIME",
                "ACTUAL_TIME",
                "DELAY_MINUTES",
            ]
        ]
        .rename(
            columns={
                "FLIGHT_DATE": "Datum",
                "FLIGHT_NUMBER": "Flygnummer",
                "AIRLINE_NAME": "Flygbolag",
                "DIRECTION": "Riktning",
                "AIRPORT_NAME": "Flygplats",
                "OTHER_AIRPORT_NAME": "Till/från",
                "STATUS": "Status",
                "SCHEDULED_TIME": "Planerad (UTC)",
                "ACTUAL_TIME": "Faktisk (UTC)",
                "DELAY_MINUTES": "Försening (min)",
            }
        ),
        hide_index=True,
    )


if __name__ == "__main__":
    layout()