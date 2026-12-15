import streamlit as st

from utils.database import initialize_database


st.set_page_config(
    page_title="Hospital Management System",
    page_icon=":material/local_hospital:",
    layout="wide",
)

initialize_database()

pages = [
    st.Page("app_pages/home.py", title="Home", icon=":material/home:", default=True),
    st.Page("app_pages/patients.py", title="Patients", icon=":material/person:"),
    st.Page("app_pages/doctors.py", title="Doctors", icon=":material/stethoscope:"),
    st.Page("app_pages/appointments.py", title="Appointments", icon=":material/calendar_month:"),
    st.Page("app_pages/dashboard.py", title="Dashboard", icon=":material/analytics:"),
]

page = st.navigation(pages, position="sidebar")
page.run()
