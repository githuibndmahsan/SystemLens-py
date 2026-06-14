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

def gb(value):
    return round(value / (1024 ** 3), 2)

def get_storage_info():
    os_name = platform.system()
    partitions = []
    main_summary = "Not Available"

    for part in psutil.disk_partitions(all=False):
        try:
            usage = psutil.disk_usage(part.mountpoint)

            item = {
                "device": part.device,
                "mountpoint": part.mountpoint,
                "filesystem": part.fstype,
                "total_gb": gb(usage.total),
                "used_gb": gb(usage.used),
                "free_gb": gb(usage.free),
                "usage_percent": usage.percent
            }

            partitions.append(item)

            if part.mountpoint == "/System/Volumes/Data":
                main_summary = {
                    "primary_volume": "/System/Volumes/Data",
                    "total_storage_gb": gb(usage.total),
                    "used_storage_gb": gb(usage.used),
                    "free_storage_gb": gb(usage.free),
                    "usage_percent": usage.percent
                }

            elif part.mountpoint == "/" and main_summary == "Not Available":
                main_summary = {
                    "primary_volume": "/",
                    "total_storage_gb": gb(usage.total),
                    "used_storage_gb": gb(usage.used),
                    "free_storage_gb": gb(usage.free),
                    "usage_percent": usage.percent
                }

        except Exception:
            pass

    if os_name == "Darwin":
        deep = run_cmd("system_profiler SPStorageDataType")
        smart = run_cmd("diskutil info / | grep -i SMART")
        physical_disk = run_cmd("diskutil list physical")
    elif os_name == "Windows":
        deep = run_cmd('powershell -NoProfile -Command "Get-CimInstance Win32_DiskDrive | Select Model,SerialNumber,Size,MediaType,InterfaceType | ConvertTo-Json"')
        smart = run_cmd('powershell -NoProfile -Command "Get-CimInstance -Namespace root/wmi -Class MSStorageDriver_FailurePredictStatus | ConvertTo-Json"')
        physical_disk = deep
    elif os_name == "Linux":
        deep = run_cmd("lsblk -o NAME,MODEL,SERIAL,SIZE,TYPE,ROTA,TRAN")
        smart = run_cmd("smartctl --scan 2>/dev/null")
        physical_disk = deep
    else:
        deep = "Not Available"
        smart = "Not Available"
        physical_disk = "Not Available"

    return {
        "main_storage_summary": main_summary,
        "smart_status": smart or "Not Available",
        "physical_disk_details": physical_disk or "Not Available",
        "advanced_partitions": partitions if partitions else "Not Available",
        "deep_storage_details": deep or "Not Available",
        "source": "psutil + OS storage commands",
        "note": "On macOS, multiple APFS system volumes are normal. Main user data is usually /System/Volumes/Data.",
        "limitation": "SMART health may require administrator permission or smartctl support."
    }
