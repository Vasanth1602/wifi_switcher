# Changelog

Selected milestones from Git history. Dates are commit dates. The installer version field does not establish a published release.

## Unreleased

- Fixed NET-04. Disconnects and uncertain Wi-Fi readings now preserve adapter settings. The monitor checks again after a failed IP or DHCP query and rechecks the profile after a confirmed reconnect. Added [regression tests](tests/test_detection.py).
- Added Windows regression testing to [CI](.github/workflows/security.yml) alongside pip-audit and Bandit. The README badge now tracks all three jobs on `main`.
- Fixed NET-01 in static and DHCP mode. A successful `netsh` command with empty output now allows the remaining DNS steps to run. Both setters return a boolean and log the first failed step. Added [regression tests](tests/test_network.py).

- Added repository guidance for AI agents and contributors, five architecture diagrams, a prioritized list of known issues, security notes and a proposed roadmap.
- Clarified first-launch behavior, Windows setup, test coverage and the limits of a successful save message.

## 2026-12-29

- [50976e6](https://github.com/Vasanth1602/wifi_switcher/commit/50976e6) documented the campus use case, setup, project status and limitations.
- [3866bc7](https://github.com/Vasanth1602/wifi_switcher/commit/3866bc7) separated application modules, dashboard assets and packaging. Added regression tests, updated dependency requirements and introduced the security workflow and Dependabot.

## 2026-03-25

- [f99d744](https://github.com/Vasanth1602/wifi_switcher/commit/f99d744) revised the application, dashboard and installer, separated build requirements and removed the duplicate application file.

## 2025-07

- July 24 · [d237322](https://github.com/Vasanth1602/wifi_switcher/commit/d237322) added the Inno Setup script. Windows startup remained an open concern in the commit message.
- July 18 · [ec2f498](https://github.com/Vasanth1602/wifi_switcher/commit/ec2f498) recorded a working Flask interface.
- July 17 · [4d2923f](https://github.com/Vasanth1602/wifi_switcher/commit/4d2923f) recorded basic static and dynamic IP switching. [9434c3d](https://github.com/Vasanth1602/wifi_switcher/commit/9434c3d) added command-line input and JSON storage.
