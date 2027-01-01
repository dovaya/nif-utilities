import tempfile
import time
import tkinter as tk
import unittest
from pathlib import Path
from unittest import mock

from nif_utilities.gui import App
from nif_utilities.tools import TOOLS
from nif_utilities.tools.base import Result, Tool
from tests.test_batch import BROKEN, FIXED

OTHER_TOOL = Tool("Other", "Does nothing.", "Do nothing", lambda data: Result(data, [], []))


class GuiTest(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"no display: {exc}")
        self.addCleanup(self.root.destroy)
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name) / "meshes"
        self.folder.mkdir()
        self.nif = self.folder / "hair.nif"
        self.nif.write_bytes(BROKEN)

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
        self.assertIn("1 would change", app.status.get())
        self.assertEqual(self.nif.read_bytes(), BROKEN)

        app.run_button.invoke()
        self.finish(app)
        self.assertIn("1 changed", app.status.get())
        self.assertIn("Originals saved in", app.status.get())
        self.assertEqual(self.nif.read_bytes(), FIXED)

    def test_bad_input_is_explained(self):
        app = App(self.root)
        with mock.patch("nif_utilities.gui.messagebox.showwarning") as warning:
            app.run_button.invoke()
            self.assertIn("choose the folder", warning.call_args.args[1])
            app.folder.set(str(self.folder))
            app.option_values["threshold"].set("300")
            app.run_button.invoke()
            self.assertIn("from 1 to 255", warning.call_args.args[1])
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
        self.assertIn("1 already fine", app.status.get())


if __name__ == "__main__":
    unittest.main()
