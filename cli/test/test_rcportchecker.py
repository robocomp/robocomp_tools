import os
import tempfile
import unittest
from unittest import mock

from typer.testing import CliRunner

from rcportchecker.main import app

runner = CliRunner()

CONFIG = """# Endpoints
CameraSimple.Endpoints=tcp -p 10001
LaserProxy = laser:tcp -h localhost -p 10003
"""


class TestRCPortChecker(unittest.TestCase):

    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.robocomp_dir = os.path.join(self.tmp_dir.name, "robocomp")
        etc_dir = os.path.join(self.robocomp_dir, "components", "camera", "etc")
        os.makedirs(etc_dir)
        with open(os.path.join(etc_dir, "config"), "w") as config_file:
            config_file.write(CONFIG)

    def tearDown(self):
        self.tmp_dir.cleanup()

    def test_ports(self):
        result = runner.invoke(app, ["ports", "--path", self.robocomp_dir, "--all"])
        self.assertEqual(result.exit_code, 0, result.output)
        self.assertIn("10001", result.output)

    def test_fix_with_path(self):
        result = runner.invoke(app, ["fix", "--path", self.robocomp_dir])
        self.assertIsNone(result.exception, result.output)
        self.assertEqual(result.exit_code, 0, result.output)

    def test_fix_with_default_path(self):
        with mock.patch.dict(os.environ, {"HOME": self.tmp_dir.name}):
            result = runner.invoke(app, ["fix"])
        self.assertIsNone(result.exception, result.output)
        self.assertEqual(result.exit_code, 0, result.output)


if __name__ == '__main__':
    unittest.main()
