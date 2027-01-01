"""The window. It is built from TOOLS, so a new tool needs no changes here."""

import queue
import sys
import threading
import tkinter as tk
from collections import Counter
from contextlib import nullcontext
from pathlib import Path
from tkinter import filedialog, font, messagebox, ttk

from nif_utilities import batch
from nif_utilities.log import RunLog, log_path
from nif_utilities.tools import TOOLS
from nif_utilities.tools.base import CheckOption


TITLE = "NIF Utilities"
POLL_MS = 50
ROWS_PER_POLL = 200  # keeps the window responsive in huge folders


class App:
    def __init__(self, root, tools=TOOLS):
        self.root = root
        self.tools = tools
        self.tool = None
        self.option_values = {}  # option key -> Tk variable
        self.messages = queue.Queue()
        self.stopping = threading.Event()
        self.running = False
        self.closing = False

        root.title(TITLE)
        root.protocol("WM_DELETE_WINDOW", self.close)
        self._build()
        self.select_tool(tools[0])
        root.update_idletasks()
        root.minsize(root.winfo_reqwidth(), root.winfo_reqheight())

    def _build(self):
        line = font.nametofont("TkDefaultFont").metrics("linespace")
        heading = font.nametofont("TkDefaultFont").copy()
        heading.configure(size=14, weight="bold")
        self.heading_font = heading  # Tk forgets fonts that Python has dropped
        # The default row height is in pixels and cuts off text on sharp screens.
        ttk.Style(self.root).configure("Treeview", rowheight=line + 6)

        frame = ttk.Frame(self.root, padding=12)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(7, weight=1)

        self.tool_picker = ttk.Combobox(
            frame, state="readonly", values=[tool.name for tool in self.tools]
        )
        self.tool_picker.bind(
            "<<ComboboxSelected>>",
            lambda _: self.select_tool(self.tools[self.tool_picker.current()]),
        )
        if len(self.tools) > 1:
            self.tool_picker.grid(row=0, sticky="ew", pady=(0, 10))

        self.heading = ttk.Label(frame, font=heading)
        self.heading.grid(row=1, sticky="w")
        self.description = ttk.Label(frame, wraplength=line * 38, justify="left")
        self.description.grid(row=2, sticky="w", pady=(4, 10))

        folder_row = ttk.Frame(frame)
        folder_row.grid(row=3, sticky="ew")
        folder_row.columnconfigure(0, weight=1)
        self.folder = tk.StringVar()
        self.folder_entry = ttk.Entry(folder_row, textvariable=self.folder, width=60)
        self.folder_entry.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        self.choose_button = ttk.Button(
            folder_row,
            text="Choose folder...",
            command=lambda: self.choose_folder(
                self.folder, "Choose the folder with your NIF files"
            ),
        )
        self.choose_button.grid(row=0, column=1)

        backup_row = ttk.Frame(frame)
        backup_row.grid(row=4, sticky="ew", pady=(8, 0))
        backup_row.columnconfigure(1, weight=1)
        self.custom_backup = tk.BooleanVar()
        self.backup_box = ttk.Checkbutton(
            backup_row,
            text="Custom backup folder",
            variable=self.custom_backup,
            command=self._update_backup_state,
        )
        self.backup_box.grid(row=0, column=0)
        self.backup_parent = tk.StringVar()
        self.backup_entry = ttk.Entry(backup_row, textvariable=self.backup_parent)
        self.backup_entry.grid(row=0, column=1, sticky="ew", padx=6)
        self.backup_button = ttk.Button(
            backup_row,
            text="Choose folder...",
            command=lambda: self.choose_folder(
                self.backup_parent, "Choose the folder for the backups"
            ),
        )
        self.backup_button.grid(row=0, column=2)
        self._update_backup_state()

        self.options_frame = ttk.Frame(frame)
        self.options_frame.grid(row=5, sticky="ew")
        self.option_widgets = []

        buttons = ttk.Frame(frame)
        buttons.grid(row=6, sticky="ew", pady=10)
        self.preview_button = ttk.Button(
            buttons, text="Preview", command=lambda: self.start(preview=True)
        )
        self.run_button = ttk.Button(buttons, command=lambda: self.start(preview=False))
        self.stop_button = ttk.Button(
            buttons, text="Stop", command=self.stopping.set, state="disabled"
        )
        for button in (self.preview_button, self.run_button, self.stop_button):
            button.pack(side="left", padx=(0, 6))
        ttk.Label(buttons, text="Originals are always backed up first.").pack(side="left")

        results = ttk.Frame(frame)
        results.grid(row=7, sticky="nsew")
        results.columnconfigure(0, weight=1)
        results.rowconfigure(0, weight=1)
        self.results = ttk.Treeview(results, columns=("result",), height=12)
        self.results.heading("#0", text="File", anchor="w")
        self.results.heading("result", text="Result", anchor="w")
        self.results.column("#0", width=line * 32)
        self.results.column("result", width=line * 8, stretch=False)
        self.results.tag_configure(batch.FAILED, foreground="#b00020")
        self.results.tag_configure(batch.SKIPPED, foreground="#666666")
        self.results.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(results, command=self.results.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.results.configure(yscrollcommand=scrollbar.set)

        self.progress = ttk.Progressbar(frame)
        self.progress.grid(row=8, sticky="ew", pady=(10, 4))
        self.status = tk.StringVar()
        ttk.Label(
            frame, textvariable=self.status, wraplength=line * 38, justify="left"
        ).grid(row=9, sticky="w")

    def select_tool(self, tool):
        self.tool = tool
        self.tool_picker.current(self.tools.index(tool))
        self.heading.configure(text=tool.name)
        self.description.configure(
            text=f"{tool.description}\nFor Skyrim LE (2011) files only, not Special Edition."
        )
        self.run_button.configure(text=tool.action)

        for widget in self.options_frame.winfo_children():
            widget.destroy()
        self.option_values = {}
        self.option_widgets = []
        for row, option in enumerate(tool.options):
            if isinstance(option, CheckOption):
                value = self.option_values[option.key] = tk.BooleanVar()
                box = ttk.Checkbutton(self.options_frame, text=option.label, variable=value)
                box.grid(row=row, column=0, columnspan=3, sticky="w", pady=(8, 0))
                self.option_widgets.append(box)
                continue
            value = self.option_values[option.key] = tk.StringVar(value=option.default)
            entry = ttk.Entry(self.options_frame, textvariable=value, width=6)
            self.option_widgets.append(entry)
            ttk.Label(self.options_frame, text=option.label).grid(
                row=row, column=0, sticky="w", pady=(8, 0)
            )
            entry.grid(row=row, column=1, padx=6, pady=(8, 0))
            ttk.Label(self.options_frame, text=option.help).grid(
                row=row, column=2, sticky="w", pady=(8, 0)
            )

        self.results.delete(*self.results.get_children())
        self.progress.configure(value=0)
        self.status.set("Choose the folder with your NIF files. Subfolders are included.")

    def choose_folder(self, variable, title):
        folder = filedialog.askdirectory(
            title=title, initialdir=variable.get() or None, mustexist=True
        )
        if folder:
            variable.set(str(Path(folder)))

    @staticmethod
    def _read_path(variable):
        # Windows puts quotes around a path copied with "Copy as path".
        return variable.get().strip().strip('"')

    def _new_backup_folder(self, folder):
        if not self.custom_backup.get():
            return batch.new_backup_folder(folder)
        text = self._read_path(self.backup_parent)
        if not text or not Path(text).is_absolute():
            raise ValueError(
                "Please choose the custom backup folder, or untick the box to keep "
                "the backup next to your folder."
            )
        parent = Path(text).resolve()
        try:
            parent.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            raise ValueError(f"Could not use the custom backup folder ({exc.strerror}).")
        return batch.new_backup_folder(folder, parent)

    def start(self, preview):
        text = self._read_path(self.folder)
        try:
            if not text or not Path(text).is_dir():
                raise ValueError("Please choose the folder with your NIF files first.")
            folder = Path(text).resolve()
            options = {
                option.key: self._read_option(option) for option in self.tool.options
            }
            backup_folder = None if preview else self._new_backup_folder(folder)
        except (OSError, ValueError) as exc:
            messagebox.showwarning(TITLE, str(exc), parent=self.root)
            return

        self.results.delete(*self.results.get_children())
        self.counts = Counter()
        self.total = 0
        self.backup_folder = backup_folder
        self.stopping.clear()
        self._set_running(True)
        self.progress.configure(value=0)
        self.status.set("Looking for NIF files...")
        threading.Thread(
            target=self._work, args=(folder, self.tool, options, backup_folder), daemon=True
        ).start()
        self.root.after(POLL_MS, self._poll)

    def _read_option(self, option):
        value = self.option_values[option.key].get()
        return value if isinstance(option, CheckOption) else option.parse(value)

    def _work(self, folder, tool, options, backup_folder):
        """Runs in its own thread, so it may only talk to the window via messages."""
        error = None
        try:
            paths = batch.find_nifs(folder)
            self.messages.put(("total", len(paths)))
            if backup_folder is None or not paths:
                log = nullcontext()  # nothing will be changed
            else:
                log = RunLog(
                    log_path(), folder, tool, options, backup_folder, len(paths)
                )
            results = batch.process_files(folder, paths, tool, options, backup_folder)
            with log:
                while not self.stopping.is_set() and (result := next(results, None)):
                    self.messages.put(("file", result))
                    if backup_folder is not None:
                        log.add(result)
        except Exception as exc:
            error = exc
        self.messages.put(("done", error))

    def _poll(self):
        for _ in range(ROWS_PER_POLL):
            try:
                kind, value = self.messages.get_nowait()
            except queue.Empty:
                break
            if kind == "total":
                self.total = value
                self.progress.configure(maximum=max(value, 1))
            elif kind == "file":
                self._show(value)
            else:
                self._finish(value)
                return
        done = self.counts.total()
        self.progress.configure(value=done)
        if self.total:
            self.status.set(f"Working... {done} of {self.total}")
        self.root.after(POLL_MS, self._poll)

    def _show(self, result):
        self.counts[result.status] += 1
        if not result.details:
            return  # already fine: only counted, so that the rest stands out
        label = batch.LABELS[result.status]
        if result.status == batch.CHANGED and not self.backup_folder:
            label = "Will change"
        row = self.results.insert(
            "", "end", text=str(result.path), values=(label,), tags=(result.status,), open=True
        )
        for detail in result.details:
            self.results.insert(row, "end", text=detail, tags=(result.status,))

    def _finish(self, error):
        self._set_running(False)
        if self.closing:
            self.root.destroy()
            return
        counts = self.counts
        done = counts.total()
        self.progress.configure(value=done)

        if not self.total:
            text = "No NIF files found in this folder."
        else:
            text = batch.summarize(counts, "changed" if self.backup_folder else "would change")
            if done < self.total:
                text = f"Stopped after {done} of {self.total} files. {text}"
            elif self.backup_folder:
                text = f"Done. {text}"
            else:
                text = f"Preview only, nothing was changed. {text}"
        if self.backup_folder and counts[batch.CHANGED]:
            text += f"\nOriginals saved in {self.backup_folder}"
        if self.backup_folder and done:
            text += f"\nLog: {log_path()}"
        self.status.set(text)
        if error:
            messagebox.showerror(TITLE, f"Something went wrong: {error}", parent=self.root)

    def _set_running(self, running):
        self.running = running
        state = "disabled" if running else "normal"
        for widget in (
            self.folder_entry,
            self.choose_button,
            self.backup_box,
            self.preview_button,
            self.run_button,
            *self.option_widgets,
        ):
            widget.configure(state=state)
        self.tool_picker.configure(state="disabled" if running else "readonly")
        self.stop_button.configure(state="normal" if running else "disabled")
        self._update_backup_state()

    def _update_backup_state(self):
        enabled = self.custom_backup.get() and not self.running
        for widget in (self.backup_entry, self.backup_button):
            widget.configure(state="normal" if enabled else "disabled")

    def close(self):
        """Close the window, after the current file if a run is going on."""
        if self.running:
            self.closing = True
            self.stopping.set()
        else:
            self.root.destroy()


def remove_logo(root):
    """Replace the logo of Tk, which Windows shows if a window has no icon.

    The title bar gets an empty icon. The taskbar gets the standard Windows one,
    because an empty button there would be hard to find.
    """
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.WinDLL("user32")
    user32.CreateIcon.restype = wintypes.HICON
    user32.LoadIconW.argtypes = [wintypes.HINSTANCE, ctypes.c_void_p]
    user32.LoadIconW.restype = wintypes.HICON
    user32.SendMessageW.argtypes = [
        wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM
    ]
    empty = user32.CreateIcon(None, 16, 16, 1, 1, b"\xff" * 32, b"\x00" * 32)
    standard = user32.LoadIconW(None, 32512)  # IDI_APPLICATION

    root.update()  # the window frame exists only once the window is shown
    frame = int(root.wm_frame(), 16)
    for size, icon in ((0, empty), (1, standard)):  # ICON_SMALL, ICON_BIG
        user32.SendMessageW(frame, 0x0080, size, icon)  # WM_SETICON


def main():
    if sys.platform == "win32":
        import ctypes

        try:  # without this, Windows blurs the window on sharp screens
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (AttributeError, OSError):
            pass
    root = tk.Tk()
    App(root)
    if sys.platform == "win32":
        remove_logo(root)
    root.mainloop()
