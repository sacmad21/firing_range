import pytest
from firing_range_app.utils.validators import validate_parameters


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


def test_valid_params_pass():
    params = sample_valid_params()
    valid, errors = validate_parameters(params)
    assert valid is True
    assert errors == []


def test_invalid_params_fail():
    params = sample_valid_params()
    params["range_m"] = 999  # not in enum
    valid, errors = validate_parameters(params)
    assert valid is False
    assert any("999" in e for e in errors)


def test_missing_required_field():
    params = sample_valid_params()
    del params["weapon"]
    valid, errors = validate_parameters(params)
    assert valid is False
    assert any("weapon" in e for e in errors)
