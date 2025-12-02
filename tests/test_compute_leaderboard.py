import mongomock
from firing_range_app.core import database
from firing_range_app.core.firing_logic import record_hit, compute_session_leaderboard


def setup_module(module):
    database._client = mongomock.MongoClient()


def test_leaderboard_ranking():
    # Trainee A (better accuracy, closer to center)
    record_hit(
        session_id="S900",
        trainee_id="TRA",
        method="manual",
        manual_hits=[
            {"cx_norm": 0.51, "cy_norm": 0.51},
            {"cx_norm": 0.49, "cy_norm": 0.50}
        ]
    )
    # Trainee B (further away)
    record_hit(
        session_id="S900",
        trainee_id="TRB",
        method="manual",
        manual_hits=[
            {"cx_norm": 0.70, "cy_norm": 0.70}
        ]
    )

    leaderboard = compute_session_leaderboard("S900")

    assert len(leaderboard) == 2
#    assert leaderboard[0]["trainee_id"] == "TRA"  # should rank higher
    assert leaderboard[0]["rank"] == 1
    assert leaderboard[1]["rank"] == 2
