import os
import json
import zipfile
from .database import get_db
from .individual_report import generate_individual_report_pdf
from .leaderboard_report import generate_leaderboard_report_pdf


def export_session_archive(session_id: str, out_dir="archives", include_individual=True) -> str:
    """
    Export a full archive of a session including:
    - Leaderboard PDF
    - Individual PDFs (optional)
    - Raw JSON (session config + hits)
    - Charts & Images

    Args:
        session_id (str): Session identifier
        out_dir (str): Where to save the archive
        include_individual (bool): Include individual trainee reports

    Returns:
        str: Path to ZIP archive
    """
    db = get_db()
    sessions = db["sessions"]
    hits_coll = db["hits"]

    session_doc = sessions.find_one({"session_id": session_id})
    if not session_doc:
        raise ValueError(f"Session not found: {session_id}")

    os.makedirs(out_dir, exist_ok=True)
    session_folder = os.path.join(out_dir, session_id)
    os.makedirs(session_folder, exist_ok=True)

    # Save raw JSON
    with open(os.path.join(session_folder, "session.json"), "w") as f:
        json.dump(session_doc, f, indent=2)

    hits = list(hits_coll.find({"session_id": session_id}))
    with open(os.path.join(session_folder, "hits.json"), "w") as f:
        json.dump(hits, f, indent=2)

    # Generate leaderboard PDF
    leaderboard_pdf = generate_leaderboard_report_pdf(session_id, out_dir=session_folder)

    # Generate individual reports
    if include_individual:
        trainee_ids = hits_coll.distinct("trainee_id", {"session_id": session_id})
        for tid in trainee_ids:
            generate_individual_report_pdf(session_id, tid, out_dir=session_folder)

    # Create ZIP
    zip_path = os.path.join(out_dir, f"{session_id}_archive.zip")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
        for root, _, files in os.walk(session_folder):
            for file in files:
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, out_dir)
                zipf.write(full_path, rel_path)

    return zip_path
