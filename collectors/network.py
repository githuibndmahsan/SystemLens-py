import psutil
import platform
import subprocess
import socket


def run_cmd(cmd):
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=25
        )
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
        return "Not Available"
    except Exception:
        return "Not Available"


def family_name(family):
    family_str = str(family)

    if family == socket.AF_INET:
        return "IPv4"

    if family == socket.AF_INET6:
        return "IPv6"

    if "AF_LINK" in family_str or "AF_PACKET" in family_str or family_str == "18":
        return "MAC"

    return family_str


def is_ignored_interface(interface_name):
    ignored_prefixes = (
        "lo",
        "awdl",
        "llw",
        "utun",
        "bridge",
        "ap",
        "gif",
        "stf"
    )

    return interface_name.startswith(ignored_prefixes)


def get_network_info():
    raw_interfaces = []
    clean_interfaces = []

    primary_network = {
        "interface": "Not Available",
        "ipv4_address": "Not Available",
        "mac_address": "Not Available",
        "status": "Not Available"
    }

    stats = psutil.net_if_stats()
    addrs = psutil.net_if_addrs()

    for interface_name, interface_addrs in addrs.items():
        is_up = stats.get(interface_name).isup if interface_name in stats else False

        raw_item = {
            "interface": interface_name,
            "status": "Active" if is_up else "Inactive",
            "addresses": []
        }

        ipv4_address = None
        ipv6_address = None
        mac_address = None

        for addr in interface_addrs:
            addr_family = family_name(addr.family)

            raw_item["addresses"].append({
                "family": addr_family,
                "address": addr.address
            })

            if addr_family == "IPv4":
                ipv4_address = addr.address
            elif addr_family == "IPv6":
                ipv6_address = addr.address
            elif addr_family == "MAC":
                mac_address = addr.address

        raw_interfaces.append(raw_item)

        if not is_ignored_interface(interface_name):
            clean_item = {
                "interface": interface_name,
                "status": "Active" if is_up else "Inactive",
                "ipv4_address": ipv4_address or "Not Available",
                "ipv6_address": ipv6_address or "Not Available",
                "mac_address": mac_address or "Not Available"
            }

            clean_interfaces.append(clean_item)

            if (
                primary_network["interface"] == "Not Available"
                and is_up
                and ipv4_address
                and not ipv4_address.startswith("127.")
            ):
                primary_network = {
                    "interface": interface_name,
                    "ipv4_address": ipv4_address,
                    "mac_address": mac_address or "Not Available",
                    "status": "Active"
                }

    os_name = platform.system()

    if os_name == "Darwin":
        deep_network_details = run_cmd("system_profiler SPNetworkDataType")
        wifi_details = run_cmd("networksetup -listallhardwareports")

    elif os_name == "Windows":
        deep_network_details = run_cmd(
            'powershell -NoProfile -Command "Get-CimInstance Win32_NetworkAdapter | Select Name,Manufacturer,MACAddress,AdapterType,NetEnabled | ConvertTo-Json"'
        )
        wifi_details = run_cmd(
            'powershell -NoProfile -Command "netsh wlan show interfaces"'
        )

    elif os_name == "Linux":
        deep_network_details = run_cmd("lshw -class network 2>/dev/null")
        wifi_details = run_cmd("iw dev 2>/dev/null")

    else:
        deep_network_details = "Not Available"
        wifi_details = "Not Available"

    return {
        "primary_network": primary_network,
        "clean_network_interfaces": clean_interfaces if clean_interfaces else "Not Available",
        "wifi_details": wifi_details or "Not Available",
        "advanced_network_interfaces": raw_interfaces if raw_interfaces else "Not Available",
        "deep_network_details": deep_network_details or "Not Available",
        "source": "psutil + OS network detection",
        "confidence": "High",
        "note": "Primary network shows the active useful interface. Loopback, tunnel, bridge, and Apple internal interfaces are kept only under advanced evidence.",
        "limitation": "Some Wi-Fi chipset, driver, and adapter details may require administrator permission or vendor support."
    }
