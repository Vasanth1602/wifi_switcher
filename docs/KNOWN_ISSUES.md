# Known issues

Of the 13 issues identified at `50976e6`, 11 remain open. Priorities reflect the potential impact on connectivity, data and other applications.

**Evidence from isolated checks.** A simulated failure was not retried on the next poll of the same SSID (NET-02). The source task action contained only the interpreter path (START-01). In a temporary directory, malformed JSON was deleted (DATA-01) and a failed file replacement still produced the success redirect (UI-01).

These checks were separate from the regression suite. The other entries are source-review findings. No live network or installer changes were needed.

## High priority

| ID | Current behavior and evidence | Safe reproduction | Expected outcome after a fix |
| --- | --- | --- | --- |
| NET-02 | [Monitor](../switcher/monitor.py) remembers the SSID even when a settings command returns `False`. Only uncertain reads are retried. | Return the same SSID twice and simulate failure on the first apply. | Retry with a bounded delay and stop retrying after success or a network change. |
| NET-03 | A matching address skips static configuration even when DNS, mask or gateway differs. DHCP status alone can also hide stale DNS. | Supply the expected IP with different DNS, or DHCP with manual DNS. Observe skipped setters. | Compare the full intended configuration and avoid unnecessary resets. |
| START-01 | [Task registration](../switcher/startup.py) uses only `sys.executable`. An existing task bypasses the privilege check. | Mock the Python executable and capture task arguments. Separately simulate an existing task in a non-admin process. | Verify the task action and current process privileges independently for source and frozen runs. |
| DATA-01 | [Profile loading](../switcher/profiles.py) attempts to delete malformed JSON and returns an empty mapping. | Use invalid JSON in a temporary file. | Preserve recoverable data and report the error before applying fallback settings. |
| SETUP-01 | [Uninstall](../packaging/WiFiIPSwitcher.iss) targets every `app.exe` process tree and deletes user data. | Inspect the uninstall sections without running them. | Target only the installed app and make profile retention explicit. |

## Medium priority

| ID | Current behavior | Safe reproduction and acceptance check |
| --- | --- | --- |
| NET-05 | Adding, editing or deleting a profile does not reconfigure the current connection. | Keep the same SSID across two polls and change the mocked profile. A future fix should apply the change once. |
| UI-01 | [Save errors](../switcher/profiles.py) are logged but [the form](../switcher/web.py) still redirects to success. | Mock `os.replace` raising `OSError`. Expect an actionable error and the old file intact after a fix. |
| NET-06 | The monitor selects the first adapter at startup and still relies on English netsh labels. | Test localized and multi-adapter fixtures. Confirm the SSID and target adapter belong together. |
| RUN-01 | Multiple instances can compete over the same adapter, temporary file and log. | Simulate concurrent writers with temporary files. Verify future instance handling preserves edits. |
| WEB-01 | The local dashboard accepts profile changes without authentication or CSRF checks. | Use Flask's test client with synthetic data. Add tests for rejected unauthorized submissions before hardening. |
| UI-02 | IPv4 syntax checks do not enforce a contiguous subnet mask. | Submit a synthetic noncontiguous mask to the test client. A future validator should reject it consistently. |

Other maintenance items include log rotation, checking that the dashboard is listening before opening the browser and orderly thread shutdown. See [roadmap](ROADMAP.md) for suggested sequencing.

## Resolved in source

**NET-04 (unreleased).** A failed Wi-Fi read or confirmed disconnect could trigger DHCP. Unreadable DHCP status also used to count as disabled. The monitor now waits for an explicit connection on the selected adapter and a usable IPv4 or DHCP reading. A disconnect clears the remembered SSID without changing settings. [Detection tests](../tests/test_detection.py) verify this with simulated output. Live adapter verification remains pending.

**NET-01 (unreleased).** A successful address command that printed nothing used to prevent DNS configuration in both modes. The [network setters](../switcher/network.py) now continue after an empty successful response. [Regression tests](../tests/test_network.py) reproduce the original failure with a mock and verify that real command errors still stop the sequence. Live adapter verification remains pending.
