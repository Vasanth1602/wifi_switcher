# Roadmap

This is a proposed order of work. It does not authorize implementation or promise release dates. See [known issues](KNOWN_ISSUES.md) for evidence and test cases.

## Implemented

- [x] Static IPv4 profiles by SSID and DHCP fallback
- [x] Local dashboard, tray actions, logging and scheduled task registration
- [x] Modular Python package, separate web assets and Windows packaging
- [x] Windows regression suite, dependency audit and source scan in CI, plus weekly Dependabot checks
- [x] NET-01. Static and DHCP commands now accept silent success and report failures. [Mocked tests](../tests/test_network.py) cover each command step.
- [x] NET-04. Ambiguous readings and disconnects preserve the adapter settings. [Detection tests](../tests/test_detection.py) cover recovery and reconnection.
- [x] Contributor documentation and AI handoff guide

## Recommended next work

1. **Verify all settings.** Address NET-03 by comparing the subnet, gateway, DNS and addressing mode as well as the current IP.
2. **Make transitions predictable.** Use the setters’ results to retry failures with a bounded delay (NET-02) and apply profile edits without repeated resets (NET-05).
3. **Protect startup and saved state.** Address START-01, DATA-01, UI-01, RUN-01 and SETUP-01. Verify the task action and privileges. Preserve unreadable profiles for recovery, surface write failures and test uninstall behavior in isolation.
4. **Improve security and feedback.** Address WEB-01 and UI-02. Show the selected adapter, last successful change and actionable errors. Review the [Pillow exception](SECURITY.md) before expiry.
5. **Broaden testing.** Add localized fixtures and multi-adapter coverage for NET-06. Evaluate a reproducible dependency lock and release checks.

## Field verification

Use an authorized laptop with a backup of its original settings. Record build revision, Windows version, expected and observed behavior, and redacted errors.

- [ ] Install on a clean Windows machine and confirm that the local dashboard loads its assets.
- [ ] Save a campus profile, connect and verify address, mask, gateway, primary and alternate DNS.
- [ ] Disconnect for at least one poll. Check that the app requests no DHCP change, then reconnect to the same network and verify the profile is checked.
- [ ] Switch to a phone hotspot and verify automatic IP and DNS plus working connectivity.
- [ ] Return to campus and repeat the checks without retyping the profile.
- [ ] Restart Windows and confirm a single tray instance starts and handles delayed adapter availability.
- [ ] Test the uninstall path in isolation and confirm task cleanup and expected data handling.

## Release readiness

Before describing a build as stable, review unresolved high-impact issues, record field results, rerun tests and scans, document accepted risks and publish installation and recovery instructions with the build. A successful packaging run alone does not establish readiness.
