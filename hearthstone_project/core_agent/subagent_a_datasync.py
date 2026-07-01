"""
Subagent A: Data Retrieval Specialist
Connects to 'data/alumni_list.csv', reads active records (RSVP_Status is 'Yes' or 'Maybe'),
and extracts Name, Email, Location, Industry, and Special_Notes.
"""

import os
import csv
import json
from typing import List, Dict

def get_active_alumni(csv_path: str = "data/alumni_list.csv") -> List[Dict[str, str]]:
    """
    Reads the CSV and returns alumni who responded 'Yes' or 'Maybe'.
    """
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Alumni data CSV not found at: {csv_path}")

    active_alumni = []
    with open(csv_path, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rsvp = row.get("RSVP_Status", "").strip().lower()
            if rsvp in ("yes", "maybe"):
                active_alumni.append({
                    "Name": row.get("Name", "").strip(),
                    "Email": row.get("Email", "").strip(),
                    "Location": row.get("Location", "").strip(),
                    "Industry": row.get("Industry", "").strip(),
                    "RSVP_Status": row.get("RSVP_Status", "").strip(),
                    "Special_Notes": row.get("Special_Notes", "").strip()
                })
    return active_alumni

if __name__ == "__main__":
    # Test execution when running the file directly
    try:
        data_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
        csv_file = os.path.join(data_dir, "alumni_list.csv")
        results = get_active_alumni(csv_file)
        print(json.dumps(results, indent=2))
    except Exception as e:
        print(f"Error in Subagent A: {e}")
