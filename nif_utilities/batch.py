"""Run a tool on every NIF in a folder, with backups. Knows nothing of the window."""

import os
import re
import shutil
from datetime import datetime, timedelta
from pathlib import Path
from typing import NamedTuple

from nif_utilities.nif import NotSkyrimLE


CHANGED = "changed"
UNCHANGED = "unchanged"
SKIPPED = "skipped"
FAILED = "failed"

LABELS = {
    CHANGED: "Changed",
    UNCHANGED: "Already fine",
    SKIPPED: "Skipped",
    FAILED: "Failed",
}

BACKUP_NAME = re.compile(r"_backup_\d{8}_\d{6}$")


class FileResult(NamedTuple):
    path: Path  # relative to the folder
    status: str
    details: list[str]


def find_nifs(folder):
    """Return all NIFs under the folder, except those in our own backups."""
    paths = []
    for parent, folders, files in os.walk(folder):
        folders[:] = [name for name in folders if not BACKUP_NAME.search(name)]
        paths += [Path(parent, name) for name in files if name.lower().endswith(".nif")]
    return sorted(paths)


def new_backup_folder(folder, parent=None):
    """Return an unused path for a backup, next to the folder or in the parent.

    Does not create it. find_nifs recognizes the name, so backups are safe from
    later runs, even inside a folder that is processed.
    """
    folder = Path(folder)
    if not folder.name:
        raise ValueError("Please choose a folder, not a whole drive.")
    parent = folder.parent if parent is None else Path(parent)
    time = datetime.now()
    while True:
        path = parent / f"{folder.name}_backup_{time:%Y%m%d_%H%M%S}"
        if not path.exists():
            return path
        time += timedelta(seconds=1)


def _write(path, content):
    """Replace a file in one step, so a crash cannot leave half a NIF."""
    temporary = path.with_name(path.name + ".tmp")
    try:
        temporary.write_bytes(content)
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def summarize(counts, changed="changed"):
    """Describe a Counter of statuses."""
    return (
        f"{counts[CHANGED]} {changed}, {counts[UNCHANGED]} already fine, "
        f"{counts[SKIPPED]} skipped, {counts[FAILED]} failed."
    )


def _explain(error):
    if isinstance(error, PermissionError):
        return "Windows did not allow access. The file may be read-only or in use."
    if isinstance(error, OSError) and error.strerror:
        return error.strerror  # without the full path, which str(error) has
    return str(error) or type(error).__name__


def process_files(folder, paths, tool, options, backup_folder=None):
    """Run the tool on each path and yield a FileResult for it.

    Without a backup folder this is a preview: nothing is written. So no file
    can be changed without a backup.
    """
    for path in paths:
        relative = path.relative_to(folder)
        try:
            original = path.read_bytes()
            content, changes, notes = tool.process(original, **options)
            if changes and backup_folder is not None:
                copy = backup_folder / relative
                copy.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, copy)
                _write(path, content)
        except NotSkyrimLE as exc:
            yield FileResult(relative, SKIPPED, [f"Not a Skyrim LE file ({exc})"])
        except Exception as exc:  # one bad file must not stop the others
            yield FileResult(relative, FAILED, [f"{_explain(exc)} (file not changed)"])
        else:
            details = changes + [f"Note: {note}" for note in notes]
            yield FileResult(relative, CHANGED if changes else UNCHANGED, details)
