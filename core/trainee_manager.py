# firing_range_app/core/trainee_manager.py

from datetime import datetime
from typing import Dict, Any, Tuple
from uuid import uuid4
from typing import Dict, Any, Tuple
from datetime import datetime
from uuid import uuid4


from .database import get_db

_REQUIRED_FIELDS = ["trainee_name"]  # keep minimal; add more when needed

from datetime import datetime
from typing import Tuple
from .database import get_db


def allocate_rounds(trainee_id: str, rounds: int) -> Tuple[str, bool]:
    """
    Allocate number of rounds (bullets) to a trainee.

    Args:
        trainee_id (str): Unique trainee identifier
        rounds (int): Number of rounds to allot (must be >0)

    Returns:
        (trainee_id, success)
        - trainee_id: str
        - success: bool (True if updated, False if trainee not found or invalid input)

    Raises:
        ValueError: if rounds <= 0
    """
    if rounds <= 0:
        raise ValueError("Rounds must be greater than zero")

    db = get_db()
    coll = db["trainees"]

    result = coll.update_one(
        {"trainee_id": trainee_id},
        {"$set": {"rounds_allotted": rounds, "updated_at": datetime.utcnow()}}
    )

    return trainee_id, (result.modified_count > 0)




def add_trainee(trainee_data: Dict[str, Any]) -> Tuple[str, bool]:
    """
    Create (or detect existing) trainee in MongoDB.

    Returns:
        (trainee_id, created)
        - trainee_id: str
        - created: bool (True if inserted, False if already existed)
    Raises:
        ValueError if required fields are missing.
    """
    # --- validate inputs ---
    for f in _REQUIRED_FIELDS:
        if not trainee_data.get(f) or not str(trainee_data[f]).strip():
            raise ValueError(f"Missing required field: {f}")

    db = get_db()
    coll = db["trainees"]
    coll.create_index("trainee_id", unique=True)

    # If trainee_id provided, check directly
    if trainee_data.get("trainee_id"):
        trainee_id = trainee_data["trainee_id"].strip().upper()
        existing = coll.find_one({"trainee_id": trainee_id})
        if existing:
            return trainee_id, False
    else:
        # Auto-generate ID in TAxxxx format
        last = coll.find_one(
            {"trainee_id": {"$regex": r"^TA\d{4}$"}},
            sort=[("trainee_id", -1)]
        )
        if last and "trainee_id" in last:
            last_num = int(last["trainee_id"][2:])  # strip "TA"
            new_num = last_num + 1
        else:
            new_num = 1
        trainee_id = f"TA{new_num:04d}"

    # Final check (idempotency)
    existing = coll.find_one({"trainee_id": trainee_id})
    if existing:
        return trainee_id, False

    doc = {
        "trainee_id": trainee_id,
        "trainee_name": trainee_data["trainee_name"],
        "rank": trainee_data.get("rank"),
        "unit": trainee_data.get("unit"),
        "phone": trainee_data.get("phone"),
        "meta": trainee_data.get("meta", {}),
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }

    coll.insert_one(doc)
    return trainee_id, True




def add_trainee2(trainee_data: Dict[str, Any]) -> Tuple[str, bool]:
    """
    Create (or detect existing) trainee in MongoDB.

    Returns:
        (trainee_id, created)
        - trainee_id: str (provided or auto-generated)
        - created: bool (True if inserted, False if already existed)
    Raises:
        ValueError if required fields are missing.
    """
    # --- validate inputs ---
    for f in _REQUIRED_FIELDS:
        if not trainee_data.get(f) or not str(trainee_data[f]).strip():
            raise ValueError(f"Missing required field: {f}")

    trainee_id = (trainee_data.get("trainee_id") or
                  f"T{uuid4().hex[:8].upper()}")

    db = get_db()
    coll = db["trainees"]

    # Idempotent: ensure a unique index exists for trainee_id
    coll.create_index("trainee_id", unique=True)

    # If already exists, do not overwrite — return created=False
    existing = coll.find_one({"trainee_id": trainee_id})
    if existing:
        return trainee_id, False

    doc = {
        "trainee_id": trainee_id,
        "trainee_name": trainee_data["trainee_name"],
        "rank": trainee_data.get("rank"),
        "unit": trainee_data.get("unit"),
        "phone": trainee_data.get("phone"),
        "meta": trainee_data.get("meta", {}),
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }

    coll.insert_one(doc)
    return trainee_id, True



