# NIF Utilities

A small Windows app to edit and clean up Skyrim NIF files. There is nothing to
install, and you don't need Python.

The tools are for **Skyrim LE (2011)** files. Special Edition files are skipped.

| Tool | What it does |
| --- | --- |
| Fix see-through hair | Stops hair from turning see-through with ENB and other screen effects, by switching it from alpha blending to alpha testing. Hair edges become a little harder. |

## How to use it

1. Download `NifUtilities.exe` from the
   [latest release](https://github.com/dovaya/nif-utilities/releases/latest).
2. Double-click it. If Windows shows "Windows protected your PC", click
   **More info**, then **Run anyway** (see below).
3. Click **Choose folder...** and pick the folder with your NIF files.
   Subfolders are included.
4. Click **Preview** to see what would change, or **Fix hair** to do it.

**Alpha threshold:** hair needs a value above 0 here. The app gives hair that has
none (0) the value in the box, which starts at 40. Hair that already has a value
keeps it, unless you tick **Force this alpha threshold on all hair**.

**To undo it:** the originals of all changed files are saved next to your folder,
in a folder named like `meshes_backup_20270101_120000`. Copy its contents back
over your folder. To keep these backups somewhere else, tick **Custom backup folder**
and choose where.

**Log:** each time you change files (not with Preview), the app adds the details to
`NifUtilities_log.txt`, next to `NifUtilities.exe`. The newest run is at the end.
It contains the full paths of your folders, so check it before you share it. You can
delete it at any time.

**Why does Windows warn me?** Windows shows this for apps without a paid signing
certificate. Some antivirus programs also flag apps made this way by mistake. All
of the code is in this repository, and GitHub builds the app from it.

## For developers

You need Python 3.10 or newer, and nothing else:

    python -m nif_utilities
    python -m unittest

### Add a tool

1. Write a module in `nif_utilities/tools/`, with a function that takes the bytes
   of a NIF and returns a `Result`: the new bytes, a list of changes and a list
   of notes. `nif_utilities/nif.py` has the code to read a NIF.
2. Describe it with a `Tool` at the end of the module.
   `hair_transparency.py` is an example.
3. Add it to the list in `nif_utilities/tools/__init__.py`.

The window, folder search, preview, backups, log and error handling then work for it
without changes. With more than one tool, a list to choose from appears at the
top of the window.

A tool can ask for numbers with `NumberOption` and show a tick box with
`CheckOption`. Anything else, such as a second file to copy data from, needs a
new kind of option in `tools/base.py` and `gui.py`.

### Publish a version

On GitHub, go to **Releases**, then **Draft a new release**, choose a new tag such
as `v1.0.0` and publish it. A few minutes later, `NifUtilities.exe` is attached to
the release. Every pull request also builds the app, as a test download on its
**Checks** page.

## License

[GPL-3.0](LICENSE)
