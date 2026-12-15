from pathlib import Path

from streamlit.testing.v1 import AppTest


PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENTRY_POINT = PROJECT_ROOT / "streamlit_app.py"


def test_entry_point_runs() -> None:
    app = AppTest.from_file(ENTRY_POINT, default_timeout=10).run(timeout=10)
    assert not app.exception


def test_patients_page_runs() -> None:
    app = AppTest.from_file(ENTRY_POINT, default_timeout=10).run(timeout=10)
    app.switch_page("app_pages/patients.py").run(timeout=10)
    assert not app.exception


def test_doctors_page_runs() -> None:
    app = AppTest.from_file(ENTRY_POINT, default_timeout=10).run(timeout=10)
    app.switch_page("app_pages/doctors.py").run(timeout=10)
    assert not app.exception


def test_appointments_page_runs() -> None:
    app = AppTest.from_file(ENTRY_POINT, default_timeout=10).run(timeout=10)
    app.switch_page("app_pages/appointments.py").run(timeout=10)
    assert not app.exception


def test_dashboard_page_runs() -> None:
    app = AppTest.from_file(ENTRY_POINT, default_timeout=10).run(timeout=10)
    app.switch_page("app_pages/dashboard.py").run(timeout=10)
    assert not app.exception
