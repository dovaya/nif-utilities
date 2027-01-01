"""Write what each run did to a text file next to the app."""

import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

from nif_utilities import batch


LOG_NAME = "NifUtilities_log.txt"
HEADER = "Nif Utilities by dovaya"
WIDTH = 70


def log_path():
    if getattr(sys, "frozen", False):  # running as NifUtilities.exe
        return Path(sys.executable).with_name(LOG_NAME)
    return Path(__file__).parents[1] / LOG_NAME


class RunLog:
    """The log of one run, added to the end of the log of earlier runs.

    Every line is written at once, so the log is right even if the app is closed
    halfway.
    """

    def __init__(self, path, folder, tool, options, backup_folder, total):
        self.total = total
        self.backup_folder = backup_folder
        self.counts = Counter()
        try:
            self.file = path.open("a", 1, encoding="utf-8", errors="backslashreplace")
        except OSError as exc:
            raise OSError(
                f"The log file cannot be written to the application folder ({exc.strerror}). "
                "No files were modified. Move the application to another folder, such "
                "as Documents."
            ) from exc

        if self.file.tell():
            self._lines("", "")  # space after the previous run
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
