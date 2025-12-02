import mongomock
import os
from core import database
from core.session_archive import export_session_archive


def setup_module(module):
    database._client = mongomock.MongoClient()


def test_export_session_archive(tmp_path):
    db = database.get_db()
    db["sessions"].insert_one({"session_id": "S111", "exercise": "ARC"})
    db["hits"].insert_one({
        "session_id": "S111",
        "trainee_id": "T1",
        "hits": [{"cx_norm": 0.5, "cy_norm": 0.5}]
    })

    archive_path = export_session_archive("S111", out_dir=str(tmp_path))
    assert os.path.exists(archive_path)
    assert archive_path.endswith("S111_archive.zip")
