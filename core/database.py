# import mongomock
import pymongo
import os

_client = None

def get_db():
    global _client
    print("DB accessed")

    if _client is None:

        # Force mongomock if pytest is running

        if "PYTEST_CURRENT_TEST" in os.environ:
           print("DB created for PYTEST")
           _client = mongomock.MongoClient()
           _client = pymongo.MongoClient("mongodb://localhost:27017/")

        else:

            print("DB created with Prod MONGO")
            _client = pymongo.MongoClient("mongodb://localhost:27017/")
    return _client["firing_range"]
