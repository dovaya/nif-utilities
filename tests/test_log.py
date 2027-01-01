import tempfile
import unittest
from pathlib import Path
from unittest import mock

from nif_utilities import batch
from nif_utilities.log import RunLog, new_log_path
from nif_utilities.tools.hair_transparency import TOOL


class RunLogTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.path = Path(temporary.name) / "Logs" / "run.txt"
        self.folder = Path(temporary.name) / "meshes"
        self.backup = Path(temporary.name) / "meshes_backup"

    def write(self, results, total):
        options = {"threshold": 40, "force": True}
        with RunLog(self.path, self.folder, TOOL, options, self.backup, total) as log:
            for result in results:
                log.add(result)
        return self.path.read_text(encoding="utf-8")

    def test_completed_run(self):
        text = self.write(
            [
                batch.FileResult(Path("ä.nif"), batch.CHANGED, ["Hair: flags 1 -> 2"]),
                batch.FileResult(Path("b.nif"), batch.FAILED, ["broken"]),
            ],
            total=2,
        )
        line = "=" * 70
        self.assertTrue(
            text.startswith(f"{line}\nNif Utilities by dovaya\nHair Transparency Fix\n{line}\n")
        )
        for part in (
            str(self.folder),
            "[MODIFIED] ä.nif\n    Hair: flags 1 -> 2\n[FAILED] b.nif\n    broken\n",
            str(self.backup),
        ):
            self.assertIn(part, text)
        self.assertNotIn("Not processed", text)

    def test_canceled_run(self):
        self.assertRegex(self.write([], total=3), r"Not processed: +3 \(canceled\)")

    def test_each_run_has_its_own_log_next_to_the_exe(self):
        exe = self.folder.with_name("NifUtilities.exe")
        with mock.patch("sys.frozen", True, create=True), mock.patch("sys.executable", str(exe)):
            first = new_log_path()
            first.parent.mkdir()
            first.touch()
            second = new_log_path()
        for path in (first, second):
            self.assertEqual(path.parent, exe.with_name("Logs"))
            self.assertRegex(path.name, r"^NifUtilities_\d{8}_\d{6}\.txt$")
        self.assertNotEqual(first, second)


if __name__ == "__main__":
    unittest.main()
