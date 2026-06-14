import platform
import subprocess
import psutil

def run_cmd(cmd):
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=20)
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
        return "Not Available"
    except Exception:
        return "Not Available"

def get_cpu_info():
    os_name = platform.system()

    if os_name == "Darwin":
        cpu_name = run_cmd("sysctl -n machdep.cpu.brand_string")
        chip = run_cmd("system_profiler SPHardwareDataType | awk -F': ' '/Chip/ {print $2; exit}'")
    elif os_name == "Windows":
        cpu_name = run_cmd('powershell -NoProfile -Command "(Get-CimInstance Win32_Processor).Name"')
        chip = "Not Available"
    elif os_name == "Linux":
        cpu_name = run_cmd("lscpu | awk -F': ' '/Model name/ {print $2; exit}'")
        chip = "Not Available"
    else:
        cpu_name = platform.processor() or "Not Available"
        chip = "Not Available"

    freq = psutil.cpu_freq()

    return {
        "cpu_name": cpu_name or "Not Available",
        "chip": chip or "Not Available",
        "physical_cores": psutil.cpu_count(logical=False) or "Not Available",
        "logical_threads": psutil.cpu_count(logical=True) or "Not Available",
        "current_frequency_mhz": round(freq.current, 2) if freq else "Not Available",
        "max_frequency_mhz": round(freq.max, 2) if freq and freq.max else "Not Available",
        "cpu_usage_percent": psutil.cpu_percent(interval=1),
        "source": "psutil + OS command"
    }
