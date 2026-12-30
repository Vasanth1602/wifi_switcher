# Working on Wi-Fi IP Switcher

This guide applies across the repository. Start with the user's request and `git status -sb`. Preserve unrelated work. Read the relevant source and tests before editing. The [README](README.md) describes the user experience.

## Purpose and boundaries

At Periyar University, switching between campus Wi-Fi and a phone hotspot meant repeatedly entering static IPv4 settings and switching back to DHCP. The goal is to configure each static network once. Windows joins the network. This app changes the adapter settings after connection.

- Keep existing behavior unless the task calls for a change. Treat the [roadmap](docs/ROADMAP.md) as proposals, not authorization to implement them.
- Never run `app.py`, the installer, uninstaller or live network commands as an automated smoke test. Startup can request elevation, create a logon task and change connectivity. Use mocks and temporary files. Reserve live checks for an explicitly authorized Windows test.
- Use synthetic SSIDs, IP assignments and profiles in examples and tests. Keep personal logs out of commits. Do not modify the user's saved settings to reproduce a bug.
- Keep the dashboard on loopback. Preserve the profile format and installer paths unless a migration is part of the task. Document any security exception and its expiry in [Security](docs/SECURITY.md).

## Find the relevant code

| Task | Read first |
| --- | --- |
| Understand project scope or history | [Overview](docs/PROJECT_OVERVIEW.md), [decisions](docs/DECISIONS.md), [changelog](CHANGELOG.md) |
| Switching or DNS | `switcher/monitor.py` selects a profile. `switcher/network.py` parses and runs netsh. [Network tests](tests/test_network.py) mock the process runner. Check [known issues](docs/KNOWN_ISSUES.md) before assuming a retry. |
| Profile or UI changes | `switcher/profiles.py`, `switcher/web.py`, `templates/index.html`, `static/` and `tests/test_dashboard.py` |
| Startup, tray or packaging | `app.py`, `switcher/startup.py`, `switcher/tray.py`, `switcher/settings.py`, `packaging/` and `tests/test_windows.py` |
| Thread interactions | [Architecture and sequence diagrams](docs/ARCHITECTURE.md) |

## Verify and hand off

For code changes, use Python 3.12 on Windows. Follow [setup](docs/DEVELOPMENT.md), then run these checks from the repository root.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
git diff --check
```

For documentation-only changes, verify links, diagrams and examples against the current code. Check `git diff --cached --check` after staging to include new files. For code changes, add a focused regression test. Use type hints and existing module boundaries. Explain new dependencies. Keep generated files and virtual environments out of Git.

Update the relevant docs using the [contribution checklist](CONTRIBUTING.md). Report what changed, what passed and what remains unverified. Distinguish simulated results from live Windows behavior. Check the CI run for the specific commit. The badge tracks `main` and the workflow does not build the installer or test live connectivity.
