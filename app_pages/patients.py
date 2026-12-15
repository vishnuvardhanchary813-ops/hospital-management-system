from datetime import date

import pandas as pd
import streamlit as st

from utils.database import (
    create_patient,
    delete_patient,
    export_patients_csv,
    list_patients,
)


st.title("Patients", icon=":material/person:")

tab_list, tab_add = st.tabs(["Patient records", "Add patient"])

with tab_list:
    patients = list_patients()
    if patients:
        search = st.text_input(
            "Search patients",
            type="search",
            key="patient_search",
        )
        df = pd.DataFrame(patients)
        if search.strip():
            query = search.strip().lower()
            df = df[
                df.astype(str)
                .agg(" ".join, axis=1)
                .str.lower()
                .str.contains(query, regex=False)
            ]
        df["Patient"] = df["first_name"] + " " + df["last_name"]
        df = df[
            [
                "id",
                "Patient",
                "date_of_birth",
                "gender",
                "phone",
                "email",
                "address",
            ]
        ].rename(
            columns={
                "id": "ID",
                "date_of_birth": "Date of birth",
                "gender": "Gender",
                "phone": "Phone",
                "email": "Email",
                "address": "Address",
            }
        )
        st.dataframe(df, hide_index=True, alt="Registered patient records")
        st.download_button(
            "Download patient report",
            export_patients_csv(),
            file_name="patient_report.csv",
            mime="text/csv",
            icon=":material/download:",
        )

        patient_options = {
            f"{item['first_name']} {item['last_name']} (ID {item['id']})": item["id"]
            for item in patients
        }
        selected = st.selectbox(
            "Select patient",
            options=list(patient_options),
            key="selected_patient",
        )
        if st.button("Delete selected patient", icon=":material/delete:", type="primary"):
            delete_patient(patient_options[selected])
            st.success("Patient deleted.")
            st.rerun()
    else:
        st.info("No patient records yet.")

with tab_add:
    with st.form("add_patient", border=True):
        first_name = st.text_input("First name")
        last_name = st.text_input("Last name")
        date_of_birth = st.date_input(
            "Date of birth",
            min_value=date(1900, 1, 1),
            max_value=date.today(),
        )
        gender = st.segmented_control(
            "Gender",
            options=["Female", "Male", "Other"],
        )
        phone = st.text_input("Phone")
        email = st.text_input("Email")
        address = st.text_area("Address")
        submitted = st.form_submit_button("Add patient", icon=":material/person_add:")

    if submitted:
        if not first_name.strip() or not last_name.strip() or not phone.strip():
            st.error("First name, last name, and phone are required.")
        elif gender is None:
            st.error("Select a gender.")
        else:
            create_patient(
                first_name.strip(),
                last_name.strip(),
                date_of_birth.isoformat(),
                gender,
                phone.strip(),
                email.strip(),
                address.strip(),
            )
            st.success("Patient added.")
            st.rerun()
