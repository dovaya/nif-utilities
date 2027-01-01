"""Where the app keeps its own files."""

import sys
from pathlib import Path


def app_folder():
    """Return the folder of NifUtilities.exe, or of the source code."""
    if getattr(sys, "frozen", False):  # running as NifUtilities.exe
        return Path(sys.executable).parent
    return Path(__file__).parents[1]
