import pandas as pd
import streamlit as st

from utils.database import (
    create_doctor,
    delete_doctor,
    export_doctors_csv,
    list_doctors,
)


st.title("Doctors", icon=":material/stethoscope:")

tab_list, tab_add = st.tabs(["Doctor records", "Add doctor"])

with tab_list:
    doctors = list_doctors()
    if doctors:
        search = st.text_input(
            "Search doctors",
            type="search",
            key="doctor_search",
        )
        df = pd.DataFrame(doctors)
        if search.strip():
            query = search.strip().lower()
            df = df[
                df.astype(str)
                .agg(" ".join, axis=1)
                .str.lower()
                .str.contains(query, regex=False)
            ]
        df["Doctor"] = "Dr. " + df["first_name"] + " " + df["last_name"]
        df = df[["id", "Doctor", "specialty", "phone", "email"]].rename(
            columns={
                "id": "ID",
                "specialty": "Specialty",
                "phone": "Phone",
                "email": "Email",
            }
        )
        st.dataframe(df, hide_index=True, alt="Registered doctor records")
        st.download_button(
            "Download doctor report",
            export_doctors_csv(),
            file_name="doctor_report.csv",
            mime="text/csv",
            icon=":material/download:",
        )

        doctor_options = {
            f"Dr. {item['first_name']} {item['last_name']} (ID {item['id']})": item["id"]
            for item in doctors
        }
        selected = st.selectbox(
            "Select doctor",
            options=list(doctor_options),
            key="selected_doctor",
        )
        if st.button("Delete selected doctor", icon=":material/delete:", type="primary"):
            delete_doctor(doctor_options[selected])
            st.success("Doctor deleted.")
            st.rerun()
    else:
        st.info("No doctor records yet.")

with tab_add:
    with st.form("add_doctor", border=True):
        first_name = st.text_input("First name")
        last_name = st.text_input("Last name")
        specialty = st.selectbox(
            "Specialty",
            [
                "General Medicine",
                "Cardiology",
                "Neurology",
                "Orthopedics",
                "Pediatrics",
                "Oncology",
                "Dermatology",
                "Emergency Medicine",
            ],
        )
        phone = st.text_input("Phone")
        email = st.text_input("Email")
        submitted = st.form_submit_button("Add doctor", icon=":material/person_add:")

    if submitted:
        if not first_name.strip() or not last_name.strip() or not phone.strip():
            st.error("First name, last name, and phone are required.")
        else:
            create_doctor(
                first_name.strip(),
                last_name.strip(),
                specialty,
                phone.strip(),
                email.strip(),
            )
            st.success("Doctor added.")
            st.rerun()
