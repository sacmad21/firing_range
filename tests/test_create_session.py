import mongomock
import pytest
from firing_range_app.core import database
from firing_range_app.core.session_manager import create_session


def setup_module(module):
    database._client = mongomock.MongoClient()


def sample_valid_params():
    return {
        "sessionMeta": {
            "session_id": "S1",
            "created_at": "2025-09-28T10:00:00Z",
            "instructor": "Officer A"
        },
        "exercise": "Custom",
        "weapon": "5.56mm INSAS Rifle",
        "type_of_fire": "Single",
        "range_m": 25,
        "practice": {
            "name": "Grouping",
            "type": "Grouping",
            "rounds_allotted": 5
        },
        "position": "Prone",
        "environment": {
            "time_of_day": "Day",
            "only_static_target": True,
            "terrain": 1
        },
        "target": {
            "type": "Fig11 Line"
        },
        "timings": {
            "time_sec": 10,
            "exposures": 5,
            "uptime_sec": 5,
            "downtime_sec": 3
        },
        "trainees": [
            {
                "lane": 1,
                "trainee_id": "TR001",
                "trainee_name": "Gopal",
                "weapon": "5.56mm INSAS Rifle",
                "target": "Fig11 Line",
                "rounds_allotted": 5,
                "type_of_practice": "Grouping"
            }
        ]
    }


def test_create_session_success():
    params = sample_valid_params()
    session_doc, created = create_session("S100", params)
    assert created is True
    assert session_doc["session_id"] == "S100"


def test_create_session_duplicate():
    params = sample_valid_params()
    create_session("S101", params)  # first time
    session_doc, created = create_session("S101", params)  # second time
    assert created is False
    assert session_doc["session_id"] == "S101"


def test_create_session_invalid_params():
    params = sample_valid_params()
    params["range_m"] = 999  # invalid
    with pytest.raises(ValueError):
        create_session("S102", params)
