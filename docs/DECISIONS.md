# Technical decisions

The project motivation comes from the author's account. The implementation choices below are visible in the repository. Where no original rationale was recorded, the trade-offs are present-day interpretations.

## Recorded context

- **Automate a repeated task.** Moving between Periyar University and a hotspot required repeatedly changing the same Windows IPv4 settings. The app stores a profile for each static network and requests DHCP elsewhere.
- **Preserve behavior during reorganization.** Commit `3866bc7` split the application into modules while retaining the entry point and network switching logic. Broader corrections are tracked in [known issues](KNOWN_ISSUES.md).
- **Use Python 3.12 for development and CI.** The previous 3.9 environment could not resolve the newer Pillow and setuptools versions selected during dependency remediation. The [security exception](SECURITY.md#temporary-exception) records the remaining advisory at that time.

## Current implementation trade-offs

| Choice | Benefit | Cost or reason to revisit |
| --- | --- | --- |
| Python and Windows netsh | Reuses Windows networking commands without an extra service | Text parsing depends on language and adapter selection |
| Five-second polling | Simple monitor with adapter detection retries | Delayed reactions, repeated process launches and missed short transitions |
| Local Flask dashboard and pystray | Familiar browser forms and quick access from the notification area | Port selection, browser request protection and thread coordination |
| JSON with temporary replacement | Small per-user store with no database service | No locking across writers or recovery history |
| Elevated logon task | Allows network changes after login | The task action depends on how the app was launched |
| PyInstaller directory build and Inno Setup | Ships Python, templates and assets together | Installer paths and bundled resources must evolve together |

For a future decision, record the date, context, alternatives considered, selected approach, verification and conditions for revisiting it. Mark superseded entries so contributors can follow the history.
