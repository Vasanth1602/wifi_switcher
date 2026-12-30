import unittest
from unittest.mock import Mock, patch

from switcher import monitor, network, startup, tray
from switcher.settings import ICON_PATH


class WindowsTests(unittest.TestCase):
    @patch.object(network, "run_netsh_command")
    def test_adapter_and_ssid(self, command):
        command.return_value = "Name : Wi-Fi\nState : connected\nBSSID : ignored\nSSID : Office"
        self.assertEqual(network.get_wifi_interface_name(), "Wi-Fi")
        self.assertEqual(network.get_connected_ssid(), "Office")

    @patch.object(monitor.time, "sleep", side_effect=[None, None, SystemExit])
    @patch.object(monitor, "get_connected_ssid", side_effect=["Office", "Office", "Home"])
    @patch.object(monitor, "load_or_create_config")
    @patch.object(monitor, "get_current_ip", return_value=None)
    @patch.object(monitor, "is_dhcp_enabled", return_value=False)
    @patch.object(monitor, "set_static_ip")
    @patch.object(monitor, "set_dhcp_ip")
    def test_network_transitions(self, dhcp, static, enabled, current, load, ssid, sleep):
        load.return_value = {"Office": dict(
            ip="10.0.0.2", subnet="255.255.255.0", gateway="10.0.0.1",
            preferred_dns="1.1.1.1", alternate_dns=""
        )}
        with self.assertRaises(SystemExit):
            monitor.monitor_ssid_loop("Wi-Fi")
        static.assert_called_once_with(
            "Wi-Fi", "10.0.0.2", "255.255.255.0", "10.0.0.1", "1.1.1.1", ""
        )
        dhcp.assert_called_once_with("Wi-Fi")
        self.assertEqual(sleep.call_count, 3)

    @patch.object(startup, "is_scheduled_task_created", return_value=True)
    @patch.object(startup, "create_scheduled_task")
    def test_existing_task_is_preserved(self, create, exists):
        startup.ensure_startup_task()
        create.assert_not_called()

    @patch.object(tray, "Icon")
    def test_tray_dashboard_action(self, icon):
        self.assertTrue(ICON_PATH.is_file())
        browse = Mock()
        tray.start_tray_icon(browse)
        menu = icon.call_args.args[3]
        menu.items[1](icon.return_value)
        browse.assert_called_once_with()
        icon.call_args.args[1].close()
