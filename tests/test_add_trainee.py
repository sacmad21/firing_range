# tests/test_add_trainee.py
import os
import sys, os

# sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Get current working directory
cwd = os.getcwd()

print("Current Working Directory:", cwd)


import mongomock
import importlib

from firing_range_app.core import database
from firing_range_app.core.trainee_manager import add_trainee


def setup_module(module):
    # Swap the real client with an in-memory mongomock client
    database._client = mongomock.MongoClient()

def test_add_trainee_creates_new():
    trainee = {"trainee_name": "Sirajuddin", "rank": "Nb/Sub", "unit": "Kerala Police"}
    tid, created = add_trainee(trainee)

    assert created is True
    assert isinstance(tid, str)
    db = database.get_db()
    assert db["trainees"].count_documents({"trainee_id": tid}) == 1

def test_add_trainee_duplicate_returns_false():
    db = database.get_db()
    db["trainees"].insert_one({"trainee_id": "TR123", "trainee_name": "Gopal"})

    tid, created = add_trainee({"trainee_id": "TR123", "trainee_name": "Gopal"})
    assert tid == "TR123"
    assert created is False

def test_add_trainee_missing_name_raises():
    try:
        add_trainee({})
        assert False, "Expected ValueError"
    except ValueError as e:
        assert "trainee_name" in str(e)
