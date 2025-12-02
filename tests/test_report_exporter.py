import os
from firing_range_app.core.report_exporter import export_leaderboard_to_excel
from firing_range_app.core import database
import mongomock

def setup_module(module):
    # Use in-memory DB
    database._client = mongomock.MongoClient()


def Mtest_export_leaderboard_to_excel(tmpdir):
    leaderboard = [
        {"rank": 1, "trainee_id": "T1", "num_hits": 5, "accuracy": 0.05, "grouping": 0.01, "classification": "Excellent"},
        {"rank": 2, "trainee_id": "T2", "num_hits": 3, "accuracy": 0.12, "grouping": 0.04, "classification": "Good"}
    ]

    output_path = os.path.join(tmpdir, "leaderboard.xlsx")
    result_path = export_leaderboard_to_excel("S1000", leaderboard, output_path=output_path)

    assert os.path.exists(result_path)
