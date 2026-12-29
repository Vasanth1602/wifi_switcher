import logging
import socket
import webbrowser
from typing import Union

from flask import Flask, Response, redirect, render_template, request, url_for

from .profiles import load_or_create_config, save_config
from .settings import HOST, PORTS, STATIC_DIR, TEMPLATE_DIR

app = Flask(__name__, template_folder=str(TEMPLATE_DIR), static_folder=str(STATIC_DIR))
active_port = PORTS[0]


@app.route('/')
def index() -> str:
    """Display saved profiles and the profile form."""
    config = load_or_create_config()
    saved = request.args.get('saved', '0') == '1'
    return render_template('index.html', existing_config=config, saved=saved)


def is_valid_ipv4(value: str) -> bool:
    """Check for four numeric IPv4 octets in the range 0 to 255."""
    if not value:
        return False
    parts = value.split('.')
    if len(parts) != 4:
        return False
    for part in parts:
        if not part.isdigit():
            return False
        if not (0 <= int(part) <= 255):
            return False
    return True


@app.route('/submit', methods=['POST'])
def submit_config() -> Union[Response, tuple[str, int]]:
    """Saves a new or updated SSID → IP profile to the config file."""
    ssid = request.form['ssid'].strip()
    ip = request.form['ip'].strip()
    subnet = request.form['subnet'].strip()
    gateway = request.form['gateway'].strip()
    preferred_dns = request.form['preferred_dns'].strip()
    alternate_dns = request.form.get('alternate_dns', '').strip()

    if not all([ssid, ip, subnet, gateway, preferred_dns]):
        logging.warning("[WEB] Submit failed: missing required fields.")
        return "Error: SSID, IP, Subnet, Gateway, and Preferred DNS are required.", 400

    invalid_fields = []
    for field_name, field_val in [
        ("IP Address", ip),
        ("Subnet Mask", subnet),
        ("Gateway", gateway),
        ("Preferred DNS", preferred_dns),
    ]:
        if not is_valid_ipv4(field_val):
            invalid_fields.append(field_name)

    if alternate_dns and not is_valid_ipv4(alternate_dns):
        invalid_fields.append("Alternate DNS")

    if invalid_fields:
        logging.warning(
            f"[WEB] Submit failed: invalid IP format in fields: {', '.join(invalid_fields)}"
        )
        return f"Error: Invalid IP format in: {', '.join(invalid_fields)}.", 400

    config = load_or_create_config()
    config[ssid] = {
        "ip": ip,
        "subnet": subnet,
        "gateway": gateway,
        "preferred_dns": preferred_dns,
        "alternate_dns": alternate_dns
    }
    save_config(config)
    logging.info(f"[WEB] Config saved for SSID: '{ssid}'")
    return redirect(url_for('index', saved=1))


@app.route('/delete', methods=['POST'])
def delete_config() -> Response:
    """Delete the selected profile."""
    ssid = request.form.get('ssid', '').strip()
    if ssid:
        config = load_or_create_config()
        if ssid in config:
            del config[ssid]
            save_config(config)
            logging.info(f"[WEB] Config deleted for SSID: '{ssid}'")
    return redirect(url_for('index'))


def is_port_free(port: int) -> bool:
    """Check whether the loopback port is available."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex((HOST, port)) != 0


def start_flask_app() -> None:
    """Run the dashboard on the first available configured port."""
    global active_port

    for port in PORTS:
        if is_port_free(port):
            active_port = port
            logging.info(f"[FLASK] Starting Flask on http://{HOST}:{port}/")
            try:
                app.run(host=HOST, port=port, debug=False, use_reloader=False)
            except Exception as e:
                logging.critical(f"[FLASK] Flask failed on port {port}: {e}", exc_info=True)
            return

    logging.error(f"[FLASK] Ports {PORTS[0]}–{PORTS[-1]} all in use. Web UI unavailable.")


def open_browser() -> None:
    """Opens the default browser to the web config UI."""
    try:
        logging.info(f"[BROWSER] Opening http://{HOST}:{active_port}/")
        webbrowser.open(f"http://{HOST}:{active_port}/")
    except Exception as e:
        logging.error(f"[BROWSER] Could not open browser: {e}", exc_info=True)
