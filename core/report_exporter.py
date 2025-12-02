import os
from jinja2 import Environment, FileSystemLoader
from openpyxl import Workbook
from bs4 import BeautifulSoup


def export_leaderboard_to_excel(session_id: str, leaderboard: list, template_dir="templates",
                                template_name="leaderboard_template.html", output_path="leaderboard.xlsx") -> str:
    """
    Export leaderboard to Excel using Jinja2 template.

    Steps:
    - Render leaderboard data into HTML table using Jinja2.
    - Parse HTML table into Excel using openpyxl.
    """
    # Render HTML
    env = Environment(loader=FileSystemLoader(template_dir))
    template = env.get_template(template_name)
    
    print("Session for Jinja ::", session_id)
    html_content = template.render(session_id=session_id, leaderboard=leaderboard)

    # Parse HTML with BeautifulSoup
    soup = BeautifulSoup(html_content, "html.parser")
    table = soup.find("table")

    # Create Excel workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Leaderboard"

    # Write headers
    headers = [th.get_text(strip=True) for th in table.find("tr").find_all("th")]
    ws.append(headers)

    # Write rows
    for tr in table.find_all("tr")[1:]:  # skip header row
        cells = [td.get_text(strip=True) for td in tr.find_all("td")]
        if cells:
            ws.append(cells)

    wb.save(output_path)
    return output_path
