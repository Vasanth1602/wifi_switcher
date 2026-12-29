import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from switcher import profiles, web


class DashboardTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "profiles.json"
        config = patch.object(profiles, "CONFIG_FILE", str(self.path))
        config.start()
        self.addCleanup(config.stop)
        self.client = web.app.test_client()
        self.form = dict(ssid="Office", ip="10.0.0.2", subnet="255.255.255.0",
                         gateway="10.0.0.1", preferred_dns="1.1.1.1")

    def test_dashboard_assets(self):
        page = self.client.get("/")
        self.assertEqual(page.status_code, 200)
        for path in ("/static/css/style.css", "/static/js/script.js"):
            self.assertIn(path, page.get_data(as_text=True))
            with self.client.get(path) as response:
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.data)

    def test_profile_lifecycle(self):
        result = self.client.post("/submit", data=self.form, follow_redirects=True)
        self.assertIn(b"Configuration saved successfully", result.data)
        self.assertIn(b"Office", result.data)
        self.assertEqual(profiles.load_or_create_config()["Office"]["alternate_dns"], "")
        self.form["ip"] = "10.0.0.3"
        self.client.post("/submit", data=self.form)
        self.assertEqual(profiles.load_or_create_config()["Office"]["ip"], "10.0.0.3")
        self.client.post("/delete", data={"ssid": "Office"})
        self.assertEqual(profiles.load_or_create_config(), {})

    def test_invalid_ip_does_not_write(self):
        with self.assertLogs(level="WARNING"):
            response = self.client.post("/submit", data=dict(self.form, ip="999.0.0.1"))
        self.assertEqual(response.status_code, 400)
        self.assertFalse(self.path.exists())

    def test_fallback_port_used_by_browser(self):
        with patch.object(web, "active_port", 5000), patch.object(
            web, "is_port_free", side_effect=[False, True]
        ), patch.object(web.app, "run") as run, patch.object(web.webbrowser, "open") as browse:
            web.start_flask_app()
            web.open_browser()
            self.assertEqual(run.call_args.kwargs["port"], 5001)
            browse.assert_called_once_with("http://127.0.0.1:5001/")
