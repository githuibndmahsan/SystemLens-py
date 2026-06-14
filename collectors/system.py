import platform
import socket
import subprocess

def run_cmd(cmd):
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=20)
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
        return "Not Available"
    except Exception:
        return "Not Available"

def get_system_info():
    os_name = platform.system()

    if os_name == "Darwin":
        manufacturer = "Apple"
        model = run_cmd("system_profiler SPHardwareDataType | awk -F': ' '/Model Name/ {print $2; exit}'")
        model_identifier = run_cmd("system_profiler SPHardwareDataType | awk -F': ' '/Model Identifier/ {print $2; exit}'")
        serial = run_cmd("system_profiler SPHardwareDataType | awk -F': ' '/Serial Number/ {print $2; exit}'")
        os_version = run_cmd("sw_vers -productVersion")
        os_build = run_cmd("sw_vers -buildVersion")
    elif os_name == "Windows":
        manufacturer = run_cmd('powershell -NoProfile -Command "(Get-CimInstance Win32_ComputerSystem).Manufacturer"')
        model = run_cmd('powershell -NoProfile -Command "(Get-CimInstance Win32_ComputerSystem).Model"')
        model_identifier = "Not Available"
        serial = run_cmd('powershell -NoProfile -Command "(Get-CimInstance Win32_BIOS).SerialNumber"')
        os_version = platform.version()
        os_build = platform.release()
    elif os_name == "Linux":
        manufacturer = run_cmd("cat /sys/class/dmi/id/sys_vendor 2>/dev/null")
        model = run_cmd("cat /sys/class/dmi/id/product_name 2>/dev/null")
        model_identifier = run_cmd("cat /sys/class/dmi/id/product_version 2>/dev/null")
        serial = run_cmd("cat /sys/class/dmi/id/product_serial 2>/dev/null")
        os_version = run_cmd("cat /etc/os-release 2>/dev/null | grep PRETTY_NAME | cut -d= -f2 | tr -d '\"'")
        os_build = platform.release()
    else:
        manufacturer = "Not Available"
        model = "Not Available"
        model_identifier = "Not Available"
        serial = "Not Available"
        os_version = platform.version()
        os_build = platform.release()

    return {
        "device_name": socket.gethostname() or "Not Available",
        "manufacturer": manufacturer or "Not Available",
        "model": model or "Not Available",
        "model_identifier": model_identifier or "Not Available",
        "serial_number": serial or "Not Available",
        "operating_system": os_name or "Not Available",
        "os_version": os_version or "Not Available",
        "os_build": os_build or "Not Available",
        "architecture": platform.machine() or "Not Available",
        "source": "Live OS Detection"
    }
