import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import src.larkcli as larkcli


class TestLarkCli(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tempdir.cleanup)
        self.config_dir = Path(self.tempdir.name) / ".larkcli"
        self.config_file = self.config_dir / "config.json"
        patcher_dir = patch.object(larkcli, "CONFIG_DIR", self.config_dir)
        patcher_file = patch.object(larkcli, "CONFIG_FILE", self.config_file)
        self.addCleanup(patcher_dir.stop)
        self.addCleanup(patcher_file.stop)
        patcher_dir.start()
        patcher_file.start()

    def test_set_get_list_delete_config(self):
        result = larkcli.main(["config", "set", "app_id", "abc123"])
        self.assertEqual(result, 0)

        value = larkcli.get_config_value("app_id")
        self.assertEqual(value, "abc123")

        output = self._capture_stdout(["config", "list"])
        self.assertIn("app_id=abc123", output)

        result = larkcli.main(["config", "delete", "app_id"])
        self.assertEqual(result, 0)

        result = larkcli.main(["config", "get", "app_id"])
        self.assertEqual(result, 1)

    def test_get_uses_env_when_missing(self):
        with patch.dict(os.environ, {"LARK_APP_ID": "env-abc"}, clear=False):
            self.assertEqual(larkcli.get_config_value("app_id"), "env-abc")
            self.assertEqual(larkcli.main(["config", "get", "app_id"]), 0)

    def test_validate_required_keys(self):
        larkcli.set_config_value("app_id", "abc123")
        valid, missing = larkcli.validate_config()
        self.assertFalse(valid)
        self.assertIn("app_secret", missing)

        larkcli.set_config_value("app_secret", "secret-value")
        valid, missing = larkcli.validate_config()
        self.assertTrue(valid)
        self.assertEqual(missing, [])

    def test_validate_main_exits_nonzero_when_missing(self):
        larkcli.set_config_value("app_id", "abc123")
        result = larkcli.main(["config", "validate"])
        self.assertEqual(result, 1)

    def test_export_import_clear_config(self):
        larkcli.set_config_value("app_id", "abc123")
        larkcli.set_config_value("app_secret", "secret-value")

        export_path = Path(self.tempdir.name) / "backup.json"
        larkcli.export_config(export_path)
        self.assertTrue(export_path.exists())

        larkcli.clear_config()
        self.assertEqual(larkcli.list_config_values(), {})

        larkcli.import_config(export_path)
        self.assertEqual(larkcli.get_config_value("app_id"), "abc123")
        self.assertEqual(larkcli.get_config_value("app_secret"), "secret-value")

    def test_show_config_path(self):
        output = self._capture_stdout(["config", "show"])
        self.assertIn("Config file:", output)

    def _capture_stdout(self, argv):
        from io import StringIO

        stream = StringIO()
        with patch("sys.stdout", stream):
            larkcli.main(argv)
        return stream.getvalue()


if __name__ == "__main__":
    unittest.main()
