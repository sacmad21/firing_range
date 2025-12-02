import os
import time
from .database import get_db
from datetime import datetime
from typing import List, Dict, Union, Tuple
from .hit_detection import full_pipeline_detect_and_reconstruct

import math
from typing import Dict, List, Tuple
from .database import get_db
from typing import List
from .database import get_db

import math
from statistics import mean, pstdev
from typing import Dict, Optional
from .database import get_db


# Example ring map (normalized radius : score)
RING_SCORES = [
    (0.1, 10),
    (0.2, 9),
    (0.3, 8),
    (0.4, 7),
    (0.5, 6),
    (0.6, 5),
    (0.7, 4),
    (0.8, 3),
    (0.9, 2),
    (1.0, 1)
]


# Example scaling factors per distance (real values may come from MongoDB master data)
DISTANCE_SCALE = {
    10: 1.0,
    25: 0.8,
    50: 0.6,
    100: 0.4,
    150: 0.3,
    200: 0.25,
    300: 0.2
}

BACKGROUND_MAP = {
    10: "bg_near.png",
    25: "bg_short.png",
    50: "bg_mid.png",
    100: "bg_long.png",
    150: "bg_far.png",
    200: "bg_farther.png",
    300: "bg_farthest.png"
}
    


def compute_session_leaderboard(session_id: str) -> List[dict]:
    """
    Generate a leaderboard for a firing session, ranking trainees by accuracy.

    Args:
        session_id (str): ID of the session

    Returns:
        list of dict: [
            {
              "rank": int,
              "trainee_id": str,
              "num_hits": int,
              "accuracy": float,
              "grouping": float,
              "classification": str
            }
        ]
    """
    db = get_db()
    hits_coll = db["hits"]

    # Find all unique trainee_ids in this session
    trainee_ids = hits_coll.distinct("trainee_id", {"session_id": session_id})

    scores = []
    for tid in trainee_ids:
        score = compute_score(session_id, tid )
        scores.append({
            "trainee_id": tid,
            "num_hits": score["num_hits"],
            "accuracy": score["overall"]["accuracy"],
            "grouping": score["overall"]["grouping"],
            "classification": score["overall"]["classification"]
        })

    # Rank trainees (lower accuracy = better)
    scores.sort(key=lambda s: (s["accuracy"] if s["accuracy"] is not None else 999))
    for i, s in enumerate(scores, start=1):
        s["rank"] = i

    return scores








def compute_score(trainee_id: str, session_id: Optional[str] = None) -> Dict:
    """
    Compute overall and per-exposure scores for a trainee.

    Args:
        trainee_id (str): Unique trainee identifier
        session_id (str, optional): If provided, filter hits by session

    Returns:
        dict: report with overall and per-exposure scoring
    """
    db = get_db()
    hits_coll = db["hits"]

    query = {"trainee_id": trainee_id}
    if session_id:
        query["session_id"] = session_id

    all_hits = []
    per_exposure = {}

    for doc in hits_coll.find(query):
        exp_no = doc.get("exposure_no")
        for h in doc.get("hits", []):
            hit = {"cx": h["cx_norm"], "cy": h["cy_norm"]}
            all_hits.append(hit)
            if exp_no is not None:
                per_exposure.setdefault(exp_no, []).append(hit)

    if not all_hits:
        return {
            "trainee_id": trainee_id,
            "session_id": session_id,
            "num_hits": 0,
            "overall": {
                "accuracy": None,
                "grouping": None,
                "classification": "No Shots"
            },
            "per_exposure": {}
        }

    # helper
    def _score_from_hits(hits):
        center = (0.5, 0.5)
        distances = [math.hypot(h["cx"] - center[0], h["cy"] - center[1]) for h in hits]
        accuracy = mean(distances)
        grouping = pstdev(distances) if len(distances) > 1 else 0.0
        if accuracy <= 0.05 and grouping <= 0.02:
            classification = "Excellent"
        elif accuracy <= 0.10 and grouping <= 0.05:
            classification = "Good"
        elif accuracy <= 0.20:
            classification = "Average"
        else:
            classification = "Poor"
        return {
            "accuracy": round(accuracy, 4),
            "grouping": round(grouping, 4),
            "classification": classification
        }

    # overall score
    overall = _score_from_hits(all_hits)

    # per exposure scores
    per_exposure_scores = {exp: _score_from_hits(hlist) for exp, hlist in per_exposure.items()}

    return {
        "trainee_id": trainee_id,
        "session_id": session_id,
        "num_hits": len(all_hits),
        "overall": overall,
        "per_exposure": per_exposure_scores
    }




def record_hit(
    session_id: str,
    trainee_id: str,
    method: str,
    exposure_no: int = None,
    manual_hits: List[Dict] = None,
    scene_img_path: str = None,
    target_png_path: str = None,
    background_path: str = None,
    observed_distance_m: float = None,
    base_target_distance_m: float = 10.0,
) -> Dict:
    """
    Record bullet hits for a trainee in a session.

    Args:
        session_id (str): Session identifier
        trainee_id (str): Trainee identifier
        method (str): "manual", "camera", or "scanned"
        exposure_no (int): Exposure number (optional, if mapping to specific exposure)
        manual_hits (list): For manual mode, list of {"cx_norm": float, "cy_norm": float}
        scene_img_path (str): Path to scene or scanned image (for vision modes)
        target_png_path (str): Transparent PNG of target
        background_path (str): Background image
        observed_distance_m (float): Distance at which image was captured
        base_target_distance_m (float): Base distance reference (default 10m)

    Returns:
        dict: {"session_id":..., "trainee_id":..., "method":..., "hits":[...]}
    """
    db = get_db()
    hits_coll = db["hits"]

    if method == "manual":
        if not manual_hits:
            raise ValueError("Manual mode requires manual_hits list")
        hits = manual_hits

    elif method in ("camera", "scanned"):
        if not (scene_img_path and target_png_path and background_path and observed_distance_m):
            raise ValueError("Camera/Scanned mode requires scene, target, background, and distance")

        result = full_pipeline_detect_and_reconstruct(
            scene_img_path=scene_img_path,
            target_png_path=target_png_path,
            background_path=background_path,
            output_composite_path=f"{session_id}_{trainee_id}_composite.png",
            observed_distance_m=observed_distance_m,
            base_target_distance_m=base_target_distance_m,
        )
        hits = result["hits"]

    else:
        raise ValueError(f"Unsupported method: {method}")

    # Prepare DB doc
    record = {
        "session_id": session_id,
        "trainee_id": trainee_id,
        "method": method,
        "exposure_no": exposure_no,
        "hits": hits,
        "timestamp": datetime.utcnow(),
    }

    hits_coll.insert_one(record)
    print("Hits added --> " , record )
    return record





def start_firing_session(session_id: str) -> Tuple[Dict, str]:
    """
    Start a firing session and simulate exposures.

    Args:
        session_id (str): ID of the firing session.

    Returns:
        (session_doc, status)
        - session_doc: dict (final session record)
        - status: str ("completed" or "error")
    """
    db = get_db()
    sessions_coll = db["sessions"]

    session = sessions_coll.find_one({"session_id": session_id})
    if not session:
        raise ValueError(f"Session not found: {session_id}")

    timings = session.get("timings", {})
    exposures = timings.get("exposures", 0)
    uptime = timings.get("uptime_sec", 0)
    downtime = timings.get("downtime_sec", 0)

    if exposures <= 0:
        raise ValueError("Invalid exposures configured")

    # Mark session as running
    sessions_coll.update_one(
        {"session_id": session_id},
        {"$set": {"status": "running", "started_at": datetime.utcnow()}}
    )

    # Simulate exposures (in real app this will trigger target visibility logic)
    exposure_log = []
    for i in range(exposures):
        # Target up
        exposure_start = datetime.utcnow()
        exposure_log.append({"exposure": i + 1, "status": "up", "time": exposure_start})
        time.sleep(0.01)  # placeholder for uptime (replace with real trigger)

        # Target down
        exposure_end = datetime.utcnow()
        exposure_log.append({"exposure": i + 1, "status": "down", "time": exposure_end})
        time.sleep(0.01)  # placeholder for downtime

    # Finalize session
    sessions_coll.update_one(
        {"session_id": session_id},
        {
            "$set": {
                "status": "completed",
                "completed_at": datetime.utcnow(),
                "exposure_log": exposure_log
            }
        }
    )

    session = sessions_coll.find_one({"session_id": session_id})
    return session, "completed"



def configure_target(session_id: str, target_type: str, distance: int) -> Tuple[Dict, bool]:
    """
    Configure target for a session (simulate distance with scaling & background).

    Args:
        session_id (str): Firing session id
        target_type (str): e.g., "Fig11 Line"
        distance (int): 10–300 meters

    Returns:
        (target_config, success)
        - target_config: dict with target details
        - success: bool
    """
    if distance not in DISTANCE_SCALE:
        raise ValueError(f"Unsupported distance: {distance}")

    db = get_db()
    sessions_coll = db["sessions"]

    session = sessions_coll.find_one({"session_id": session_id})
    if not session:
        raise ValueError(f"Session not found: {session_id}")

    # In real app, fetch base image path from DB or config
    base_image = f"targets/{target_type.replace(' ', '_').lower()}.png"

    target_config = {
        "type": target_type,
        "distance": distance,
        "scale": DISTANCE_SCALE[distance],
        "background": f"backgrounds/{BACKGROUND_MAP[distance]}",
        "image": base_image
    }

    sessions_coll.update_one(
        {"session_id": session_id},
        {"$set": {"target": target_config, "updated_at": datetime.utcnow()}}
    )

    return target_config, True
