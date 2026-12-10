# Tests for setup/: the generated Gitea config and the per-OS download name. No network, no server.
import unittest
from unittest import mock

from setup import gitea, instances


class ConfigTest(unittest.TestCase):
    def test_config_is_local_only_and_installed(self) -> None:
        text = gitea.config_text(instances.instance("v28.0.0"))
        for line in ("HTTP_ADDR = 127.0.0.1", "HTTP_PORT = 3201", "DISABLE_SSH = true", "SSH_CREATE_AUTHORIZED_KEYS_FILE = false", "INSTALL_LOCK = true",
                     "DB_TYPE = sqlite3", "DISABLE_REGISTRATION = true"):
            self.assertIn(line, text)
        self.assertIn("data-r1", text)

    def test_second_release_uses_its_own_port_and_folder(self) -> None:
        text = gitea.config_text(instances.instance("v28.4.0"))
        self.assertIn("HTTP_PORT = 3202", text)
        self.assertIn("data-r2", text)
        self.assertNotIn("data-r1", text)

    def test_unknown_release_is_refused(self) -> None:
        with self.assertRaises(SystemExit):
            instances.instance("v1.0.0")


class AssetNameTest(unittest.TestCase):
    def test_name_per_operating_system(self) -> None:
        with mock.patch("setup.instances.platform.machine", return_value="AMD64"):
            for platform_name, expected in (("win32", "gitea-28.0.0-windows-amd64.exe"),
                                            ("linux", "gitea-28.0.0-linux-amd64"),
                                            ("darwin", "gitea-28.0.0-darwin-amd64")):
                with mock.patch("setup.instances.sys.platform", platform_name):
                    self.assertEqual(instances.asset_name("v28.0.0"), expected)

    def test_apple_silicon_uses_the_arm64_file(self) -> None:
        with mock.patch("setup.instances.platform.machine", return_value="arm64"), mock.patch("setup.instances.sys.platform", "darwin"):
            self.assertEqual(instances.asset_name("v28.4.0"), "gitea-28.4.0-darwin-arm64")


if __name__ == "__main__":
    unittest.main()
