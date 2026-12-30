"""Exercise NET-04 through the real parsers and monitor with synthetic netsh output."""

import unittest
from unittest.mock import call, patch

from switcher import monitor, network
from switcher.settings import CHECK_INTERVAL


INTERFACE = "Test Wi-Fi"
PROFILE = {
    "ip": "192.0.2.42",
    "subnet": "255.255.255.0",
    "gateway": "192.0.2.1",
    "preferred_dns": "192.0.2.53",
    "alternate_dns": "",
}
ADAPTER = f"Name : {INTERFACE}\n"
CAMPUS = ADAPTER + "State : connected\nSSID : Test Campus"
HOTSPOT = ADAPTER + "State : connected\nSSID : Test Hotspot"
DISCONNECTED = ADAPTER + "State : disconnected"
STATIC = "DHCP Enabled : No\nIP Address : 192.0.2.42"
AUTOMATIC = "DHCP Enabled : Yes\nIP Address : 198.51.100.4"


class DetectionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.config_polls: list[int] = []
        self.query = self.enterContext(patch.object(network, "run_netsh_command"))
        self.static = self.enterContext(patch.object(monitor, "set_static_ip"))
        self.dhcp = self.enterContext(patch.object(monitor, "set_dhcp_ip"))
        self.enterContext(patch.object(
            monitor, "load_or_create_config", return_value={"Test Campus": PROFILE}
        ))

    def poll(self, *readings: tuple[str | None, str | None]) -> None:
        """Each pair supplies WLAN and IP configuration output for one poll."""
        wlan = ["netsh", "wlan", "show", "interfaces"]
        config = ["netsh", "interface", "ip", "show", "config", f"name={INTERFACE}"]
        tick = 0

        def read(command: list[str]) -> str | None:
            if command == wlan:
                return readings[tick][0]
            if command == config:
                self.config_polls.append(tick + 1)
                return readings[tick][1]
            raise AssertionError(command)

        def advance(seconds: int) -> None:
            nonlocal tick
            tick += 1
            if tick >= len(readings):
                raise SystemExit

        self.query.side_effect = read
        with self.assertLogs(level="INFO") as logs, patch.object(
            monitor.time, "sleep", side_effect=advance
        ) as sleep:
            with self.assertRaises(SystemExit):
                monitor.monitor_ssid_loop(INTERFACE)
        self.assertNotIn("[MONITOR] Exception:", "\n".join(logs.output))
        self.assertEqual(sleep.call_args_list, [call(CHECK_INTERVAL)] * len(readings))
        self.assertEqual(self.query.call_args_list.count(call(wlan)), len(readings))
        for invocation in self.query.call_args_list:
            self.assertIn(invocation.args[0], (wlan, config))

    def test_failed_reads_preserve_last_confirmed_connection(self) -> None:
        self.poll(
            (CAMPUS, STATIC),
            (None, STATIC),
            ("", STATIC),
            (ADAPTER + "State : connected\nBSSID : 00:00:00:00:00:00", STATIC),
            (ADAPTER + "State : connected\nSSID : ", STATIC),
            (ADAPTER + "State : associating\nSSID : Test Hotspot", STATIC),
            (CAMPUS, AUTOMATIC),
        )
        self.dhcp.assert_not_called()
        self.static.assert_not_called()
        self.assertEqual(self.config_polls, [1])

    def test_disconnect_waits_and_same_network_reconnect_is_checked(self) -> None:
        self.poll((CAMPUS, STATIC), (DISCONNECTED, STATIC), (CAMPUS, AUTOMATIC))
        self.dhcp.assert_not_called()
        self.static.assert_called_once_with(INTERFACE, *PROFILE.values())

    def test_unconfirmed_ssid_never_authorizes_a_change(self) -> None:
        self.poll(
            (ADAPTER + "SSID : Test Hotspot", STATIC),
            (ADAPTER + "State : connected\nSSID count : 1", STATIC),
            (ADAPTER + "State : connected\nSSID : Test Campus\nSSID : Other", STATIC),
            (ADAPTER + "State : connecting\nSSID : Test Campus", AUTOMATIC),
            ("Name : Other\nState : connected\nSSID : Test Hotspot", STATIC),
        )
        self.dhcp.assert_not_called()
        self.static.assert_not_called()
        self.assertEqual(self.config_polls, [])

    def test_disconnected_adapter_ignores_stale_or_other_ssid(self) -> None:
        self.poll(
            (DISCONNECTED + "\nSSID : Stale", STATIC),
            (DISCONNECTED + "\nName : Other\nState : connected\nSSID : Other", STATIC),
        )
        self.dhcp.assert_not_called()
        self.static.assert_not_called()

    def test_uncertain_dhcp_read_waits_until_disabled_is_confirmed(self) -> None:
        self.poll(
            (HOTSPOT, None),
            (HOTSPOT, ""),
            (HOTSPOT, "DHCP Enabled : Unknown"),
            (HOTSPOT, "Other DHCP Enabled : No"),
            (HOTSPOT, "DHCP Enabled : No\nDHCP Enabled : Yes"),
            (HOTSPOT, STATIC),
            (HOTSPOT, STATIC),
        )
        self.dhcp.assert_called_once_with(INTERFACE)
        self.assertEqual(self.config_polls, [1, 2, 3, 4, 5, 6])
        self.static.assert_not_called()

    def test_dhcp_read_recovers_to_enabled_without_reset(self) -> None:
        self.poll((HOTSPOT, None), (HOTSPOT, AUTOMATIC))
        self.dhcp.assert_not_called()
        self.static.assert_not_called()
        self.assertEqual(self.config_polls, [1, 2])

    def test_confirmed_switch_after_detection_failure_still_uses_dhcp(self) -> None:
        self.poll((CAMPUS, STATIC), (None, STATIC), (HOTSPOT, STATIC))
        self.dhcp.assert_called_once_with(INTERFACE)
        self.assertEqual(self.config_polls, [1, 3])

    def test_failed_ip_query_waits_before_applying_static_profile(self) -> None:
        self.poll(
            (CAMPUS, None),
            (CAMPUS, ""),
            (CAMPUS, "IP Address : invalid"),
            (CAMPUS, STATIC),
        )
        self.static.assert_not_called()
        self.dhcp.assert_not_called()
        self.assertEqual(self.config_polls, [1, 2, 3, 4])

    def test_connection_changes_before_dhcp_read_recovers(self) -> None:
        self.poll((CAMPUS, STATIC), (HOTSPOT, None), (CAMPUS, AUTOMATIC))
        self.static.assert_called_once_with(INTERFACE, *PROFILE.values())
        self.dhcp.assert_not_called()

    def test_no_address_yet_on_confirmed_adapter_still_allows_static(self) -> None:
        self.poll((CAMPUS, "DHCP Enabled : Yes"))
        self.static.assert_called_once_with(INTERFACE, *PROFILE.values())
        self.dhcp.assert_not_called()
