import logging
import time
from typing import Optional

from .network import (
    get_connected_ssid, get_current_ip, get_wifi_interface_name,
    is_dhcp_enabled, set_dhcp_ip, set_static_ip,
)
from .profiles import load_or_create_config
from .settings import CHECK_INTERVAL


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

            ssid = get_connected_ssid()
            config = load_or_create_config()

            if ssid != last_ssid:
                logging.info(
                    f"[MONITOR] SSID changed: '{last_ssid}' → '{ssid}'"
                )
                last_ssid = ssid

                if ssid and ssid in config:
                    ip_config = config[ssid]
                    current_ip = get_current_ip(interface_name)
                    if current_ip != ip_config["ip"]:
                        logging.info(
                            f"[MONITOR] Applying static IP for SSID '{ssid}'."
                        )
                        set_static_ip(
                            interface_name,
                            ip_config["ip"],
                            ip_config["subnet"],
                            ip_config["gateway"],
                            ip_config["preferred_dns"],
                            ip_config["alternate_dns"]
                        )
                    else:
                        logging.info(
                            f"[MONITOR] Static IP already correct for '{ssid}'."
                        )
                else:
                    if not is_dhcp_enabled(interface_name):
                        logging.info(
                            f"[MONITOR] SSID '{ssid}' not in config. "
                            f"Reverting to DHCP."
                        )
                        set_dhcp_ip(interface_name)
                    else:
                        logging.info(
                            f"[MONITOR] SSID '{ssid}' not in config. "
                            f"Already on DHCP, no action needed."
                        )

            time.sleep(CHECK_INTERVAL)

        except Exception as e:
            logging.error(f"[MONITOR] Exception: {e}", exc_info=True)
            time.sleep(CHECK_INTERVAL)
