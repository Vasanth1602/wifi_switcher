# Wi-Fi IP Switcher

**Use a static IP on campus and automatic settings at home or on a mobile hotspot.** This Windows tray app checks which Wi-Fi network you joined and changes your IPv4 settings for you.

[![CI on main](https://github.com/Vasanth1602/wifi_switcher/actions/workflows/security.yml/badge.svg?branch=main)](https://github.com/Vasanth1602/wifi_switcher/actions/workflows/security.yml)
![Windows 10 and 11](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6)
![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB)

[Project status](#project-status) · [Documentation](#project-documentation) · [Set up a profile](#set-up-a-profile) · [Run from source](#run-from-source) · [Build the installer](#build-the-installer) · [Known limitations](#known-limitations)

## Why I built this

At Periyar University, I usually needed a static IP address to get online over campus Wi-Fi. When I switched to my phone’s hotspot, I had to open Windows network settings and select **Obtain an IP address automatically**. I had to do the same thing at home.

Back on campus, I had to enter my assigned IP address, subnet mask, gateway and DNS servers all over again. Even a short switch to my hotspot meant another trip through those settings when I switched back.

Other people using the university Wi-Fi had the same problem. I wanted us to be able to save our campus settings once and then just choose a Wi-Fi network as usual.

## A day with the switcher

| Where I am | What I do | What the app does |
| --- | --- | --- |
| Morning on campus | Join the university Wi-Fi | Applies my saved static IPv4 profile |
| Between classes | Switch to my mobile hotspot | Switches to automatic addressing (DHCP) |
| Back in class | Rejoin campus Wi-Fi | Restores my campus profile |
| At home | Join my home Wi-Fi | Returns to DHCP |

You can save a separate profile for each network that requires a fixed address, including a lab or office. Leave networks that assign addresses automatically out of the profile list.

**Windows still handles joining Wi-Fi.** The switcher manages IPv4 settings after you connect. You need your own assigned network details and permission to change the adapter settings.

## Project status

The project grew from a command-line IP switcher into a Windows tray application with a local dashboard and an installer. The core features are implemented. Live testing of the latest build on campus and after a Windows restart is still pending.

| Area | Current state |
| --- | --- |
| Network switching | Checks the Wi-Fi name (SSID) every five seconds and responds to changes |
| Profiles | Add, update and delete static profiles in a browser. Settings are stored locally |
| Desktop integration | Tray menu, activity log and elevated startup task implemented |
| Windows distribution | Built the executable with PyInstaller and compiled the installer with Inno Setup |
| Regression tests | The Windows CI job runs the same suite as local development. Tests simulate network changes, startup and tray interactions |
| Security checks | [GitHub Actions](.github/workflows/security.yml) runs pip-audit and Bandit. [Dependabot](.github/dependabot.yml) checks for updates weekly |

### What still needs verification

- [ ] Test campus Wi-Fi → hotspot → campus Wi-Fi on a Windows laptop and verify the address, gateway and DNS at each stop.
- [ ] Restart Windows and confirm the packaged app starts at login and detects Wi-Fi when the adapter becomes available.
- [ ] Verify the installer and uninstaller on a clean Windows machine.

## Set up a profile

> **Before the first launch**, record your current IP address, subnet mask, gateway and DNS settings. The monitor starts before the dashboard opens. If you are on a static network without a saved profile, the app can switch it to DHCP and interrupt your connection. Quitting stops monitoring but leaves the last settings in place.

1. Launch the installed app or [run it from source](#run-from-source). Administrator privileges are needed to change network settings.
2. On first launch, the dashboard opens if there are no profiles. To reopen it, right-click the tray icon and choose **Manage IP Profiles**.
3. Under **Add / Update Profile**, enter the exact Wi-Fi name, including capitalization. Use the IPv4 address, subnet mask, gateway and preferred DNS supplied by your network administrator. Alternate DNS is optional.
4. Select **Save Configuration**. Check the values under **Saved Profiles** after reloading the page. A save message can appear even when a disk write fails.
5. Join the saved network. If you are already connected, switch away long enough for the monitor to detect the change, then reconnect. Use **View Log** in the tray menu to check what happened.

To update a profile, save it again under the same Wi-Fi name. To return that network to automatic addressing, delete its profile and reconnect after the monitor detects a different network.

## How it works

The monitor uses Windows `netsh` to check the selected adapter every five seconds. It looks up a profile only when it confirms a new connection or observes a reconnect.

- **Saved network** — If the current IP differs from the saved IP, the app requests the saved address, subnet mask, gateway and DNS settings.
- **Other network** — The app requests automatic IP and DNS settings only when Windows explicitly reports that DHCP is disabled.
- **Disconnected** — The app leaves the adapter settings alone. When you reconnect, it checks the profile again, even on the same Wi-Fi network.
- **Detection failed** — The app keeps the current settings and checks again on the next poll. A missing Wi-Fi name alone never triggers DHCP.

The dashboard listens on `127.0.0.1` and uses the first available port from 5000 through 5010. The tray opens the selected port. Profiles and logs stay under `%LOCALAPPDATA%\WiFi_IP_Switcher\`.

| File | Contents |
| --- | --- |
| `wifi_ip_config.json` | Saved profiles keyed by Wi-Fi name |
| `wifi_ip_switcher.log` | Connection changes, configuration attempts and errors |

<details>
<summary>Example profile file with illustrative addresses</summary>

```json
{
    "Campus Wi-Fi": {
        "ip": "192.0.2.42",
        "subnet": "255.255.255.0",
        "gateway": "192.0.2.1",
        "preferred_dns": "192.0.2.53",
        "alternate_dns": ""
    }
}
```

</details>

## Known limitations

- The monitor retries uncertain network readings. It still requires a detected network change or reconnect to apply profile edits or retry a failed settings change.
- A matching IP address can cause the monitor to skip changes to the gateway, subnet mask or DNS. Check the log and Windows settings if connectivity fails.
- A failed DNS command can leave the new IP address in place. Check **View Log** for the failed step and verify both IP and DNS in Windows. See [known issues](docs/KNOWN_ISSUES.md).
- Detection assumes one Wi-Fi adapter and English labels in Windows command output. Networks with identical names share the same profile.
- Windows may show its location indicator during Wi-Fi checks. Startup timing depends on when the wireless adapter becomes available.

## Run from source

Use Windows 10 or 11 with Git and Python 3.12 including IDLE. In a regular PowerShell window, prepare the environment.

```powershell
git clone https://github.com/Vasanth1602/wifi_switcher.git
cd wifi_switcher
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

To run the app, open an elevated PowerShell window in the repository root. Review the [first-launch warning](#set-up-a-profile) before running this command.

```powershell
.\.venv\Scripts\python.exe app.py
```

**Startup behavior** — On first launch, the app tries to register `WiFiIPSwitcherStartupTask` with Windows Task Scheduler. It registers the current executable. When running from source, that executable is Python and the task omits `app.py`. For login startup, check that the task action points to the installed `app.exe`. Installing after a source run does not automatically correct an existing task.

## Tests and security

Run the regression suite from the repository root after installing the runtime requirements.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The [dashboard tests](tests/test_dashboard.py) cover profile storage, validation, page assets and port selection. The [network tests](tests/test_network.py) check static and DHCP command order, successful empty output and failures using a mocked process runner. The [detection tests](tests/test_detection.py) simulate incomplete readings, disconnects and recovery. The [Windows tests](tests/test_windows.py) simulate adapter detection, network transitions, an existing startup task and the tray menu. They do not run real network commands, register a task or validate Windows login.

The [CI workflow](https://github.com/Vasanth1602/wifi_switcher/actions/workflows/security.yml) runs on pushes to `main`, pull requests, Mondays and manual dispatch. Three jobs can run in parallel. Windows runs the regression suite and the dependency audit in separate jobs. Ubuntu runs Bandit on the Python source. The badge shows the combined result on `main`. Live Wi-Fi switching and Windows login still need [field testing](docs/ROADMAP.md#field-verification).

The dependency audit temporarily excludes [CVE-2026-137940](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) for Pillow 13.0.0 only. The tray uses Image and ImageDraw and does not call the affected ImageMath operations. The exception expires on January 29, 2027 UTC or when the Pillow version changes.

## Build the installer

After installing the runtime requirements, run these commands from the repository root.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m PyInstaller packaging/app.spec
```

Keep the entire `dist\app\` folder together. Open [WiFiIPSwitcher.iss](packaging/WiFiIPSwitcher.iss) in [Inno Setup](https://jrsoftware.org/isinfo.php) and compile it to produce `installer\WiFiIPSwitcher_Setup.exe`. The installed app includes Python.

**Uninstalling** removes the scheduled task, saved profiles and logs. Back up your profiles first. The current uninstaller stops processes named `app.exe`, which can affect other programs with that filename.

## Project documentation

New to the codebase? Start with the [project overview](docs/PROJECT_OVERVIEW.md) and [architecture diagrams](docs/ARCHITECTURE.md). AI agents can start with [AGENTS.md](AGENTS.md).

- **Planning** · [Roadmap](docs/ROADMAP.md) · [Known issues](docs/KNOWN_ISSUES.md)
- **Development** · [Contributor guide](CONTRIBUTING.md) · [Setup and testing](docs/DEVELOPMENT.md) · [Security](docs/SECURITY.md)
- **History** · [Technical decisions](docs/DECISIONS.md) · [Changelog](CHANGELOG.md)

## Code guide

| Location | Responsibility |
| --- | --- |
| [app.py](app.py) | Coordinates startup and background threads |
| [monitor.py](switcher/monitor.py) and [network.py](switcher/network.py) | Detect network changes and apply Windows settings |
| [profiles.py](switcher/profiles.py) and [settings.py](switcher/settings.py) | Store profiles, define paths and configure logging |
| [web.py](switcher/web.py), [templates](templates/) and [static](static/) | Serve the Flask dashboard and its assets |
| [tray.py](switcher/tray.py) and [startup.py](switcher/startup.py) | Manage the tray menu, elevation and scheduled task |
| [packaging](packaging/) | Build the executable and installer |

## Related Projects

- [ML Deployment Platform](https://github.com/Vasanth1602/ML-Deployment-Platform) — full-stack MLOps platform with AWS, Docker, and Terraform
- [Jenkins CI/CD Pipeline](https://github.com/Vasanth1602/jenkins_workflow) — automated build, test, and deploy pipeline
