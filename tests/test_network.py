"""NET-01 regression tests. No Windows commands are executed."""

import subprocess
import unittest
from unittest.mock import Mock, patch

from switcher import network


INTERFACE = "Test Wi-Fi"
ADDRESS = ("192.0.2.42", "255.255.255.0", "192.0.2.1")
PREFERRED = "192.0.2.53"
ALTERNATE = "192.0.2.54"
STATIC_ARGS = (INTERFACE, *ADDRESS, PREFERRED)
NETSH = ["netsh", "interface", "ip"]
STATIC_COMMANDS = [
    NETSH + ["set", "address", INTERFACE, "static", *ADDRESS],
    NETSH + ["set", "dns", INTERFACE, "static", PREFERRED, "primary"],
    NETSH + ["add", "dns", INTERFACE, ALTERNATE, "index=2"],
]
DHCP_COMMANDS = [
    NETSH + ["set", "address", INTERFACE, "dhcp"],
    NETSH + ["set", "dns", INTERFACE, "dhcp"],
]


class NetworkCommandTests(unittest.TestCase):
    def setUp(self) -> None:
        runner = patch.object(network.subprocess, "run")
        self.run: Mock = runner.start()
        self.addCleanup(runner.stop)
        self.run.return_value = subprocess.CompletedProcess([], 0, stdout="", stderr="")

    def assert_commands(self, expected: list[list[str]]) -> None:
        self.assertEqual([call.args[0] for call in self.run.call_args_list], expected)
        for call in self.run.call_args_list:
            self.assertTrue(call.kwargs["check"])

    def test_query_still_returns_adapter_data(self) -> None:
        self.run.return_value.stdout = "Name : Test Wi-Fi\nState : connected\nSSID : Test Campus\n"
        self.assertEqual(network.get_connected_ssid(), "Test Campus")

    def test_silent_static_success_sets_both_dns_servers(self) -> None:
        success = network.set_static_ip(*STATIC_ARGS, ALTERNATE)
        self.assert_commands(STATIC_COMMANDS)
        self.assertIs(success, True)

    def test_silent_dhcp_success_restores_automatic_dns(self) -> None:
        success = network.set_dhcp_ip(INTERFACE)
        self.assert_commands(DHCP_COMMANDS)
        self.assertIs(success, True)

    def test_static_without_alternate_dns_accepts_nonempty_output(self) -> None:
        self.run.return_value.stdout = "Ok.\n"
        self.assertIs(network.set_static_ip(*STATIC_ARGS, ""), True)
        self.assert_commands(STATIC_COMMANDS[:2])

    def test_nonzero_exit_stops_at_failed_step(self) -> None:
        for setter, args, commands in [
            (network.set_static_ip, (*STATIC_ARGS, ALTERNATE), STATIC_COMMANDS),
            (network.set_dhcp_ip, (INTERFACE,), DHCP_COMMANDS),
        ]:
            for index, command in enumerate(commands):
                with self.subTest(command=command):
                    self.run.reset_mock()
                    error = subprocess.CalledProcessError(1, command, output="Failed")
                    self.run.side_effect = [self.run.return_value] * index + [error]
                    with self.assertLogs(level="ERROR"):
                        self.assertIs(setter(*args), False)
                    self.assert_commands(commands[:index + 1])

    def test_launch_error_stops_before_dns(self) -> None:
        self.run.side_effect = OSError("Cannot launch netsh")
        with self.assertLogs(level="ERROR"):
            self.assertIs(network.set_dhcp_ip(INTERFACE), False)
        self.assert_commands(DHCP_COMMANDS[:1])
