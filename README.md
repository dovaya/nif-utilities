# NIF Utilities

A small Windows app to edit and clean up Skyrim NIF files. There is nothing to
install, and you don't need Python.

The tools are for **Skyrim LE (2011)** files. Special Edition files are skipped.

| Tool | What it does |
| --- | --- |
| Hair Transparency Fix | Prevents hair from appearing transparent when ENB or other post-processing effects are used, by replacing alpha blending with alpha testing. Hair edges may appear slightly harder. |

## How to use it

1. Download `NifUtilities.exe` from the
   [latest release](https://github.com/dovaya/nif-utilities/releases/latest).
2. Double-click it. If Windows shows "Windows protected your PC", click
   **More info**, then **Run anyway** (see below).
3. Next to **NIF folder**, click **Browse...** and select the folder that contains
   the NIF files. Subfolders are included.
4. Click **Preview** to see which files would be modified, or **Apply** to modify
   them.

**Alpha threshold:** hair needs a threshold above 0. The value in the box (40 by
default) is applied to hair without one. Existing thresholds are kept, unless
**Overwrite existing alpha thresholds** is selected.

**Backups:** the original files are saved next to the NIF folder, in a folder named
like `meshes_backup_20270101_120000`. To restore them, copy its contents back over
the NIF folder. To store backups elsewhere, select **Use custom backup location**.

**Logs:** each time files are modified (not with Preview), the details are saved in
the `Logs` folder next to `NifUtilities.exe`, in a new file named like
`NifUtilities_20270101_120000.txt`. Logs contain full folder paths, so check them
before sharing them. They can be deleted at any time.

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
