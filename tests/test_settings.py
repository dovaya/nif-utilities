import tempfile
import unittest
from pathlib import Path

from nif_utilities.settings import Settings


class SettingsTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.path = Path(temporary.name) / "app.ini"

    def test_saved_settings_are_loaded(self):
        settings = Settings(r"C:\Mods\50% ä; #1 = [x]", True, r"D:\Backups")
        settings.save(self.path)
        self.assertEqual(Settings.load(self.path), settings)

        text = self.path.read_text(encoding="utf-8")
        self.path.write_text(text, encoding="utf-8-sig")  # as Notepad may save it
        self.assertEqual(Settings.load(self.path), settings)

    def test_missing_or_damaged_file_gives_defaults(self):
        self.assertEqual(Settings.load(self.path), Settings())
        for content in (b"", b"no section", b"\xff\xfe\x00", b"[Folders]\nuse_custom_backup = ?"):
            with self.subTest(content=content):
                self.path.write_bytes(content)
                self.assertEqual(Settings.load(self.path), Settings())

    def test_file_that_cannot_be_written_is_ignored(self):
        self.path.mkdir()
        Settings("x").save(self.path)
        self.assertEqual(Settings.load(self.path), Settings())


if __name__ == "__main__":
    unittest.main()
