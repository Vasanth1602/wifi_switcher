import logging
import subprocess
from typing import Optional


def run_netsh_command(command_args: list[str]) -> Optional[str]:
    """Run netsh without a console window and return stdout on success."""
    try:
        result = subprocess.run(
            command_args,
            capture_output=True,
            text=True,
            check=True,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        return result.stdout
    except subprocess.CalledProcessError as e:
        logging.error(
            f"Netsh failed: '{' '.join(e.cmd)}' — {e.stderr.strip()}",
            exc_info=True
        )
        return None
    except Exception as e:
        logging.error(f"Unexpected error running netsh: {e}", exc_info=True)
        return None


def get_wifi_interface_name() -> Optional[str]:
    """Return the adapter name, or None while Windows is initializing."""
    logging.info("[INTERFACE] Detecting Wi-Fi interface name...")
    output = run_netsh_command(["netsh", "wlan", "show", "interfaces"])
    if output:
        for line in output.splitlines():
            stripped = line.strip()
            if stripped.startswith("Name") and ":" in stripped:
                name = stripped.split(":", 1)[1].strip()
                if name:
                    logging.info(f"[INTERFACE] Detected: '{name}'")
                    return name

    logging.warning(
        "[INTERFACE] Could not detect Wi-Fi interface name from netsh output. "
        "Returning None — monitor will retry automatically."
    )
    return None


def get_connected_ssid() -> Optional[str]:
    """Returns the SSID of the currently connected Wi-Fi network, or None."""
    output = run_netsh_command(["netsh", "wlan", "show", "interfaces"])
    if output:
        for line in output.splitlines():
            stripped = line.strip()
            if stripped.startswith("SSID") and "BSSID" not in stripped:
                return stripped.split(":", 1)[1].strip().strip('"')
    return None


def get_current_ip(interface: str) -> Optional[str]:
    """Returns the current IP address of the interface, or None."""
    output = run_netsh_command(
        ["netsh", "interface", "ip", "show", "config", f"name={interface}"]
    )
    if output:
        for line in output.splitlines():
            if "IP Address" in line:
                return line.split(":", 1)[1].strip()
    return None


def is_dhcp_enabled(interface: str) -> bool:
    """Read the DHCP Enabled field from the adapter configuration."""
    output = run_netsh_command(
        ["netsh", "interface", "ip", "show", "config", f"name={interface}"]
    )
    if output:
        for line in output.splitlines():
            if "DHCP Enabled" in line:
                return "Yes" in line
    return False


def set_static_ip(
    interface: str,
    ip: str,
    subnet: str,
    gateway: str,
    preferred_dns: str,
    alternate_dns: str,
) -> None:
    """Applies a static IP configuration to the named network interface."""
    logging.info(f"[NETWORK] Setting static IP on '{interface}': {ip}")
    success = True

    if not run_netsh_command([
        "netsh", "interface", "ip", "set", "address",
        interface, "static", ip, subnet, gateway
    ]):
        success = False

    if success and not run_netsh_command([
        "netsh", "interface", "ip", "set", "dns",
        interface, "static", preferred_dns, "primary"
    ]):
        success = False

    if success and alternate_dns and not run_netsh_command([
        "netsh", "interface", "ip", "add", "dns",
        interface, alternate_dns, "index=2"
    ]):
        success = False

    if success:
        logging.info(f"[NETWORK] Static IP set successfully on '{interface}': {ip}")
    else:
        logging.error(f"[NETWORK] Failed to set static IP on '{interface}'.")


def set_dhcp_ip(interface: str) -> None:
    """Reverts the interface to automatic IP and DNS via DHCP."""
    logging.info(f"[NETWORK] Setting DHCP on '{interface}'...")
    success = True

    if not run_netsh_command([
        "netsh", "interface", "ip", "set", "address", interface, "dhcp"
    ]):
        success = False

    if success and not run_netsh_command([
        "netsh", "interface", "ip", "set", "dns", interface, "dhcp"
    ]):
        success = False

    if success:
        logging.info(f"[NETWORK] DHCP enabled successfully on '{interface}'.")
    else:
        logging.error(f"[NETWORK] Failed to enable DHCP on '{interface}'.")
