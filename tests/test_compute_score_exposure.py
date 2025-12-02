import mongomock
from firing_range_app.core import database
from firing_range_app.core.firing_logic import record_hit, compute_score


def setup_module(module):
    database._client = mongomock.MongoClient()


def test_per_exposure_scoring():
    # exposure 1: near center
    record_hit(
        session_id="S800",
        trainee_id="TR800",
        method="manual",
        exposure_no=1,
        manual_hits=[{"cx_norm": 0.51, "cy_norm": 0.49}]
    )
    # exposure 2: further away
    record_hit(
        session_id="S800",
        trainee_id="TR800",
        method="manual",
        exposure_no=2,
        manual_hits=[{"cx_norm": 0.7, "cy_norm": 0.7}]
    )

    report = compute_score("TR800", "S800")
    assert report["num_hits"] == 2
    assert "overall" in report
    assert "per_exposure" in report
    assert 1 in report["per_exposure"]
    assert 2 in report["per_exposure"]
    assert report["per_exposure"][1]["classification"] in ["Excellent", "Good", "Average", "Poor"]
