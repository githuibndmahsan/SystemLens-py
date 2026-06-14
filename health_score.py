def calculate_health_score(scan):
    score = 100
    issues = []
    status = "Good"

    storage = scan.get("storage", {})
    smart = str(storage.get("smart_status", "")).lower()

    if "verified" in smart or "ok" in smart or "healthy" in smart:
        pass
    elif smart and smart != "not available":
        score -= 25
        issues.append("Storage SMART status may need attention.")
    else:
        score -= 10
        issues.append("Storage SMART status is not available.")

    ram = scan.get("ram", {})
    ram_usage = ram.get("ram_usage_percent")

    if isinstance(ram_usage, (int, float)):
        if ram_usage > 85:
            score -= 20
            issues.append("RAM usage is very high.")
        elif ram_usage > 70:
            score -= 10
            issues.append("RAM usage is moderately high.")

    cpu = scan.get("cpu", {})
    cpu_usage = cpu.get("cpu_usage_percent")

    if isinstance(cpu_usage, (int, float)):
        if cpu_usage > 90:
            score -= 20
            issues.append("CPU usage is very high during scan.")
        elif cpu_usage > 75:
            score -= 10
            issues.append("CPU usage is moderately high during scan.")

    battery = scan.get("battery", {})
    battery_percent = battery.get("battery_percent")

    if battery_percent == "Not Available":
        issues.append("Battery data is not available or device has no battery.")

    score = max(0, min(100, score))

    if score >= 85:
        status = "Good"
    elif score >= 65:
        status = "Moderate"
    else:
        status = "Needs Attention"

    return {
        "overall_score": score,
        "status": status,
        "issues": issues if issues else ["No major issue detected from available data."],
        "accuracy_note": "Score is calculated only from available detected data. Missing data is not guessed."
    }
