"""What a tool tells the app about itself."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import NamedTuple


class Result(NamedTuple):
    content: bytes  # the whole new file
    changes: list[str]  # empty if the file is fine as it is
    notes: list[str]  # anything else the user should know


@dataclass(frozen=True)
class NumberOption:
    """A whole number that the user can change. Left empty, it is None."""

    key: str  # the name of the argument of Tool.process
    label: str
    help: str
    minimum: int
    maximum: int
    default: int | None = None  # what the field starts with

    def parse(self, text):
        text = text.strip()
        if not text:
            return None
        try:
            value = int(text)
        except ValueError:
            value = None
        if value is None or not self.minimum <= value <= self.maximum:
            raise ValueError(
                f"{self.label} must be empty or a whole number "
                f"from {self.minimum} to {self.maximum}."
            )
        return value


@dataclass(frozen=True)
class Tool:
    """One function of the app.

    process is called for each NIF as process(original, **options), with the
    bytes of the file and one argument per option. It returns a Result, and
    raises NotSkyrimLE (from Nif) for a file that should be skipped. It must not
    touch the disk: batch.py does the reading, the backups and the writing.
    """

    name: str
    description: str
    action: str  # the text on the button
    process: Callable[..., Result]
    options: tuple[NumberOption, ...] = ()
