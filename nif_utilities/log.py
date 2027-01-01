"""Write what each run did to its own text file, in a folder next to the app."""

import sys
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

from nif_utilities import batch


LOG_FOLDER = "Logs"
HEADER = "Nif Utilities by dovaya"
WIDTH = 70


def new_log_path():
    """Return an unused path for the log of a run. Does not create it."""
    if getattr(sys, "frozen", False):  # running as NifUtilities.exe
        app_folder = Path(sys.executable).parent
    else:
        app_folder = Path(__file__).parents[1]
    time = datetime.now()
    while True:
        path = app_folder / LOG_FOLDER / f"NifUtilities_{time:%Y%m%d_%H%M%S}.txt"
        if not path.exists():
            return path
        time += timedelta(seconds=1)


class RunLog:
    """The log of one run.

    Every line is written at once, so the log is right even if the app is closed
    halfway.
    """

    def __init__(self, path, folder, tool, options, backup_folder, total):
        self.total = total
        self.backup_folder = backup_folder
        self.counts = Counter()
        try:
            path.parent.mkdir(exist_ok=True)
            self.file = path.open("x", 1, encoding="utf-8", errors="backslashreplace")
        except OSError as exc:
            raise OSError(
                f"The log file cannot be written to the application folder ({exc.strerror}). "
                "No files were modified. Move the application to another folder, such "
                "as Documents."
            ) from exc

        self._lines("=" * WIDTH, HEADER, tool.name, "=" * WIDTH, "")
        self._fields({
            "Started": self._now(),
            "Folder": folder,
            "NIF files": f"{total} (including subfolders)",
        })
        if tool.options:
            self._title("Settings")
            for option in tool.options:  # not aligned, because the labels can be long
                self._lines(f"{option.label}: {self._setting(options[option.key])}")
        self._title("Files")

    @staticmethod
    def _now():
        return f"{datetime.now():%Y-%m-%d %H:%M:%S}"

    @staticmethod
    def _setting(value):
        if isinstance(value, bool):
            return "Yes" if value else "No"
        return value

    def _lines(self, *lines):
        for line in lines:
            self.file.write(f"{line}\n")

    def _title(self, title):
        self._lines("", title, "-" * WIDTH)

    def _fields(self, fields):
        """Write names and values, with the values below each other."""
        width = max(map(len, fields)) + 2
        for name, value in fields.items():
            self._lines(f"{name + ':':<{width}}{value}")

    def add(self, result):
        self.counts[result.status] += 1
        self._lines(f"[{batch.LABELS[result.status].upper()}] {result.path}")
        self._lines(*(f"    {detail}" for detail in result.details))

    def __enter__(self):
        return self

    def __exit__(self, *_):
        with self.file:
            self._title("Summary")
            fields = {label: self.counts[status] for status, label in batch.LABELS.items()}
            done = self.counts.total()
            if done < self.total:
                fields["Not processed"] = f"{self.total - done} (canceled)"
            fields["Finished"] = self._now()
            if self.counts[batch.CHANGED]:
                fields["Backup"] = self.backup_folder
            self._fields(fields)
