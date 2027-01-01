"""Remember the last used folders in an INI file next to the app."""

import configparser
from dataclasses import asdict, dataclass

from nif_utilities.paths import app_folder


SECTION = "Folders"


def settings_path():
    return app_folder() / "NifUtilities.ini"


@dataclass
class Settings:
    nif_folder: str = ""
    use_custom_backup: bool = False
    custom_backup_folder: str = ""

    @classmethod
    def load(cls, path):
        """Return the saved settings, or the defaults if there are no usable ones."""
        # Without interpolation, a path may contain a percent sign.
        parser = configparser.ConfigParser(interpolation=None)
        try:
            parser.read(path, encoding="utf-8-sig")  # Notepad may add a signature
            if not parser.has_section(SECTION):
                return cls()
            section = parser[SECTION]
            return cls(
                nif_folder=section.get("nif_folder", ""),
                use_custom_backup=section.getboolean("use_custom_backup", False),
                custom_backup_folder=section.get("custom_backup_folder", ""),
            )
        except (OSError, ValueError, configparser.Error):
            return cls()

    def save(self, path):
        parser = configparser.ConfigParser(interpolation=None)
        parser[SECTION] = {key: str(value) for key, value in asdict(self).items()}
        try:
            with path.open("w", encoding="utf-8") as file:
                parser.write(file)
        except (OSError, ValueError):
            pass  # the app works without it, for example in a read-only folder
