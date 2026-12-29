import logging
import os
from pathlib import Path
import sys

RESOURCE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
APP_DATA_DIR = os.path.join(os.getenv('LOCALAPPDATA'), "WiFi_IP_Switcher")
CONFIG_FILE = os.path.join(APP_DATA_DIR, "wifi_ip_config.json")
LOG_FILE = os.path.join(APP_DATA_DIR, "wifi_ip_switcher.log")
STATIC_DIR = RESOURCE_DIR / "static"
TEMPLATE_DIR = RESOURCE_DIR / "templates"
ICON_PATH = STATIC_DIR / "images" / "wifi_ip_switcher.ico"

TASK_NAME = "WiFiIPSwitcherStartupTask"
CHECK_INTERVAL = 5
BROWSER_DELAY = 2
HOST = "127.0.0.1"
PORTS = range(5000, 5011)


def configure_logging() -> None:
    if not os.path.exists(APP_DATA_DIR):
        try:
            os.makedirs(APP_DATA_DIR)
        except OSError as e:
            print(f"ERROR: Could not create app data directory {APP_DATA_DIR}: {e}")
            sys.exit(1)

    logging.basicConfig(
        filename=LOG_FILE,
        level=logging.INFO,
        format='%(asctime)s - %(message)s',
        encoding='utf-8'
    )
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
    logging.getLogger().addHandler(console_handler)
