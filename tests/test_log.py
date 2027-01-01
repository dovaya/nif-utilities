import tempfile
import unittest
from pathlib import Path
from unittest import mock

from nif_utilities import batch
from nif_utilities.log import LOG_NAME, RunLog, log_path
from nif_utilities.tools.hair_transparency import TOOL


class RunLogTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.path = Path(temporary.name) / LOG_NAME
        self.folder = Path(temporary.name) / "meshes"
        self.backup = Path(temporary.name) / "meshes_backup"

    def write(self, results, total):
        options = {"threshold": 40, "force": True}
        with RunLog(self.path, self.folder, TOOL, options, self.backup, total) as log:
            for result in results:
                log.add(result)
        return self.path.read_text(encoding="utf-8")

    def test_runs_are_added_to_one_log(self):
        text = self.write(
            [
                batch.FileResult(Path("ä.nif"), batch.CHANGED, ["Hair: flags 1 -> 2"]),
                batch.FileResult(Path("b.nif"), batch.FAILED, ["broken"]),
            ],
            total=2,
        )
        line = "=" * 70
        self.assertTrue(
            text.startswith(f"{line}\nNif Utilities by dovaya\nFix see-through hair\n{line}\n")
        )
        for part in (
            str(self.folder),
            "[CHANGED] ä.nif\n    Hair: flags 1 -> 2\n[FAILED] b.nif\n    broken\n",
            str(self.backup),
        ):
            self.assertIn(part, text)
        self.assertNotIn("Not processed", text)

        later = self.write([], total=3)
        self.assertTrue(later.startswith(text))
        self.assertRegex(later[len(text):], r"Not processed: +3 \(the run was stopped\)")

    def test_log_is_next_to_the_exe(self):
        exe = self.path.with_name("NifUtilities.exe")
        with mock.patch("sys.frozen", True, create=True), mock.patch("sys.executable", str(exe)):
            self.assertEqual(log_path(), self.path)


if __name__ == "__main__":
    unittest.main()
