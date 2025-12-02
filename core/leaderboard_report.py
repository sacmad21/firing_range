import os
import matplotlib.pyplot as plt
from jinja2 import Environment, FileSystemLoader
from openpyxl import Workbook
from weasyprint import HTML
from core.firing_logic import compute_session_leaderboard, compute_score
from core.database import get_db
from core import database
import mongomock

def _plot_accuracy_distribution(leaderboard, out_dir):
    print("PLOT accuracy distribution ")
    values = [e["accuracy"] for e in leaderboard if e["accuracy"] is not None]
    path = os.path.join(out_dir, "accuracy_dist.png")
    if values:
        plt.figure()
        plt.hist(values, bins=10, color="skyblue", edgecolor="black")
        plt.title("Accuracy Distribution")
        plt.xlabel("Accuracy (distance from center)")
        plt.ylabel("Count")
        plt.savefig(path)
        plt.close()
    return path if values else None



def _plot_grouping_distribution(leaderboard, out_dir):
    values = [e["grouping"] for e in leaderboard if e["grouping"] is not None]
    path = os.path.join(out_dir, "grouping_dist.png")
    if values:
        plt.figure()
        plt.hist(values, bins=10, color="lightgreen", edgecolor="black")
        plt.title("Grouping Distribution")
        plt.xlabel("Grouping")
        plt.ylabel("Count")
        plt.savefig(path)
        plt.close()
    return path if values else None



def _plot_classification_pie(leaderboard, out_dir):
    labels = ["Excellent", "Good", "Average", "Poor"]
    counts = {label: 0 for label in labels}
    for e in leaderboard:
        if e["classification"] in counts:
            counts[e["classification"]] += 1
    path = os.path.join(out_dir, "classification_pie.png")
    if sum(counts.values()) > 0:
        plt.figure()
        plt.pie(counts.values(), labels=counts.keys(), autopct="%1.1f%%")
        plt.title("Classification Breakdown")
        plt.savefig(path)
        plt.close()
    return path


def _plot_top5_accuracy(leaderboard, out_dir):
    sorted_lb = sorted([e for e in leaderboard if e["accuracy"] is not None], key=lambda x: x["accuracy"])[:5]
    if not sorted_lb:
        return None
    names = [e["trainee_id"] for e in sorted_lb]
    values = [e["accuracy"] for e in sorted_lb]
    path = os.path.join(out_dir, "top5_accuracy.png")
    plt.figure()
    plt.bar(names, values, color="orange")
    plt.title("Top 5 Accuracy (Lower is Better)")
    plt.ylabel("Accuracy")
    plt.savefig(path)
    plt.close()
    return path




def generate_leaderboard_report_pdf2(session_id: str,
                                    template_dir="templates", out_dir="reports") -> str:
    """
    Generate a leaderboard PDF report for a session:
    - Inputs
    - Leaderboard table with per-exposure scoring
    """
    db = get_db()
    sessions = db["sessions"]

    session_doc = sessions.find_one({"session_id": session_id})
    if not session_doc:
        raise ValueError(f"Session not found: {session_id}")

    leaderboard = compute_session_leaderboard(session_id)
    for entry in leaderboard:
        entry["per_exposure"] = compute_score(entry["trainee_id"], session_id)["per_exposure"]

    env = Environment(loader=FileSystemLoader(template_dir))
    template = env.get_template("leaderboard_report.html")

    context = {
        "session": session_doc,
        "leaderboard": leaderboard
    }

    html_out = template.render(context)

    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"leaderboard_{session_id}.pdf")

    HTML(string=html_out, base_url=".").write_pdf(out_path)
    return out_path




def generate_leaderboard_report2(session_id: str, template_dir="templates", out_dir="reports") -> str:
    """
    Generate a leaderboard report for a session.
    Includes all trainees, their inputs, per-round scores, and final ranking.

    Args:
        session_id: str
        template_dir: dir with Jinja templates
        out_dir: report output directory

    Returns:
        str: path of generated Excel
    """
    db = get_db()
    sessions = db["sessions"]

    session_doc = sessions.find_one({"session_id": session_id})
    if not session_doc:
        raise ValueError(f"Session not found: {session_id}")

    leaderboard = compute_session_leaderboard(session_id)

    # Add per-exposure details
    for entry in leaderboard:
        entry["per_exposure"] = compute_score(entry["trainee_id"], session_id)["per_exposure"]

    template_env = Environment(loader=FileSystemLoader(template_dir))
    template = template_env.get_template("leaderboard_report.txt")

    context = {
        "session": session_doc,
        "leaderboard": leaderboard
    }

    rendered = template.render(context)

    # Excel export
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"leaderboard_{session_id}.xlsx")
    wb = Workbook()
    ws = wb.active
    ws.title = "Leaderboard"

    ws["A1"] = "Leaderboard Report"
    ws["A2"] = rendered

    # Write table
    row = 5
    ws.append(["Rank", "Trainee ID", "Accuracy", "Grouping", "Classification"])
    for e in leaderboard:
        ws.append([e["rank"], e["trainee_id"], e["accuracy"], e["grouping"], e["classification"]])
        row += 1

    wb.save(out_path)
    return out_path





def generate_leaderboard_report_pdf(session_id: str,
                                    template_dir="templates", out_dir="reports") -> str:
    """
    Generate a leaderboard PDF report for a session with dashboard graphs.
    """
    db = get_db()
    sessions = db["sessions"]

    session_doc = sessions.find_one({"session_id": session_id})
    if not session_doc:
        raise ValueError(f"Session not found: {session_id}")

    leaderboard = compute_session_leaderboard(session_id)
    for entry in leaderboard:
        entry["per_exposure"] = compute_score(entry["trainee_id"], session_id)["per_exposure"]

    os.makedirs(out_dir, exist_ok=True)

    # Generate graphs
    accuracy_path = _plot_accuracy_distribution(leaderboard, out_dir)
    grouping_path = _plot_grouping_distribution(leaderboard, out_dir)
    class_path = _plot_classification_pie(leaderboard, out_dir)
    top5_path = _plot_top5_accuracy(leaderboard, out_dir)

    print(accuracy_path, "\n", grouping_path , "\n" , class_path , "\n", top5_path)

    env = Environment(loader=FileSystemLoader(template_dir))
    template = env.get_template("leaderboard_report2.html")

    context = {
        "session": session_doc,
        "leaderboard": leaderboard,
        "accuracy_chart": accuracy_path,
        "grouping_chart": grouping_path,
        "classification_chart": class_path,
        "top5_chart": top5_path
    }

    html_out = template.render(context)

    out_path = os.path.join(out_dir, f"leaderboard_{session_id}.pdf")
    HTML(string=html_out, base_url=".").write_pdf(out_path)
    return out_path



if __name__ == "__main__":

    database._client = mongomock.MongoClient()

    db = database.get_db()

    # Insert dummy session + hits
    db["sessions"].insert_one({
        "sessionMeta": {"session_id": "S2000", "created_at": "2025-09-30T12:00:00Z"},
        "exercise": "Custom",
        "weapon": "INSAS Rifle",
        "range_m": 100,
        "practice": {"name": "Grouping", "type": "Grouping"},
        "environment": {"time_of_day": "Day", "only_static_target": True, "terrain": 1},
        "target": {"type": "Fig11 Line"},
        "timings": {"time_sec": 10, "exposures": 2, "uptime_sec": 5, "downtime_sec": 5},
        "trainees": [{"lane": 1, "trainee_id": "T001"}]
    })
    db["hits"].insert_many([
        {"session_id": "S2000", "trainee_id": "T001", "method": "manual", "exposure_no": 1,
         "hits": [{"cx_norm": 0.5, "cy_norm": 0.5}]},
        {"session_id": "S2000", "trainee_id": "T001", "method": "manual", "exposure_no": 2,
         "hits": [{"cx_norm": 0.6, "cy_norm": 0.55}]},
    ])

    tmpdir = "./tmp/reports"
    # Generate individual report
    pdf1 = generate_individual_report_pdf("S2000", "T001", out_dir=str(tmpdir))