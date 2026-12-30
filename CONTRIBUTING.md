# Contributing

Start with the [project overview](docs/PROJECT_OVERVIEW.md) and check [known issues](docs/KNOWN_ISSUES.md). The most useful changes reduce the work required to move between a static campus network and an automatic home or hotspot connection.

## Report a problem

Include the Windows version, app revision, source or installed launch, initial network mode, sequence of switches, expected result and actual result. Use names like Campus and Hotspot. Redact personal settings and logs. Follow [security reporting guidance](docs/SECURITY.md#reporting-concerns) for sensitive reports.

## Prepare a change

1. Start a focused branch and describe the user-visible behavior you want to preserve or change.
2. Follow [Development](docs/DEVELOPMENT.md) to set up Windows and Python 3.12. Read the relevant [architecture section](docs/ARCHITECTURE.md).
3. For a bug fix, reproduce the failure with mocks or temporary data. Add a regression test and keep unrelated refactors separate.
4. For code changes, run the local tests. For documentation changes, check the links, diagrams and examples. Review `git diff --check` and `git diff --cached --check`. For packaging changes, verify included assets and document any live checks still pending.
5. Check the [CI run](https://github.com/Vasanth1602/wifi_switcher/actions/workflows/security.yml) for your commit. Review Windows regression tests, pip-audit and Bandit separately.
6. In the pull request, summarize the change, link the issue if available, list checks performed and call out any effects on profiles, privileges, startup or uninstall.

## Keep the handoff current

| When changing | Update as applicable |
| --- | --- |
| User behavior or setup | [README](README.md), [overview](docs/PROJECT_OVERVIEW.md) and [changelog](CHANGELOG.md) |
| A known problem | [Issue notes](docs/KNOWN_ISSUES.md), regression coverage and [roadmap](docs/ROADMAP.md) |
| Module boundaries or technical approach | [Architecture](docs/ARCHITECTURE.md) and [decisions](docs/DECISIONS.md) |
| Dependencies, build commands or security controls | [Development](docs/DEVELOPMENT.md) and [security](docs/SECURITY.md) |
| Agent instructions | [AGENTS.md](AGENTS.md) |

Keep credentials, virtual environments, generated installers, local profiles and logs out of the change.
