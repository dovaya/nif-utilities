import gc
import sys
import tempfile
import time
import tkinter as tk
import unittest
from pathlib import Path
from unittest import mock

from nif_utilities.gui import App, remove_logo
from nif_utilities.tools import TOOLS
from nif_utilities.tools.base import Result, Tool
from tests.sample_nif import HAIR_TINT, make_nif
from tests.test_batch import BROKEN, FIXED

OTHER_TOOL = Tool("Other", "Does nothing.", lambda data: Result(data, [], []))


class GuiTest(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"no display: {exc}")
        self.addCleanup(self.close_window)
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name) / "meshes"
        self.folder.mkdir()
        self.nif = self.folder / "hair.nif"
        self.nif.write_bytes(BROKEN)
        self.log = self.folder.with_name("log.txt")
        patch = mock.patch("nif_utilities.gui.new_log_path", return_value=self.log)
        patch.start()
        self.addCleanup(patch.stop)
        patch = mock.patch(
            "nif_utilities.gui.settings_path", return_value=self.folder.with_name("app.ini")
        )
        patch.start()
        self.addCleanup(patch.stop)

    def close_window(self):
        self.root.destroy()
        del self.root
        gc.collect()  # Tk crashes if the thread of a later test does this

    def finish(self, app):
        deadline = time.monotonic() + 10
        while app.running and time.monotonic() < deadline:
            self.root.update()
            time.sleep(0.01)
        self.assertFalse(app.running)

    def test_preview_then_fix(self):
        app = App(self.root)
        app.folder.set(f'"{self.folder}"')
        app.preview_button.invoke()
        self.finish(app)
        self.assertIn("1 to be modified", app.status.get())
        self.assertEqual(self.nif.read_bytes(), BROKEN)
        self.assertFalse(self.log.exists())

        app.run_button.invoke()
        self.finish(app)
        self.assertIn("1 modified", app.status.get())
        self.assertIn("Backup:", app.status.get())
        self.assertEqual(self.nif.read_bytes(), FIXED)
        self.assertIn("[MODIFIED] hair.nif", self.log.read_text(encoding="utf-8"))

    def test_custom_backup_folder(self):
        app = App(self.root)
        app.folder.set(str(self.folder))
        self.assertEqual(str(app.backup_entry["state"]), "disabled")
        app.backup_box.invoke()
        self.assertEqual(str(app.backup_entry["state"]), "normal")
        with mock.patch("nif_utilities.gui.messagebox.showwarning") as warning:
            app.run_button.invoke()
            app.backup_parent.set(str(self.nif))  # a file, not a folder
            app.run_button.invoke()
            self.assertEqual(warning.call_count, 2)
        self.assertEqual(self.nif.read_bytes(), BROKEN)

        backups = self.folder.with_name("my") / "backups"
        app.backup_parent.set(str(backups))
        app.run_button.invoke()
        self.assertEqual(str(app.backup_entry["state"]), "disabled")
        self.finish(app)
        self.assertEqual(str(app.backup_entry["state"]), "normal")
        self.assertEqual(self.nif.read_bytes(), FIXED)
        (saved,) = backups.glob("meshes_backup_*/hair.nif")
        self.assertEqual(saved.read_bytes(), BROKEN)
        self.assertEqual(list(self.folder.parent.glob("meshes_backup_*")), [])

    def test_folders_are_remembered(self):
        app = App(self.root)
        app.folder.set(f'"{self.folder}"')
        app.backup_box.invoke()
        app.backup_parent.set(str(self.folder.parent))
        app.preview_button.invoke()
        self.finish(app)

        restarted = App(self.root)
        self.assertEqual(restarted.folder.get(), str(self.folder))
        self.assertTrue(restarted.custom_backup.get())
        self.assertEqual(restarted.backup_parent.get(), str(self.folder.parent))
        self.assertEqual(str(restarted.backup_entry["state"]), "normal")

    def test_nothing_is_changed_without_a_log(self):
        self.log.mkdir()  # makes it impossible to write the log
        app = App(self.root)
        app.folder.set(str(self.folder))
        app.run_button.invoke()
        with mock.patch("nif_utilities.gui.messagebox.showerror") as error:
            self.finish(app)
        self.assertIn("No files were modified", error.call_args.args[1])
        self.assertEqual(self.nif.read_bytes(), BROKEN)

    def test_force_threshold(self):
        app = App(self.root)
        app.option_values["force"].set(True)
        app.folder.set(str(self.folder))
        app.run_button.invoke()
        self.finish(app)
        self.assertEqual(
            self.nif.read_bytes(), make_nif([("Hair", HAIR_TINT, 0, (4844, 40))])
        )

    @unittest.skipUnless(sys.platform == "win32", "only Windows shows the logo of Tk")
    def test_logo_is_replaced(self):
        import ctypes

        App(self.root)
        remove_logo(self.root)
        get_icon = ctypes.WinDLL("user32").SendMessageW
        get_icon.restype = ctypes.c_void_p
        frame = ctypes.c_void_p(int(self.root.wm_frame(), 16))
        small, big = (get_icon(frame, 0x007F, size, 0) for size in (0, 1))  # WM_GETICON
        self.assertTrue(small and big and small != big)

    def test_bad_input_is_explained(self):
        app = App(self.root)
        with mock.patch("nif_utilities.gui.messagebox.showwarning") as warning:
            app.run_button.invoke()
            self.assertIn("existing folder", warning.call_args.args[1])
            app.folder.set(str(self.folder))
            app.option_values["threshold"].set("300")
            app.run_button.invoke()
            self.assertIn("from 1 to 255", warning.call_args.args[1])
            app.option_values["threshold"].set("")
            app.run_button.invoke()
            self.assertEqual(warning.call_count, 3)
        self.assertEqual(self.nif.read_bytes(), BROKEN)

    def test_switching_tools(self):
        app = App(self.root, [*TOOLS, OTHER_TOOL])
        app.tool_picker.current(len(TOOLS))
        app.tool_picker.event_generate("<<ComboboxSelected>>")
        self.assertIs(app.tool, OTHER_TOOL)
        self.assertEqual(app.option_values, {})
        app.folder.set(str(self.folder))
        app.run_button.invoke()
        self.finish(app)
        self.assertIn("1 unchanged", app.status.get())


if __name__ == "__main__":
    unittest.main()
