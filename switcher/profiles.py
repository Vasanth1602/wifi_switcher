import json
import logging
import os

from .settings import CONFIG_FILE

Profiles = dict[str, dict[str, str]]


def load_or_create_config() -> Profiles:
    """Read saved profiles, returning an empty mapping if unavailable."""
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding='utf-8') as f:
                config_data = json.load(f)
                logging.debug("[CONFIG] Configuration loaded.")
                return config_data
        except json.JSONDecodeError as e:
            logging.error(
                f"[CONFIG] Corrupted config '{CONFIG_FILE}': {e}. Resetting.",
                exc_info=True
            )
            try:
                os.remove(CONFIG_FILE)
            except Exception as e_del:
                logging.error(f"[CONFIG] Could not delete corrupted file: {e_del}")
            return {}
        except Exception as e:
            logging.error(f"[CONFIG] Error reading config: {e}", exc_info=True)
            return {}

    logging.debug("[CONFIG] Config file not found, returning empty config.")
    return {}


def save_config(config: Profiles) -> None:
    """Flush a temporary file before replacing the saved profiles."""
    tmp_file = CONFIG_FILE + ".tmp"
    try:
        with open(tmp_file, "w", encoding='utf-8') as f:
            json.dump(config, f, indent=4)
            f.flush()
            os.fsync(f.fileno())  # ensure data hits disk before replacing
        os.replace(tmp_file, CONFIG_FILE)  # atomic on Windows & POSIX
        logging.info("[CONFIG] Configuration saved.")
    except Exception as e:
        logging.error(f"[CONFIG] Error saving config: {e}", exc_info=True)
        try:
            if os.path.exists(tmp_file):
                os.remove(tmp_file)
        except Exception:
            pass
