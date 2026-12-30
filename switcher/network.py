import logging
import subprocess
from ipaddress import IPv4Address
from typing import Optional


class NetworkReadError(RuntimeError):
    """The current adapter state could not be established safely."""


def run_netsh_command(command_args: list[str]) -> Optional[str]:
    """Return stdout (possibly empty) on exit code zero, or None on failure."""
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
        detail = (e.stderr or e.stdout or "").strip()
        logging.error(
            f"Netsh failed (exit {e.returncode}): '{' '.join(e.cmd)}' — {detail}",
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


def get_connected_ssid(interface: Optional[str] = None) -> Optional[str]:
    """Return the SSID, None for a disconnect, or raise on an uncertain reading."""
    output = run_netsh_command(["netsh", "wlan", "show", "interfaces"])
    fields: dict[str, str] = {}
    for line in (output or "").splitlines():
        key, _, value = line.partition(":")
        key, value = key.strip(), value.strip()
        if key == "Name":
            if fields:
                break  # Never combine the state and SSID of different adapters.
            if value and (interface is None or value == interface):
                fields[key] = value
        elif fields and key in ("State", "SSID"):
            if key in fields:
                raise NetworkReadError(f"Ambiguous Wi-Fi {key}")
            fields[key] = value

    state = fields.get("State", "").casefold()
    if state == "disconnected":
        return None
    ssid = fields.get("SSID", "").strip('"')
    if state == "connected" and ssid.strip():
        return ssid
    raise NetworkReadError("Unable to confirm Wi-Fi connection and SSID")


def _adapter_config(interface: str) -> dict[str, str]:
    """Extract exact IPv4 fields from a single adapter query."""
    output = run_netsh_command(
        ["netsh", "interface", "ip", "show", "config", f"name={interface}"]
    )
    fields: dict[str, str] = {}
    for line in (output or "").splitlines():
        key, _, value = line.partition(":")
        key = key.strip()
        if key == "DHCP Enabled" and key in fields:
            return {}  # Multiple status lines cannot identify one adapter's mode.
        if key in ("IP Address", "DHCP Enabled"):
            fields.setdefault(key, value.strip())
    return fields


def get_current_ip(interface: str) -> Optional[str]:
    """Distinguish a valid adapter with no address yet from a failed query."""
    fields = _adapter_config(interface)
    if "IP Address" in fields:
        try:
            return str(IPv4Address(fields["IP Address"]))
        except ValueError as error:
            raise NetworkReadError("Invalid adapter IPv4 address") from error
    if fields.get("DHCP Enabled", "").casefold() in ("yes", "no"):
        return None
    raise NetworkReadError("Unable to read adapter IPv4 configuration")


def is_dhcp_enabled(interface: str) -> Optional[bool]:
    """Return None if netsh did not explicitly report Yes or No."""
    value = _adapter_config(interface).get("DHCP Enabled", "").casefold()
    return {"yes": True, "no": False}.get(value)


def set_static_ip(
    interface: str,
    ip: str,
    subnet: str,
    gateway: str,
    preferred_dns: str,
    alternate_dns: str,
) -> bool:
    """Return True if all requested static address and DNS commands succeed."""
    logging.info(f"[NETWORK] Setting static IP on '{interface}': {ip}")

    if run_netsh_command([
        "netsh", "interface", "ip", "set", "address",
        interface, "static", ip, subnet, gateway
    ]) is None:
        logging.error(f"[NETWORK] Failed to set static IP on '{interface}'.")
        return False

    if run_netsh_command([
        "netsh", "interface", "ip", "set", "dns",
        interface, "static", preferred_dns, "primary"
    ]) is None:
        logging.error(f"[NETWORK] Failed to set preferred DNS on '{interface}'.")
        return False

    if alternate_dns and run_netsh_command([
        "netsh", "interface", "ip", "add", "dns",
        interface, alternate_dns, "index=2"
    ]) is None:
        logging.error(f"[NETWORK] Failed to add alternate DNS on '{interface}'.")
        return False

    logging.info(f"[NETWORK] Static IP set successfully on '{interface}': {ip}")
    return True


def set_dhcp_ip(interface: str) -> bool:
    """Return True if both automatic address and DNS commands succeed."""
    logging.info(f"[NETWORK] Setting DHCP on '{interface}'...")

    if run_netsh_command([
        "netsh", "interface", "ip", "set", "address", interface, "dhcp"
    ]) is None:
        logging.error(f"[NETWORK] Failed to enable DHCP on '{interface}'.")
        return False

    if run_netsh_command([
        "netsh", "interface", "ip", "set", "dns", interface, "dhcp"
    ]) is None:
        logging.error(f"[NETWORK] Failed to enable automatic DNS on '{interface}'.")
        return False

    logging.info(f"[NETWORK] DHCP enabled successfully on '{interface}'.")
    return True
