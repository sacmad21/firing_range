import os
from firing_range_app.core.individual_report import generate_individual_report_pdf
from firing_range_app.core.leaderboard_report import generate_leaderboard_report_pdf
from datetime import datetime
from firing_range_app.core.session_manager import create_session
from firing_range_app.core.firing_logic import record_hit
from firing_range_app.core import database
import mongomock


def setup_module(module):
    database._client = mongomock.MongoClient()

def setup_dummy_data():

    print("setup_dummy_data -- now access DB")
    db = database.get_db()

    db["sessions"].insert_one({
        "session_id": "S1000",
        "exercise": "Custom",
        "weapon": "INSAS Rifle",
        "range_m": 100,
        "practice": {"name": "Grouping", "type": "Grouping"},
        "environment": {"time_of_day": "Day", "only_static_target": True, "terrain": 1},
        "target": {"type": "Fig11 Line"},
        "timings": {"time_sec": 10, "exposures": 2, "uptime_sec": 5, "downtime_sec": 5},
        "trainees": [{"lane": 1, "trainee_id": "T001", "trainee_name": "Ravi"}],
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    })

    db["hits"].insert_many([
        {
            "session_id": "S1000",
            "trainee_id": "T001",
            "method": "manual",
            "exposure_no": 1,
            "hits": [{"cx_norm": 0.5, "cy_norm": 0.52}],
        },
        {
            "session_id": "S1000",
            "trainee_id": "T001",
            "method": "manual",
            "exposure_no": 2,
            "hits": [{"cx_norm": 0.6, "cy_norm": 0.55}],
        },
    ])

def test_generate_report_individual(tmpdir):
    setup_dummy_data()
    out_path = generate_individual_report_pdf("S1000", "T001", out_dir=str(tmpdir))
    assert os.path.exists(out_path)
    print(f"✅ Individual report created: {out_path}")


def test_generate_report_leaderboard(tmpdir):
    setup_dummy_data()
    out_path = generate_leaderboard_report_pdf("S1000", out_dir=str(tmpdir))
    assert os.path.exists(out_path)
    print(f"✅ Leaderboard report created: {out_path}")
