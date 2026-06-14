import json
import os
from datetime import datetime

EXPORT_JSON_DIR = "exports/json"

def export_json(scan_data):
    os.makedirs(EXPORT_JSON_DIR, exist_ok=True)
    filename = f"systemlens_scan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    path = os.path.join(EXPORT_JSON_DIR, filename)

    with open(path, "w", encoding="utf-8") as file:
        json.dump(scan_data, file, indent=4)

    return path
