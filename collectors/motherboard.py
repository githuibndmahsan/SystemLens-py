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

def get_motherboard_info():
    os_name = platform.system()

    if os_name == "Darwin":
        details = run_cmd("system_profiler SPHardwareDataType")
        bios = run_cmd("system_profiler SPiBridgeDataType 2>/dev/null")
    elif os_name == "Windows":
        details = run_cmd('powershell -NoProfile -Command "Get-CimInstance Win32_BaseBoard | Select Manufacturer,Product,SerialNumber,Version | ConvertTo-Json"')
        bios = run_cmd('powershell -NoProfile -Command "Get-CimInstance Win32_BIOS | Select Manufacturer,SMBIOSBIOSVersion,ReleaseDate,SerialNumber | ConvertTo-Json"')
    elif os_name == "Linux":
        details = run_cmd("dmidecode -t baseboard 2>/dev/null")
        bios = run_cmd("dmidecode -t bios 2>/dev/null")
    else:
        details = "Not Available"
        bios = "Not Available"

    return {
        "motherboard_details": details,
        "bios_uefi_details": bios,
        "source": "OS motherboard/firmware detection",
        "confidence": "Medium",
        "limitation": "Motherboard repair, replacement, soldering, or liquid-damage history cannot be confirmed by software."
    }
