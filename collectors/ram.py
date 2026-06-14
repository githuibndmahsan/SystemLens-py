import psutil
import platform
import subprocess

def run_cmd(cmd):
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=20)
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
        return "Not Available"
    except Exception:
        return "Not Available"

def gb(value):
    return round(value / (1024 ** 3), 2)

def get_ram_info():
    mem = psutil.virtual_memory()
    os_name = platform.system()

    if os_name == "Darwin":
        deep = run_cmd("system_profiler SPMemoryDataType")
    elif os_name == "Windows":
        deep = run_cmd('powershell -NoProfile -Command "Get-CimInstance Win32_PhysicalMemory | Select Manufacturer,PartNumber,SerialNumber,Capacity,Speed | ConvertTo-Json"')
    elif os_name == "Linux":
        deep = run_cmd("dmidecode -t memory 2>/dev/null")
    else:
        deep = "Not Available"

    return {
        "total_ram_gb": gb(mem.total),
        "available_ram_gb": gb(mem.available),
        "used_ram_gb": gb(mem.used),
        "ram_usage_percent": mem.percent,
        "deep_ram_details": deep or "Not Available",
        "source": "psutil + OS command"
    }
