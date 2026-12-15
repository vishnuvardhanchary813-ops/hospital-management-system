from collections import Counter

import pandas as pd
import streamlit as st

from utils.database import (
    export_appointments_csv,
    list_appointments,
    list_doctors,
    list_patients,
)


st.title("Operational dashboard", icon=":material/analytics:")

patients = list_patients()
doctors = list_doctors()
appointments = list_appointments()

with st.container(horizontal=True):
    st.metric("Patients", len(patients), border=True)
    st.metric("Doctors", len(doctors), border=True)
    st.metric("Appointments", len(appointments), border=True)

status_counts = Counter(item["status"] for item in appointments)

if appointments:
    status_df = pd.DataFrame(
        [
            {"Status": status, "Count": status_counts.get(status, 0)}
            for status in ["Scheduled", "Confirmed", "Completed", "Cancelled"]
        ]
    )
    specialty_counts = Counter(item["specialty"] for item in appointments)
    specialty_df = pd.DataFrame(
        [{"Specialty": specialty, "Appointments": count}
         for specialty, count in specialty_counts.items()]
    )

    chart_one, chart_two = st.columns(2)
    with chart_one:
        with st.container(border=True):
            st.subheader("Appointments by status")
            st.bar_chart(
                status_df,
                x="Status",
                y="Count",
                alt="Appointment count by status",
            )
    with chart_two:
        with st.container(border=True):
            st.subheader("Appointments by specialty")
            st.bar_chart(
                specialty_df,
                x="Specialty",
                y="Appointments",
                alt="Appointment count by medical specialty",
            )
else:
    st.info("Schedule appointments to populate the dashboard.")

if appointments:
    report = pd.DataFrame(appointments)
    st.download_button(
        "Download operational report",
        export_appointments_csv(),
        file_name="operational_report.csv",
        mime="text/csv",
        icon=":material/download:",
    )
