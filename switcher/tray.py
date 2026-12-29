import logging
import os
import subprocess
from typing import Callable

from PIL import Image, ImageDraw
from pystray import Icon, Menu, MenuItem

from .settings import ICON_PATH, LOG_FILE


def start_tray_icon(open_browser: Callable[[], None]) -> None:
    """Run the Windows notification area menu."""
    logging.info("[TRAY] Initializing system tray icon...")

    icon_to_use = None
    try:
        if os.path.exists(ICON_PATH):
            icon_to_use = Image.open(ICON_PATH)
            logging.info(f"[TRAY] Icon loaded from {ICON_PATH}")
        else:
            raise FileNotFoundError(f"Icon not found at {ICON_PATH}")
    except Exception as e:
        logging.warning(f"[TRAY] Icon load failed ({e}). Using generated fallback.")
        icon_to_use = Image.new("RGB", (64, 64), (0, 102, 204))
        draw = ImageDraw.Draw(icon_to_use)
        draw.text((10, 20), "IP", fill="white")

    if icon_to_use is None:
        logging.critical("[TRAY] Could not create icon image. Exiting.")
        os._exit(1)


    def show_logs(icon_instance: Icon, item: MenuItem) -> None:
        """Opens the log file in Notepad."""
        logging.info("[TRAY] Opening log file.")
        try:
            subprocess.Popen(["notepad", LOG_FILE])
        except Exception as e:
            logging.error(f"[TRAY] Could not open Notepad: {e}", exc_info=True)

    def open_manage_page(icon_instance: Icon, item: MenuItem) -> None:
        open_browser()

    def on_quit(icon_instance: Icon, item: MenuItem) -> None:
        """Stops the tray icon and terminates the process."""
        logging.info("[TRAY] Quit requested. Shutting down.")
        try:
            icon_instance.stop()
        except Exception as e:
            logging.error(f"[TRAY] Error stopping icon: {e}", exc_info=True)
        finally:
            os._exit(0)

    menu = Menu(
        MenuItem("View Log", show_logs),
        MenuItem("Manage IP Profiles", open_manage_page),
        MenuItem("Quit", on_quit)
    )

    try:
        tray_icon = Icon("WiFiIPSwitcher", icon_to_use, "Wi-Fi IP Switcher", menu)
        logging.info("[TRAY] Tray icon running.")
        tray_icon.run()  # blocks this thread until icon.stop() is called
    except Exception as e:
        logging.critical(f"[TRAY] Fatal tray error: {e}", exc_info=True)
        os._exit(1)
