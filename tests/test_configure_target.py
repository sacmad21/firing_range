import mongomock
import pytest
from firing_range_app.core import database
from firing_range_app.core.session_manager import create_session
from firing_range_app.core.firing_logic import configure_target


def setup_module(module):
    database._client = mongomock.MongoClient()


def sample_valid_session():
    return {
        "sessionMeta": {
            "session_id": "S300",
            "created_at": "2025-09-28T10:00:00Z",
            "instructor": "Officer C"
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


def test_configure_target_success():
    params = sample_valid_session()
    create_session("S300", params)

    target_config, success = configure_target("S300", "Fig11 Line", 100)
    assert success is True
    assert target_config["type"] == "Fig11 Line"
    assert target_config["distance"] == 100
    assert target_config["scale"] == 0.4
    assert "backgrounds/" in target_config["background"]


def test_configure_target_invalid_distance():
    params = sample_valid_session()
    create_session("S301", params)

    with pytest.raises(ValueError):
        configure_target("S301", "Fig11 Line", 999)


def test_configure_target_invalid_session():
    with pytest.raises(ValueError):
        configure_target("INVALID_SESSION", "Fig11 Line", 25)
