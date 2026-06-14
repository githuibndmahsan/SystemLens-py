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

def get_gpu_info():
    os_name = platform.system()

    if os_name == "Darwin":
        details = run_cmd("system_profiler SPDisplaysDataType")
    elif os_name == "Windows":
        details = run_cmd('powershell -NoProfile -Command "Get-CimInstance Win32_VideoController | Select Name,AdapterRAM,DriverVersion,VideoProcessor | ConvertTo-Json"')
    elif os_name == "Linux":
        details = run_cmd("lspci | grep -i 'vga\\|3d\\|display'")
    else:
        details = "Not Available"

    return {
        "graphics_details": details,
        "source": "OS graphics/display detection",
        "confidence": "Medium",
        "limitation": "Exact VRAM, display panel originality, and repair history may not be exposed by the operating system."
    }
