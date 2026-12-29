import ctypes
import getpass
import logging
import subprocess
import sys

from .settings import TASK_NAME


def is_admin() -> bool:
    """Returns True if the current process has Windows administrator privileges."""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception as e:
        logging.error(f"Error checking admin privileges: {e}", exc_info=True)
        return False


def create_scheduled_task() -> bool:
    """Register the current executable for elevated startup at login."""
    logging.info(f"[TASK] Creating Scheduled Task '{TASK_NAME}'...")
    try:
        exe_path = sys.executable
        current_user = getpass.getuser()

        command = [
            "schtasks", "/create",
            "/tn", TASK_NAME,
            "/tr", f'"{exe_path}"',
            "/sc", "ONLOGON",
            "/ru", current_user,
            "/rl", "HIGHEST",
            "/it",
            "/delay", "0000:00",
            "/f"
        ]

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=True,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        logging.info(f"[TASK] Scheduled Task '{TASK_NAME}' created for user '{current_user}'.")
        logging.debug(f"[TASK] schtasks output: {result.stdout.strip()}")
        return True

    except subprocess.CalledProcessError as e:
        logging.error(
            f"[TASK] Failed to create Scheduled Task: {e.stderr.strip()}",
            exc_info=True
        )
        return False
    except Exception as e:
        logging.error(f"[TASK] Unexpected error creating task: {e}", exc_info=True)
        return False


def is_scheduled_task_created() -> bool:
    """Returns True if the Scheduled Task already exists on this machine."""
    try:
        result = subprocess.run(
            ["schtasks", "/query", "/tn", TASK_NAME],
            capture_output=True,
            text=True,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        exists = result.returncode == 0
        logging.debug(f"[TASK] Task '{TASK_NAME}' exists: {exists}")
        return exists
    except Exception as e:
        logging.error(f"[TASK] Error checking task existence: {e}", exc_info=True)
        return False


def ensure_startup_task() -> None:
    if not is_scheduled_task_created():
        logging.info("[MAIN] Scheduled task not found — first run setup required.")
        if not is_admin():
            logging.warning("[MAIN] Not admin. Requesting elevation via UAC.")
            params = " ".join(f'"{arg}"' for arg in sys.argv[1:])
            try:
                ctypes.windll.shell32.ShellExecuteW(
                    None, "runas", sys.executable,
                    f'"{sys.argv[0]}" {params}', None, 1
                )
                logging.info("[MAIN] Elevated process launched. This instance exiting.")
            except Exception as e:
                logging.critical(f"[MAIN] Elevation failed: {e}", exc_info=True)
            sys.exit(0)
        else:
            if create_scheduled_task():
                logging.info("[MAIN] Scheduled task created. Will auto-start on next login.")
            else:
                logging.error("[MAIN] Could not create scheduled task.")
    else:
        logging.info("[MAIN] Scheduled task exists. Proceeding as normal run.")
