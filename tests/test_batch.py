import tempfile
import unittest
from pathlib import Path

from nif_utilities import batch
from nif_utilities.tools.hair_transparency import TOOL
from tests.sample_nif import HAIR_TINT, make_nif

BROKEN = make_nif([("Hair", HAIR_TINT, 0, (4845, 128))])
FIXED = make_nif([("Hair", HAIR_TINT, 0, (4844, 128))])


class BatchTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name).resolve() / "meshes"
        self.files = {
            "a.nif": BROKEN,
            "sub/B.NIF": BROKEN,
            "fixed.nif": FIXED,
            "fallout.nif": make_nif([("Hair", HAIR_TINT, 0, (4845, 128))], stream=130),
            "cut.nif": BROKEN[:-4],
            "other.txt": b"text",
        }
        for name, content in self.files.items():
            path = self.folder / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)

    def run_tool(self, folder, backup_folder=None):
        paths = batch.find_nifs(folder)
        results = batch.process_files(folder, paths, TOOL, {}, backup_folder)
        return {result.path.as_posix(): result.status for result in results}

    def read(self, folder):
        return {
            path.relative_to(folder).as_posix(): path.read_bytes()
            for path in folder.rglob("*") if path.is_file()
        }

    def test_preview_writes_nothing(self):
        statuses = self.run_tool(self.folder)
        self.assertEqual(statuses, {
            "a.nif": batch.CHANGED,
            "sub/B.NIF": batch.CHANGED,
            "fixed.nif": batch.UNCHANGED,
            "fallout.nif": batch.SKIPPED,
            "cut.nif": batch.FAILED,
        })
        self.assertEqual(self.read(self.folder.parent / "meshes"), self.files)
        self.assertEqual(list(self.folder.parent.iterdir()), [self.folder])

    def test_changed_files_are_backed_up(self):
        backup = batch.new_backup_folder(self.folder)
        self.run_tool(self.folder, backup)
        self.assertEqual(
            self.read(self.folder), {**self.files, "a.nif": FIXED, "sub/B.NIF": FIXED}
        )
        self.assertEqual(self.read(backup), {"a.nif": BROKEN, "sub/B.NIF": BROKEN})

        # A later run on the parent folder must not "fix" the backups.
        self.assertNotIn(batch.CHANGED, self.run_tool(self.folder.parent).values())

    def test_backups_inside_the_folder_are_left_alone(self):
        backup = batch.new_backup_folder(self.folder, self.folder / "backups")
        self.assertEqual(backup.parent, self.folder / "backups")
        self.run_tool(self.folder, backup)
        self.assertNotEqual(batch.new_backup_folder(self.folder, backup.parent), backup)
        self.assertNotIn(batch.CHANGED, self.run_tool(self.folder).values())
        self.assertEqual(self.read(backup), {"a.nif": BROKEN, "sub/B.NIF": BROKEN})

    def test_no_backup_means_no_change(self):
        backup = batch.new_backup_folder(self.folder)
        backup.write_text("a file is in the way")
        self.assertNotIn(batch.CHANGED, self.run_tool(self.folder, backup).values())
        self.assertEqual(self.read(self.folder), self.files)

    def test_whole_drive_is_refused(self):
        with self.assertRaises(ValueError):
            batch.new_backup_folder(Path(self.folder.anchor))


if __name__ == "__main__":
    unittest.main()
