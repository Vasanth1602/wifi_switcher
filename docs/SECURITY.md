# Security and maintenance

## What the app can change

The app can run elevated and change the adapter’s IPv4 address, subnet mask, default gateway and DNS through netsh. At startup it checks for `WiFiIPSwitcherStartupTask`. If missing, it attempts to register the task for future logins. The browser dashboard shares that process. Review changes to command arguments, task actions, profile parsing and HTTP handlers together.

- Keep Flask on `127.0.0.1` with debug and reloader disabled. The current forms have no authentication or CSRF checks. Loopback alone does not establish caller identity.
- SSIDs are names, not proof of network identity. Two networks with the same name select the same profile.
- Profiles and logs under `%LOCALAPPDATA%\WiFi_IP_Switcher` can reveal SSIDs, addresses and command details. Use synthetic examples and redact diagnostics before sharing them.
- The installer requires administrative privileges. Review [SETUP-01](KNOWN_ISSUES.md#high-priority) before testing uninstall.

## Automated checks

The [CI workflow](../.github/workflows/security.yml) runs on pushes to main, pull requests, manual dispatch and Mondays at 04:27 UTC. It grants read access to contents and pins checkout and Python setup by commit.

| Job | Scope | Failure condition |
| --- | --- | --- |
| Windows regression tests | Python 3.12 runs `unittest` discovery under `tests/` with runtime dependencies. Windows operations are simulated. | A failing test, test error or setup failure |
| Windows dependencies | Python 3.12 resolves binary wheels for both requirements files into a temporary directory. pip-audit scans that directory including transitive dependencies. | An advisory outside the documented exception, incomplete dependency collection in strict mode or a failed command |
| Python source | Bandit scans `app.py` and `switcher/` on Ubuntu. | Medium or high findings or command failure |

[Dependabot](../.github/dependabot.yml) checks pip and GitHub Actions weekly. The three jobs run independently. The workflow does not build or launch the installer, test a live Wi-Fi adapter, audit JavaScript or verify the contents of a previously built executable.

## Temporary exception

[CVE-2026-137940](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) concerns Pillow ImageMath integer division and modulo. [Tray code](../switcher/tray.py) loads a bundled icon or draws a fallback with Image and ImageDraw. It does not perform the affected operations.

The workflow warns and ignores this one ID only when `pillow-13.0.0.dist-info` exists and UTC time is before **2027-01-29 00:00**. The historical unfiltered scan still reported it. Reassess immediately if image handling changes. When upgrading, remove the exception, run an unfiltered audit and test icon loading and fallback. Do not extend it automatically.

## Reproduce checks locally

Install the project in `.venv` as described in [Development](DEVELOPMENT.md). Use a separate temporary environment for scanners. This audits the local environment, which may also contain packaging tools beyond the CI target.

```powershell
$tools = Join-Path $env:TEMP ([guid]::NewGuid().ToString())
py -3.12 -m venv $tools
$python = Join-Path $tools 'Scripts\python.exe'
& $python -m pip install --only-binary=:all: pip-audit==2.10.1 bandit==1.9.4
& $python -m pip_audit --strict --path .venv\Lib\site-packages
& $python -m bandit -ll -r app.py switcher
```

Check each command's result separately. The local audit intentionally has no exception.

## Reporting concerns

Use GitHub private vulnerability reporting if available, or contact the maintainer privately. Include the revision, affected component, observed impact and sanitized reproduction conditions. Keep personal network information out of public issues.
