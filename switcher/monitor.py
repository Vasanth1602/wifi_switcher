import logging
import time
from typing import Optional

from .network import (
    NetworkReadError, get_connected_ssid, get_current_ip, get_wifi_interface_name,
    is_dhcp_enabled, set_dhcp_ip, set_static_ip,
)
from .profiles import load_or_create_config
from .settings import CHECK_INTERVAL


def _configure_connection(interface: str, ssid: str) -> None:
    """Check the current mode before changing a confirmed connection."""
    config = load_or_create_config()
    if ssid in config:
        profile = config[ssid]
        if get_current_ip(interface) != profile["ip"]:
            logging.info(f"[MONITOR] Applying static IP for SSID '{ssid}'.")
            set_static_ip(
                interface,
                profile["ip"],
                profile["subnet"],
                profile["gateway"],
                profile["preferred_dns"],
                profile["alternate_dns"]
            )
        else:
            logging.info(f"[MONITOR] Static IP already correct for '{ssid}'.")
        return

    dhcp = is_dhcp_enabled(interface)
    if dhcp is None:
        raise NetworkReadError("Unable to confirm DHCP status")
    if dhcp is False:
        logging.info(f"[MONITOR] SSID '{ssid}' not in config. Reverting to DHCP.")
        set_dhcp_ip(interface)
    else:
        logging.info(f"[MONITOR] SSID '{ssid}' not in config. Already on DHCP.")


def monitor_ssid_loop(interface_name: Optional[str]) -> None:
    """Poll the adapter and apply a profile when the SSID changes."""
    last_ssid = None
    logging.info("[MONITOR] SSID monitoring started.")

    while True:
        try:
            if interface_name is None:
                interface_name = get_wifi_interface_name()
                if interface_name is None:
                    logging.info(
                        "[MONITOR] Wi-Fi adapter not ready yet. "
                        f"Retrying in {CHECK_INTERVAL}s..."
                    )
                    time.sleep(CHECK_INTERVAL)
                    continue
                logging.info(f"[MONITOR] Interface resolved: '{interface_name}'")

            ssid = get_connected_ssid(interface_name)
            if ssid != last_ssid:
                logging.info(f"[MONITOR] SSID changed: '{last_ssid}' → '{ssid}'")
                # A disconnect or an incomplete adapter read needs a fresh check.
                last_ssid = None
                if ssid:
                    _configure_connection(interface_name, ssid)
                    last_ssid = ssid

        except NetworkReadError as error:
            logging.warning(f"[MONITOR] {error}. Keeping settings and polling again.")
        except Exception as e:
            logging.error(f"[MONITOR] Exception: {e}", exc_info=True)

        time.sleep(CHECK_INTERVAL)
