import streamlit as st

from utils.database import list_appointments, list_doctors, list_patients


st.title("Hospital overview", icon=":material/dashboard:")

patient_count = len(list_patients())
doctor_count = len(list_doctors())
appointment_count = len(list_appointments())

patient_card, doctor_card, appointment_card = st.columns(3)
patient_card.metric("Registered patients", patient_count)
doctor_card.metric("Available doctors", doctor_count)
appointment_card.metric("Appointments", appointment_count)

st.caption("Use the sidebar to manage patients and doctors.")
