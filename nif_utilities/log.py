"""Write what a run did to a text file in the processed folder."""

from collections import Counter
from datetime import datetime

from nif_utilities import batch


LOG_NAME = "NifUtilities_log.txt"


class RunLog:
    """The log of one run, added to the end of the log of earlier runs.

    Every line is written at once, so the log is right even if the app is closed
    halfway. It has no full paths, because these often contain the name of the
    user, and people may share the folder as a mod.
    """

    def __init__(self, folder, tool, options, backup_folder, total):
        self.total = total
        self.backup_folder = backup_folder
        self.counts = Counter()
        path = folder / LOG_NAME
        try:
            self.file = path.open("a", 1, encoding="utf-8", errors="backslashreplace")
        except OSError as exc:
            raise OSError(
                f"Could not write {LOG_NAME} ({exc.strerror}), so nothing was changed."
            ) from exc
        self._line("=" * 70)
        self._line(f"{datetime.now():%Y-%m-%d %H:%M:%S}  {tool.name}")
        self._line(f"Folder: {folder.name}")
        for option in tool.options:
            value = options[option.key]
            if isinstance(value, bool):
                value = "yes" if value else "no"
            self._line(f"{option.label}: {value}")
        self._line()

    def _line(self, text=""):
        self.file.write(text + "\n")

    def add(self, result):
        self.counts[result.status] += 1
        self._line(f"{batch.LABELS[result.status]}: {result.path}")
        for detail in result.details:
            self._line(f"    {detail}")

    def __enter__(self):
        return self

    def __exit__(self, *_):
        with self.file:
            self._line()
            if self.counts.total() < self.total:
                self._line(f"Stopped after {self.counts.total()} of {self.total} files.")
            self._line(batch.summarize(self.counts))
            if self.counts[batch.CHANGED]:
                self._line(
                    f"Originals saved in {self.backup_folder.name}, next to this folder."
                )
            self._line()
