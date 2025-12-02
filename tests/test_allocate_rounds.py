# tests/test_allocate_rounds.py
from firing_range_app.core import database
from firing_range_app.core.trainee_manager import allocate_rounds, add_trainee

import mongomock
def setup_module(module):
    # Use in-memory DB
    database._client = mongomock.MongoClient()


def test_allocate_rounds_success():
    # Add a trainee first
    tid, created = add_trainee({"trainee_id": "TR001", "trainee_name": "Krishna"})
    assert created is True

    tid, success = allocate_rounds("TR001", 20)
    assert tid == "TR001"
    assert success is True

    db = database.get_db()
    trainee = db["trainees"].find_one({"trainee_id": "TR001"})
    assert trainee["rounds_allotted"] == 20


def test_allocate_rounds_invalid():
    try:
        allocate_rounds("TR001", 0)
        assert False, "Expected ValueError"
    except ValueError as e:
        assert "greater than zero" in str(e)


def test_allocate_rounds_nonexistent():
    tid, success = allocate_rounds("NON_EXIST", 10)
    assert tid == "NON_EXIST"
    assert success is False
