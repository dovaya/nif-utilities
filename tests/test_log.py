import tempfile
import unittest
from pathlib import Path

from nif_utilities import batch
from nif_utilities.log import LOG_NAME, RunLog
from nif_utilities.tools.hair_transparency import TOOL


class RunLogTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name) / "meshes"
        self.folder.mkdir()

    def write(self, results, total):
        backup = self.folder.with_name("meshes_backup_1")
        options = {"threshold": 40, "force": True}
        with RunLog(self.folder, TOOL, options, backup, total) as log:
            for result in results:
                log.add(result)
        return (self.folder / LOG_NAME).read_text(encoding="utf-8")

    def test_runs_are_added_to_one_log(self):
        text = self.write(
            [
                batch.FileResult(Path("ä.nif"), batch.CHANGED, ["Hair: flags 1 -> 2"]),
                batch.FileResult(Path("b.nif"), batch.FAILED, ["broken"]),
            ],
            total=2,
        )
        for line in (
            "Alpha threshold: 40",
            "Changed: ä.nif\n    Hair: flags 1 -> 2",
            "Failed: b.nif\n    broken",
            "1 changed, 0 already fine, 0 skipped, 1 failed.",
            "Originals saved in meshes_backup_1,",
        ):
            self.assertIn(line, text)
        self.assertNotIn("Stopped", text)
        self.assertNotIn(str(self.folder.parent), text)  # it may contain the user's name

        later = self.write([], total=3)
        self.assertTrue(later.startswith(text))
        self.assertIn("Stopped after 0 of 3 files.", later)


if __name__ == "__main__":
    unittest.main()
