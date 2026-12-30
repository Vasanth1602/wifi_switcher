# Architecture

After any elevation relaunch, the main Windows process starts three non-daemon worker threads. [app.py](../app.py) performs setup, starts the workers and joins them. The dashboard and monitor communicate through the profile file. The tray receives a browser callback from the entry point.

```mermaid
flowchart TD
    A[app.py] --> S[startup.py]
    S --> T[Windows Task Scheduler]
    A --> M[MonitorThread]
    A --> W[FlaskThread]
    A --> R[TrayThread]
    M --> N[network.py]
    N --> X[Windows netsh]
    M --> P[profiles.py]
    W --> P
    P --> J[(Local JSON)]
    R --> B[Browser]
    B --> W
    W --> U[Templates and static assets]
```

[settings.py](../switcher/settings.py) owns paths, port range, poll interval, browser delay and task name. Packaged resources come from `sys._MEIPASS`. Source runs use the project root. Mutable files live in `%LOCALAPPDATA%\WiFi_IP_Switcher`.

## 1. Startup

```mermaid
sequenceDiagram
    participant A as app.py
    participant S as startup.py
    participant W as Windows
    A->>A: Configure logging
    A->>S: ensure_startup_task()
    S->>W: Query WiFiIPSwitcherStartupTask
    alt Missing and unelevated
        S->>W: Request elevated relaunch
        S-->>A: Original process exits
    else Missing and elevated
        S->>W: Register sys.executable at logon
    else Task exists
        S-->>A: Continue without checking elevation
    end
    opt Continuing process
        A->>W: Detect adapter
        A->>A: Start Flask, monitor and tray
        A->>A: Wait two seconds
        opt Profiles missing or empty
            A->>W: Open local dashboard
        end
    end
```

[Startup](../switcher/startup.py) logs task creation failures and continues. The monitor retries if the adapter name is unavailable. [Web](../switcher/web.py) probes ports 5000–5010 on `127.0.0.1`. The browser uses `active_port`. The fixed delay does not establish server readiness. If all ports are busy, the server logs an error. The browser callback can still open the default port, which may belong to a different application.

## 2. Network switching

```mermaid
sequenceDiagram
    participant M as monitor.py
    participant N as network.py
    participant P as profiles.py
    loop Poll every five seconds
        M->>N: Detect adapter if unresolved
        opt Adapter available
            M->>N: Read state and SSID for the selected adapter
            alt Reading uncertain
                M->>M: Preserve last SSID and wait
            else Disconnected
                M->>M: Clear last SSID without changing settings
            else New or reconnected SSID
                M->>P: Read profiles
                alt Saved SSID
                    M->>N: Read current IP
                    opt IP differs or adapter has no address yet
                        M->>N: Set address and DNS
                    end
                else No saved profile
                    M->>N: Read DHCP mode
                    opt DHCP explicitly disabled
                        M->>N: Request automatic address and DNS
                    end
                end
                M->>M: Remember SSID only after a usable adapter reading
            end
        end
    end
```

[Monitor](../switcher/monitor.py) checks the selected adapter's `Name`, `State` and `SSID` together. A `connected` state requires a nonempty SSID. A confirmed disconnect clears `last_ssid`, allowing the same network to be checked on reconnect. Failed, incomplete or transitional WLAN output raises `NetworkReadError` and leaves the last confirmed connection unchanged.

For a new connection, an unreadable IPv4 configuration or unknown DHCP mode defers the decision. The next poll reads Wi-Fi again, so a pending change cannot carry over to a different SSID. A valid DHCP field with no IP address allows a saved static profile to apply while the adapter has no lease. A network without a profile can trigger DHCP only after an explicit `DHCP Enabled` value of `No`.

[Network](../switcher/network.py) runs `netsh` with `check=True`. The helper returns stdout on success, including an empty string, and `None` on failure. Queries parse the returned text. Configuration commands check explicitly for `None`.

`set_static_ip` and `set_dhcp_ip` return `True` when every requested command succeeds. On the first failure they log the failed step, skip later commands and return `False`. Earlier successful steps remain in effect. The monitor does not yet use the result to retry or verify the adapter state. See [NET-02 and NET-03](KNOWN_ISSUES.md#high-priority).

## 3. Profile management

```mermaid
sequenceDiagram
    participant B as Browser
    participant W as web.py
    participant P as profiles.py
    B->>W: GET /
    W->>P: Load profiles
    W-->>B: Render index.html
    alt POST /submit
        W->>W: Validate required fields and IPv4 syntax
        alt Invalid input
            W-->>B: HTTP 400
        else Valid input
            W->>P: Load and save updated mapping
            W-->>B: Redirect to /?saved=1
        end
    else POST /delete
        W->>P: Remove entry if present and save
        W-->>B: Redirect to /
    end
```

The form trims surrounding whitespace from the SSID before saving. The monitor uses a case-sensitive lookup. Each key maps to strings named `ip`, `subnet`, `gateway`, `preferred_dns` and `alternate_dns`. The last can be empty. See the [example](../README.md#how-it-works). There is no explicit DHCP profile.

[Profiles](../switcher/profiles.py) flushes and syncs a temporary file before `os.replace`. This protects a single replacement. Concurrent read-modify-write operations have no lock. Missing or unreadable files yield an empty mapping. Invalid JSON triggers an attempted deletion. There is no schema check after decoding. Write errors are logged inside `save_config`, so the route can still redirect to `/?saved=1` after failure. Saving does not notify the monitor.

## 4. Shutdown

```mermaid
sequenceDiagram
    actor User
    participant T as tray.py
    participant P as Process
    User->>T: Quit
    T->>T: Attempt icon.stop()
    T->>P: os._exit(0) in finally
    Note over P: All threads end without adapter restoration
```

[Tray](../switcher/tray.py) also opens the log in Notepad. Fatal tray errors can exit the process with code 1. Quit leaves the task and profiles in place. Uninstall is a separate operation described in [Development](DEVELOPMENT.md).
