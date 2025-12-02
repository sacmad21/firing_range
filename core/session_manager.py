from datetime import datetime
from typing import Dict, Tuple
from uuid import uuid4

from .database import get_db
from utils.validators import validate_parameters

from typing import Dict, Tuple
from datetime import datetime

from .database import get_db


def get_next_session_id() -> str:
    db = get_db()
    coll = db["sessions"]
    
    last = coll.find_one(
        {}, sort=[("created_at", -1)]
    )
    if last and "session_id" in last:
        try:
            last_num = int(last["session_id"].replace("SHT", ""))
        except ValueError:
            last_num = 0
    else:
        last_num = 0

    new_id = f"SHT{last_num + 1:04d}"
    return new_id


def assign_trainee_to_session(session_id: str, trainee_id: str) -> Tuple[Dict, bool]:
    """
    Assign a trainee to an existing session.

    Args:
        session_id (str): ID of the firing session
        trainee_id (str): ID of the trainee to be assigned

    Returns:
        (session_doc, success)
        - session_doc: dict (updated session document)
        - success: bool (True if trainee added, False otherwise)

    Raises:
        ValueError if session or trainee not found.
    """
    db = get_db()
    trainees_coll = db["trainees"]
    sessions_coll = db["sessions"]

    session = sessions_coll.find_one({"session_id": session_id})
    if not session:
        raise ValueError(f"Session not found: {session_id}")

    trainee = trainees_coll.find_one({"trainee_id": trainee_id})
    if not trainee:
        raise ValueError(f"Trainee not found: {trainee_id}")

    # Prepare trainee reference (minimal data to avoid heavy nesting)
    trainee_ref = {
        "trainee_id": trainee["trainee_id"],
        "trainee_name": trainee["trainee_name"],
        "rounds_allotted": trainee.get("rounds_allotted", 0),
        "weapon": trainee.get("weapon", session.get("weapon")),
        "target": session.get("target", {}).get("type", ""),
        "type_of_practice": session.get("practice", {}).get("type", "")
    }

    # Check if already assigned
    if any(t["trainee_id"] == trainee_id for t in session.get("trainees", [])):
        return session, False

    sessions_coll.update_one(
        {"session_id": session_id},
        {"$push": {"trainees": trainee_ref}, "$set": {"updated_at": datetime.utcnow()}}
    )

    updated_session = sessions_coll.find_one({"session_id": session_id})
    return updated_session, True





def create_session(session_id: str, params: Dict) -> Tuple[Dict, bool]:
    """
    Create and store a firing session in MongoDB.

    Args:
        session_id (str): Unique session identifier. If empty, auto-generate.
        params (dict): Session parameters (already validated)

    Returns:
        (session_object, created)
        - session_object: dict (saved session document)
        - created: bool (True if inserted, False if already existed or invalid)
    """
    # --- validate params first ---

    valid, errors = validate_parameters(params)
    if not valid:
        
        raise ValueError(f"Invalid parameters: {errors}")

    db = get_db()
    coll = db["sessions"]

    coll.create_index("session_id", unique=True)

    if not session_id:
        session_id = f"S{uuid4().hex[:8].upper()}"

    # Check if session already exists
    existing = coll.find_one({"session_id": session_id})
    if existing:
        return existing, False

    session_doc = {
        "session_id": session_id,
        **params,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }

    coll.insert_one(session_doc)
    return session_doc, True
