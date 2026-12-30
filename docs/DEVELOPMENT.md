# Development on Windows

## Set up a local environment

Use PowerShell from the repository root on Windows 10 or 11. Use a full Python 3.12 installation with IDLE support because `app.py` imports `idlelib.tree`. Install dependencies without elevation. The development requirements contain build tools only, so install both files before building.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip check
```

The dependency files specify minimum versions. A fresh installation may resolve different versions from a previous build. Record the Python and resolved package versions when investigating differences.

## Test without changing the adapter

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_windows.py -v
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_network.py -v
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_detection.py -v
```

The [Windows regression job](../.github/workflows/security.yml) runs the first command with Python 3.12 and `requirements.txt`. Add new `test_*.py` files under `tests/` with `unittest.TestCase` methods named `test_*` so discovery picks them up locally and in CI.

- [Dashboard tests](../tests/test_dashboard.py) use Flask's test client, a temporary profile file and patched browser calls.
- [Windows tests](../tests/test_windows.py) simulate command output, transitions, task detection and the tray callback. Run the second command to isolate them.
- [Network tests](../tests/test_network.py) mock `subprocess.run`. Run the third command to check silent success and failures at each address and DNS step.
- [Detection tests](../tests/test_detection.py) feed synthetic WLAN and IPv4 output through the parsers and monitor. Run the fourth command to check that uncertain reads cause no writes and a confirmed reconnect is evaluated again. Include `Name`, `State` and `SSID` in connected WLAN fixtures.

For a failed CI run, open **Windows regression tests** and expand **Run regression tests** to see the failing test and traceback. The two security jobs run independently.

Patch functions where they are used. For example, patch `switcher.monitor.set_static_ip` because the monitor imports it directly. Bound the infinite loop with mocked sleep raising `SystemExit`. Patch `switcher.profiles.CONFIG_FILE` before testing malformed JSON. Mock `os._exit` for tray shutdown tests.

## Make a change

Keep network and startup commands in `network.py` or `startup.py`, switching policy in `monitor.py` and HTTP handling in `web.py`. Follow existing snake_case names, uppercase constants and annotated function signatures. Pass tray actions as callbacks. Update both form and server validation when changing input rules. Add tests for failure paths as well as normal use.

## Manual verification

Launching the app is a live operation. Use an authorized test machine with a recovery path and a copy of its original IPv4 and DNS settings. If testing packaged startup, use a clean machine so a task left by a source launch cannot mask the result.

```powershell
.\.venv\Scripts\python.exe app.py
```

Run elevated for network changes. The first launch can request elevation, register a task and change settings even with no profiles. Use **Manage IP Profiles** and **View Log** in the tray. The log is `%LOCALAPPDATA%\WiFi_IP_Switcher\wifi_ip_switcher.log`. Check the actual adapter settings separately. Quit leaves the last configuration in effect.

## Build and verify

```powershell
.\.venv\Scripts\python.exe -m PyInstaller packaging/app.spec
```

[PyInstaller](../packaging/app.spec) packages the entry point, templates, static files and icon. Keep `dist\app\app.exe` with its supporting folder. Compile [the installer script](../packaging/WiFiIPSwitcher.iss) in Inno Setup to produce `installer\WiFiIPSwitcher_Setup.exe`. Test the installed dashboard, icon and task action. A successful build establishes only that packaging completed.

The installer offers to launch the app. The app registers the task on startup if it is missing. The current uninstaller targets all `app.exe` processes and deletes the local profile directory. Use an isolated machine for uninstall testing. See the [field checklist](ROADMAP.md#field-verification) and [security checks](SECURITY.md).
