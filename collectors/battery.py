import psutil
import platform
import subprocess

def run_cmd(cmd):
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=25)
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
        return "Not Available"
    except Exception:
        return "Not Available"

def get_battery_info():
    battery = psutil.sensors_battery()
    os_name = platform.system()

    if battery:
        basic = {
            "battery_percent": battery.percent,
            "charging": battery.power_plugged,
            "seconds_left": battery.secsleft
        }
    else:
        basic = {
            "battery_percent": "Not Available",
            "charging": "Not Available",
            "seconds_left": "Not Available"
        }

    if os_name == "Darwin":
        health = run_cmd("system_profiler SPPowerDataType")
    elif os_name == "Windows":
        health = run_cmd('powershell -NoProfile -Command "Get-CimInstance Win32_Battery | ConvertTo-Json"')
    elif os_name == "Linux":
        health = run_cmd("upower -e 2>/dev/null | grep BAT | head -n1 | xargs -I{} upower -i {} 2>/dev/null")
    else:
        health = "Not Available"

    return {
        **basic,
        "battery_health_details": health or "Not Available",
        "source": "psutil + OS battery command",
        "limitation": "Battery health depends on what the device exposes."
    }
