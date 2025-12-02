import mongomock
import pytest
from firing_range_app.core import database
from firing_range_app.core.session_manager import create_session
from firing_range_app.core.firing_logic import start_firing_session


def setup_module(module):
    database._client = mongomock.MongoClient()


def sample_valid_session():
    return {
        "sessionMeta": {
            "session_id": "S400",
            "created_at": "2025-09-28T10:00:00Z",
            "instructor": "Officer D"
        },
        "exercise": "Custom",
        "weapon": "5.56mm INSAS Rifle",
        "type_of_fire": "Single",
        "range_m": 25,
        "practice": {"name": "Grouping", "type": "Grouping", "rounds_allotted": 5},
        "position": "Prone",
        "environment": {"time_of_day": "Day", "only_static_target": True, "terrain": 1},
        "target": {"type": "Fig11 Line"},
        "timings": {"time_sec": 10, "exposures": 3, "uptime_sec": 5, "downtime_sec": 3},
        "trainees": []
    }


def test_start_firing_session_success():
    params = sample_valid_session()
    create_session("S400", params)

    session, status = start_firing_session("S400")
    assert status == "completed"
    assert session["status"] == "completed"
    assert "exposure_log" in session
    assert len(session["exposure_log"]) == 6  # 3 exposures => up+down each


def test_start_firing_session_invalid():
    with pytest.raises(ValueError):
        start_firing_session("INVALID_SESSION")


def test_start_firing_session_zero_exposures():
    params = sample_valid_session()
    params["timings"]["exposures"] = 0
    create_session("S401", params)
    with pytest.raises(ValueError):
        start_firing_session("S401")
