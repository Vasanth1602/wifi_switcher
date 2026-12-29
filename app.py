"""Launch the Windows Wi-Fi IP Switcher."""
import idlelib.tree  # Keep the existing PyInstaller bundle dependency.
import logging
import os
import threading
import time

from switcher.monitor import monitor_ssid_loop
from switcher.network import get_wifi_interface_name
from switcher.profiles import load_or_create_config
from switcher.settings import BROWSER_DELAY, CONFIG_FILE, configure_logging
from switcher.startup import ensure_startup_task
from switcher.tray import start_tray_icon
from switcher.web import open_browser, start_flask_app


def main() -> None:
    configure_logging()
    logging.info("=== Wi-Fi Auto IP Switcher Started ===")
    ensure_startup_task()

    interface_name = get_wifi_interface_name()
    if interface_name:
        logging.info(f"[MAIN] Using Wi-Fi interface: '{interface_name}'")
    else:
        logging.warning(
            "[MAIN] Wi-Fi adapter not ready at startup. "
            "Monitor thread will retry interface detection automatically."
        )

    flask_thread = threading.Thread(
        target=start_flask_app,
        name="FlaskThread",
        daemon=False
    )
    flask_thread.start()
    logging.info("[MAIN] Flask thread started.")

    monitor_thread = threading.Thread(
        target=monitor_ssid_loop,
        args=(interface_name,),
        name="MonitorThread",
        daemon=False
    )
    monitor_thread.start()
    logging.info("[MAIN] Monitor thread started.")

    tray_thread = threading.Thread(
        target=start_tray_icon,
        args=(open_browser,),
        name="TrayThread",
        daemon=False
    )
    tray_thread.start()
    logging.info("[MAIN] Tray thread started.")

    time.sleep(BROWSER_DELAY)
    if not os.path.exists(CONFIG_FILE) or load_or_create_config() == {}:
        logging.info("[MAIN] No config found. Opening browser for initial setup.")
        open_browser()
    else:
        logging.info("[MAIN] Config found. Running silently in background.")

    try:
        tray_thread.join()
        monitor_thread.join()
        flask_thread.join()
    except KeyboardInterrupt:
        logging.info("[MAIN] KeyboardInterrupt received.")
    except Exception as e:
        logging.critical(f"[MAIN] Unexpected error: {e}", exc_info=True)
    finally:
        logging.info("=== Wi-Fi Auto IP Switcher Exiting ===")


if __name__ == "__main__":
    main()
