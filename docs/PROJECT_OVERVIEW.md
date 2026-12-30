# Project overview

## The original problem

At Periyar University, the author often needed a campus-assigned static IPv4 address. Moving to a mobile hotspot or home Wi-Fi required switching the adapter back to automatic addressing. Returning to campus meant entering the address, subnet mask, gateway and DNS again. Other university Wi-Fi users faced the same routine.

The project started by automating that repeated change. Its main audience is someone who knows their assigned settings but should not need to open Windows adapter properties every day. The same pattern can apply to a lab or office.

## What success looks like

| User action | Intended result |
| --- | --- |
| Save the exact campus Wi-Fi name (SSID) and assigned settings | The profile remains available after restarting |
| Join campus Wi-Fi | The adapter uses the saved IPv4 address, mask, gateway and DNS |
| Switch to a phone hotspot or home router without a profile | The adapter obtains its address and DNS automatically |
| Return to campus | The saved profile works without retyping it |

These are acceptance criteria. [Known issues](KNOWN_ISSUES.md) describe cases where the implementation can fall short.

## Scope

Windows handles Wi-Fi authentication and connection. The app does not assign campus addresses, store Wi-Fi passwords, modify routers or provide network access. It targets a Windows 10 or 11 laptop with one wireless adapter and permission to change IPv4 settings. An SSID is a lookup key and can be shared by unrelated networks.

## Where the project stands

The original command-line workflow has grown into a tray app with a local browser dashboard, JSON profiles, startup integration and a Windows installer. The current source passed 24 local regression tests. The earlier executable and installer builds predate the [NET-01 and NET-04 fixes](KNOWN_ISSUES.md#resolved-in-source). The [CI workflow](../.github/workflows/security.yml) runs Windows regression tests, a dependency audit and a Python source scan. The tests use mocks for Windows operations.

The [roadmap](ROADMAP.md) separates pending field tests from proposed improvements. For setup, see the [README](../README.md). For implementation milestones, see the [changelog](../CHANGELOG.md).
