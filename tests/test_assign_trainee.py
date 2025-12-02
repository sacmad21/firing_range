import mongomock
import pytest
from firing_range_app.core import database
from firing_range_app.core.trainee_manager import add_trainee
from firing_range_app.core.session_manager import create_session, assign_trainee_to_session


def setup_module(module):
    database._client = mongomock.MongoClient()


def sample_valid_session():
    return {
        "sessionMeta": {
            "session_id": "S200",
            "created_at": "2025-09-28T10:00:00Z",
            "instructor": "Officer B"
        },
        "exercise": "Custom",
        "weapon": "5.56mm INSAS Rifle",
        "type_of_fire": "Single",
        "range_m": 25,
        "practice": {"name": "Grouping", "type": "Grouping", "rounds_allotted": 5},
        "position": "Standing",
        "environment": {"time_of_day": "Day", "only_static_target": True, "terrain": 1},
        "target": {"type": "Fig11 Line"},
        "timings": {"time_sec": 10, "exposures": 5, "uptime_sec": 5, "downtime_sec": 3},
        "trainees": []
    }


def test_assign_trainee_success():
    # Add trainee
    tid, _ = add_trainee({"trainee_id": "TR200", "trainee_name": "Amit"})
    
    # Create session
    params = sample_valid_session()
    create_session("S200", params)

    updated_session, success = assign_trainee_to_session("S200", "TR200")

    assert success is True

    assert any(t["trainee_id"] == "TR200" for t in updated_session["trainees"])


def test_assign_trainee_duplicate():
    tid, _ = add_trainee({"trainee_id": "TR201", "trainee_name": "Rahul"})
    params = sample_valid_session()
    create_session("S201", params)

    assign_trainee_to_session("S201", "TR201")
    updated_session, success = assign_trainee_to_session("S201", "TR201")
    assert success is False


def test_assign_trainee_invalid_session():
    tid, _ = add_trainee({"trainee_id": "TR202", "trainee_name": "Vikram"})
    with pytest.raises(ValueError):
        assign_trainee_to_session("INVALID_SESSION", "TR202")


def test_assign_trainee_invalid_trainee():
    params = sample_valid_session()
    create_session("S203", params)
    with pytest.raises(ValueError):
        assign_trainee_to_session("S203", "INVALID_TRAINEE")
