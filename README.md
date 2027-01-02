# NIF Utilities

NIF Utilities is a desktop application with tools to edit, clean and fix NIF meshes
for Skyrim. It processes whole folders, and backs up the original files before they
are modified.

The project is a work in progress. It currently contains one tool, and more features
are likely to be added in the future.

- [Hair Transparency Fix](#hair-transparency-fix)
- [Installation](#installation): [Windows](#windows), [Linux](#linux)
- [Usage](#usage)
- [Development](#development)

## Tools

### Hair Transparency Fix

Fixes hair that appears partly transparent in the game, so that objects or effects
behind the hair are visible through it.

**Supported files:** Skyrim LE (2011), Skyrim SE and AE.

<img width="1920" height="1080" alt="Example Transparency Fix (Before and After) 1" src="https://github.com/user-attachments/assets/e48a25a2-f285-43ce-96b4-05a561500348" />
<img width="1920" height="1080" alt="Example Transparency Fix (Before and After) 2" src="https://github.com/user-attachments/assets/0cafcba3-b411-41ff-8fec-10b667cd7b17" />
<img width="1920" height="1080" alt="Example Transparency Fix (Before and After) 3" src="https://github.com/user-attachments/assets/8b76f2ef-e042-4e02-8bdd-da3ebee19a78" />

#### Background

Hair meshes use a texture with an alpha channel to show individual strands. The
`NiAlphaProperty` of the mesh defines how the game uses this channel:

- **Alpha blending** mixes each pixel with what is behind it. This gives soft edges,
  but the hair is rendered as a translucent surface. Post-processing effects, such as
  ambient occlusion, may then be visible through it.
- **Alpha testing** compares each pixel with a threshold, and draws it either fully or
  not at all. The hair is rendered as a solid surface with slightly harder edges.

The tool switches hair from alpha blending to alpha testing. It can only fix
transparency that is caused by alpha blending.

#### What is modified

Only the `NiAlphaProperty` of hair shapes is modified:

| Setting | New value |
| --- | --- |
| Alpha blending | Disabled |
| Alpha testing | Enabled, with the test function "Greater" |
| Alpha threshold | Kept. If it is 0, the value from the options is used (40 by default). |

For example, the flags `4845` become `4844`.

A shape is treated as hair if its shader type is "Hair Tint" or if it has the shader
flag "Hair Soft Lighting". Decals, such as eyebrows, are not modified.

#### Options

| Option | Description |
| --- | --- |
| Alpha threshold | The threshold for hair without an existing one (0), from 1 to 255. Higher values make hair appear thinner. |
| Overwrite existing alpha thresholds | Applies the threshold to all hair, including hair that already has one. |

## Installation

### Windows

1. Download `NifUtilities.exe` from the
   [latest release](https://github.com/dovaya/nif-utilities/releases/latest).
2. Move it to a folder of your choice, for example in Documents. Logs and
   settings are saved next to it, so the folder must be writable.
3. Run `NifUtilities.exe`. No installation is required.

Windows may show the message "Windows protected your PC", because the application has
no paid signing certificate. To continue, click **More info**, then **Run anyway**.
Some antivirus programs may also report the file by mistake. The application is built
by GitHub from the source code in this repository.

### Linux

On Linux, the application runs from the source code. It requires Python 3.10 or newer
and Tkinter.

1. Install Tkinter, if it is not installed yet:

   | Distribution | Command |
   | --- | --- |
   | Ubuntu, Debian | `sudo apt install python3-tk` |
   | Fedora | `sudo dnf install python3-tkinter` |
   | Arch Linux | `sudo pacman -S tk` |

2. Download the source code with **Code** > **Download ZIP** on the
   [repository page](https://github.com/dovaya/nif-utilities), and extract it.
3. Open a terminal in the extracted folder and start the application:

   ```
   python3 -m nif_utilities
   ```

<details>
<summary>Optional: build a standalone executable</summary>

Run these commands in the extracted folder. On Ubuntu and Debian, the package
`python3-venv` is also required.

```
python3 -m venv --system-site-packages .venv
.venv/bin/pip install pyinstaller
.venv/bin/python -m PyInstaller --onefile --windowed --name NifUtilities --paths . nif_utilities/__main__.py
```

The executable is created as `dist/NifUtilities`. It may not run on systems that are
older than the one it was built on.

</details>

## Usage

1. Next to **NIF folder**, click **Browse...** and select the folder that contains the
   NIF files. Subfolders are included.
2. Adjust the options, if required.
3. Click **Preview** to list the files that would be modified. No files are modified
   in this step.
4. Click **Apply** to modify the files.

For a complete example, see the step-by-step guide
[Fixing the hair of KS Hairdos SSE](docs/how-to-use-hair-transparency-fix.md). It covers Mod
Organizer 2 and Vortex, backups, and testing in the game.

### Backups

The original files are saved next to the NIF folder, in a folder with a name such as
`meshes_backup_20270101_120000`. To store backups elsewhere, select **Use custom backup
location**.

To restore the original files, copy the contents of the backup folder back to the NIF
folder.

### Logs

Each time files are modified, the details are saved as a text file in the `Logs`
folder next to the application. Logs contain full folder paths, which may include your
user name. Check them before sharing them.

### Settings

The application remembers the last used NIF folder and backup location. They are saved
in `NifUtilities.ini` next to the application, each time **Preview** or **Apply** is
used. To reset them, close the application and delete this file.

## Development

The application requires Python 3.10 or newer with Tkinter, and no other packages.

```
python -m nif_utilities   # start the application
python -m unittest        # run the tests
```

### Adding a tool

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

### Publishing a release

On GitHub, go to **Releases**, then **Draft a new release**, choose a new tag such
as `v1.0.0` and publish it. A few minutes later, `NifUtilities.exe` is attached to
the release. Every pull request also builds the app, as a test download on its
**Checks** page. Test downloads are zip files, and releases contain the `.exe` itself.

## License

[GPL-3.0](LICENSE)
