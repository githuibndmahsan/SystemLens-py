from flask import Flask, render_template, jsonify
from collectors import (
    get_system_info,
    get_cpu_info,
    get_ram_info,
    get_storage_info,
    get_battery_info,
    get_gpu_info,
    get_network_info,
    get_motherboard_info
)
from database.db import init_db, save_scan, get_latest_scan
from reports.json_report import export_json
from reports.pdf_report import export_pdf
from health_score import calculate_health_score

app = Flask(__name__)
init_db()

def collect_all_specs():
    data = {
        "system": get_system_info(),
        "cpu": get_cpu_info(),
        "ram": get_ram_info(),
        "storage": get_storage_info(),
        "battery": get_battery_info(),
        "gpu_display": get_gpu_info(),
        "network": get_network_info(),
        "motherboard_bios": get_motherboard_info(),
        "accuracy_rule": {
            "rule": "No fake, mock, guessed, or hallucinated data is shown.",
            "missing_data": "Unavailable values are displayed as Not Available.",
            "trust_policy": "Each section should show source, confidence, and limitations where applicable."
        }
    }

    data["health_score"] = calculate_health_score(data)
    return data

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/scan")
def scan():
    data = collect_all_specs()
    save_scan(data)
    return jsonify(data)

@app.route("/api/latest")
def latest():
    data = get_latest_scan()
    if not data:
        return jsonify({"message": "No scan available. Run a new scan first."})
    return jsonify(data)

@app.route("/api/export/json")
def export_json_route():
    data = get_latest_scan()
    if not data:
        return jsonify({"error": "No scan available"})
    path = export_json(data)
    return jsonify({"exported": path})

@app.route("/api/export/pdf")
def export_pdf_route():
    data = get_latest_scan()
    if not data:
        return jsonify({"error": "No scan available"})
    path = export_pdf(data)
    return jsonify({"exported": path})

if __name__ == "__main__":
    print("Starting SystemLens-j14 at http://127.0.0.1:5050")
    app.run(host="127.0.0.1", port=5050, debug=False, use_reloader=False)
