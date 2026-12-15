from datetime import date, time

import pandas as pd
import streamlit as st

from utils.database import (
    create_appointment,
    delete_appointment,
    export_appointments_csv,
    list_appointments,
    list_doctors,
    list_patients,
    update_appointment_status,
)


st.title("Appointments", icon=":material/calendar_month:")

tab_schedule, tab_manage = st.tabs(["Schedule", "Appointment records"])

with tab_schedule:
    patients = list_patients()
    doctors = list_doctors()

    if not patients:
        st.warning("Register at least one patient before scheduling.")
    if not doctors:
        st.warning("Register at least one doctor before scheduling.")

    if patients and doctors:
        patient_options = {
            f"{item['first_name']} {item['last_name']} (ID {item['id']})": item["id"]
            for item in patients
        }
        doctor_options = {
            f"Dr. {item['first_name']} {item['last_name']} - {item['specialty']} (ID {item['id']})": item["id"]
            for item in doctors
        }

        with st.form("schedule_appointment", border=True):
            patient_label = st.selectbox("Patient", options=list(patient_options))
            doctor_label = st.selectbox("Doctor", options=list(doctor_options))
            appointment_date = st.date_input(
                "Date",
                min_value=date.today(),
                value=date.today(),
            )
            appointment_time = st.time_input("Time", value=time(9, 0))
            reason = st.text_area("Reason")
            submitted = st.form_submit_button(
                "Schedule appointment",
                icon=":material/add:",
            )

        if submitted:
            create_appointment(
                patient_options[patient_label],
                doctor_options[doctor_label],
                appointment_date.isoformat(),
                appointment_time.strftime("%H:%M"),
                reason.strip(),
            )
            st.success("Appointment scheduled.")
            st.rerun()

with tab_manage:
    appointments = list_appointments()
    if appointments:
        search = st.text_input(
            "Search appointments",
            type="search",
            key="appointment_search",
        )
        df = pd.DataFrame(appointments)
        if search.strip():
            query = search.strip().lower()
            df = df[
                df.astype(str)
                .agg(" ".join, axis=1)
                .str.lower()
                .str.contains(query, regex=False)
            ]
        df = df[
            [
                "id",
                "patient_name",
                "doctor_name",
                "specialty",
                "appointment_date",
                "appointment_time",
                "status",
                "reason",
            ]
        ].rename(
            columns={
                "id": "ID",
                "patient_name": "Patient",
                "doctor_name": "Doctor",
                "specialty": "Specialty",
                "appointment_date": "Date",
                "appointment_time": "Time",
                "status": "Status",
                "reason": "Reason",
            }
        )
        st.dataframe(df, hide_index=True, alt="Scheduled appointment records")
        st.download_button(
            "Download appointment report",
            export_appointments_csv(),
            file_name="appointment_report.csv",
            mime="text/csv",
            icon=":material/download:",
        )

        appointment_options = {
            f"{item['appointment_date']} {item['appointment_time']} - {item['patient_name']} (ID {item['id']})": item["id"]
            for item in appointments
        }
        selected = st.selectbox(
            "Select appointment",
            options=list(appointment_options),
            key="selected_appointment",
        )
        appointment_id = appointment_options[selected]

        status = st.segmented_control(
            "Status",
            ["Scheduled", "Confirmed", "Completed", "Cancelled"],
            key="appointment_status",
        )
        if st.button("Update status", icon=":material/check:", type="primary"):
            update_appointment_status(appointment_id, status)
            st.success("Appointment status updated.")
            st.rerun()

        if st.button("Delete appointment", icon=":material/delete:"):
            delete_appointment(appointment_id)
            st.success("Appointment deleted.")
            st.rerun()
    else:
        st.info("No appointments yet.")
