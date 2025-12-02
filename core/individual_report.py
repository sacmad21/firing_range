import os
from jinja2 import Environment, FileSystemLoader
from openpyxl import Workbook
from openpyxl.drawing.image import Image as XLImage
from .firing_logic import compute_score
from .database import get_db


import os
from jinja2 import Environment, FileSystemLoader
from weasyprint import HTML


def generate_individual_report_pdf(session_id: str, trainee_id: str,
                                   template_dir="templates", out_dir="reports") -> str:
    """
    Generate a detailed PDF report for a trainee:
    - Input parameters
    - Composite target image
    - Scores (overall + per exposure)
    """
    print("generate_individual_report_pdf -- now access DB")
    
    db = get_db()

    sessions = db["sessions"]

    print("=== All Sessions in DB === in generate reports")    
    for s in sessions.find():
        print(f"Session ID: {s.get('session_id')}, Exercise: {s.get('exercise')}, Weapon: {s.get('weapon')}")


    session_doc = sessions.find_one({"session_id": session_id})
    if not session_doc:
        raise ValueError(f"Session not found: {session_id}")

    score_report = compute_score(trainee_id, session_id)

    # Prepare Jinja environment
    env = Environment(loader=FileSystemLoader(template_dir))
    template = env.get_template("individual_report.html")

    composite_path = f"{session_id}_{trainee_id}_composite.png"
    context = {
        "session": session_doc,
        "trainee_id": trainee_id,
        "score": score_report,
        "composite_image": composite_path if os.path.exists(composite_path) else None
    }

    html_out = template.render(context)

    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"individual_{session_id}_{trainee_id}.pdf")

    HTML(string=html_out, base_url=".").write_pdf(out_path)
    return out_path


def generate_individual_report(session_id: str, trainee_id: str, template_dir="templates", out_dir="reports") -> str:
    """
    Generate a detailed report for a single trainee.
    - Includes input params, composite target image, and scores.
    - Output: Excel file.

    Args:
        session_id: str
        trainee_id: str
        template_dir: directory with Jinja2 templates
        out_dir: where to save reports

    Returns:
        str: path of generated Excel file
    """
    db = get_db()
    sessions = db["sessions"]
    hits = db["hits"]

    session_doc = sessions.find_one({"session_id": session_id})
    if not session_doc:
        raise ValueError(f"Session not found: {session_id}")

    # Compute score
    score_report = compute_score(trainee_id, session_id)

    # Prepare data for Jinja
    template_env = Environment(loader=FileSystemLoader(template_dir))
    template = template_env.get_template("individual_report.txt")

    context = {
        "session": session_doc,
        "trainee_id": trainee_id,
        "score": score_report,
    }

    rendered = template.render(context)

    # Excel export
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"individual_{session_id}_{trainee_id}.xlsx")
    print("Report is generated ::", out_path)

    wb = Workbook()
    ws = wb.active
    ws.title = "Report"

    ws["A1"] = "Individual Report"
    ws["A2"] = rendered

    # Add composite target image if exists
    composite_path = f"{session_id}_{trainee_id}_composite.png"
    if os.path.exists(composite_path):
        img = XLImage(composite_path)
        img.width, img.height = 400, 400
        ws.add_image(img, "A10")

    wb.save(out_path)
    return out_path
