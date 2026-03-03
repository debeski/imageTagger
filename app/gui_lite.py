import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
from PIL import Image, ImageTk
import webbrowser

# Fix import path for PyInstaller bundled mode
if getattr(sys, 'frozen', False):
    sys.path.insert(0, os.path.dirname(sys.executable))
    sys.path.insert(0, os.path.join(sys._MEIPASS))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tagger import apply_tag

# ── Constants ────────────────────────────────────────
APP_VERSION = "0.1.2"
APP_TITLE = f"Image Tagger v{APP_VERSION}"

VERSION_HISTORY = [
    ("0.1.2", "Fixed EXIF date extraction, added Clear button."),
    ("0.1.1", "About dialog, MIT License, modern README."),
    ("0.1.0", "Multi-image batch support, CustomTkinter UI, smaller binary."),
    ("0.0.3", "Windows EXE cross-compilation via Docker/Wine."),
    ("0.0.2", "Standalone Linux desktop executable."),
    ("0.0.1", "Initial Docker/Gradio release with HEIC support."),
]

ABOUT_INFO = {
    "author": "Ahmed DeBeski (micro)",
    "workplace": "Libyan Economic Information\nand Documentation Center (EIDC)",
    "github": "https://github.com/debeski",
    "license": "MIT License — Open Source, Non-Profit",
}

# Set appearance and theme
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class AboutWindow(ctk.CTkToplevel):
    """Modal About dialog with version history."""

    def __init__(self, parent):
        super().__init__(parent)
        self.title("About Image Tagger")
        self.geometry("420x480")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        # Center on parent
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - 420) // 2
        y = parent.winfo_y() + (parent.winfo_height() - 480) // 2
        self.geometry(f"+{x}+{y}")

        self._build()

    def _build(self):
        pad = {"padx": 20}

        # Title
        ctk.CTkLabel(self, text="📸 Image Tagger",
                     font=ctk.CTkFont(size=22, weight="bold")
                     ).pack(pady=(20, 2), **pad)
        ctk.CTkLabel(self, text=f"Version {APP_VERSION}",
                     font=ctk.CTkFont(size=12), text_color="gray"
                     ).pack(pady=(0, 12), **pad)

        # Divider
        ctk.CTkFrame(self, height=1, fg_color="gray40").pack(fill="x", **pad, pady=5)

        # Author info
        info_frame = ctk.CTkFrame(self, fg_color="transparent")
        info_frame.pack(fill="x", **pad, pady=(5, 0))

        for label, value in [
            ("Author", ABOUT_INFO["author"]),
            ("Workplace", ABOUT_INFO["workplace"]),
            ("License", ABOUT_INFO["license"]),
        ]:
            ctk.CTkLabel(info_frame, text=label,
                         font=ctk.CTkFont(size=11, weight="bold"),
                         text_color="gray60", anchor="w"
                         ).pack(fill="x", pady=(6, 0))
            ctk.CTkLabel(info_frame, text=value, anchor="w",
                         wraplength=360
                         ).pack(fill="x")

        # GitHub link
        ctk.CTkLabel(info_frame, text="GitHub",
                     font=ctk.CTkFont(size=11, weight="bold"),
                     text_color="gray60", anchor="w"
                     ).pack(fill="x", pady=(6, 0))
        gh_btn = ctk.CTkButton(info_frame, text=ABOUT_INFO["github"],
                               fg_color="transparent", text_color="#58a6ff",
                               hover_color="gray25", anchor="w", height=24,
                               command=lambda: webbrowser.open(ABOUT_INFO["github"]))
        gh_btn.pack(fill="x")

        # Divider
        ctk.CTkFrame(self, height=1, fg_color="gray40").pack(fill="x", **pad, pady=8)

        # Version History (collapsible)
        self.history_visible = False
        self.toggle_btn = ctk.CTkButton(
            self, text="▶  Version History", fg_color="transparent",
            hover_color="gray25", anchor="w",
            command=self._toggle_history)
        self.toggle_btn.pack(fill="x", **pad)

        self.history_frame = ctk.CTkFrame(self, fg_color="transparent")
        # Initially hidden

        for ver, desc in VERSION_HISTORY:
            row = ctk.CTkFrame(self.history_frame, fg_color="transparent")
            row.pack(fill="x", pady=1)
            ctk.CTkLabel(row, text=f"v{ver}", width=50,
                         font=ctk.CTkFont(size=11, weight="bold"),
                         text_color="#58a6ff", anchor="w"
                         ).pack(side="left")
            ctk.CTkLabel(row, text=desc,
                         font=ctk.CTkFont(size=11), anchor="w",
                         wraplength=300
                         ).pack(side="left", padx=(5, 0))

        # Close button
        ctk.CTkButton(self, text="Close", width=100,
                      command=self.destroy
                      ).pack(pady=(10, 15))

    def _toggle_history(self):
        if self.history_visible:
            self.history_frame.pack_forget()
            self.toggle_btn.configure(text="▶  Version History")
        else:
            self.history_frame.pack(fill="x", padx=20, pady=(0, 5),
                                    after=self.toggle_btn)
            self.toggle_btn.configure(text="▼  Version History")
        self.history_visible = not self.history_visible


class ImageTaggerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title(APP_TITLE)
        self.geometry("900x550")
        self.minsize(700, 450)

        # State
        self.selected_files = []
        self.preview_photo = None  # prevent GC
        self.about_window = None

        # Layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_main()

    # ── Sidebar ──────────────────────────────────────────
    def _build_sidebar(self):
        sidebar = ctk.CTkFrame(self, width=210, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew", padx=(10, 0), pady=10)
        sidebar.grid_rowconfigure(8, weight=1)
        sidebar.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(sidebar, text="Image Tagger",
                     font=ctk.CTkFont(size=20, weight="bold")
                     ).grid(row=0, column=0, padx=20, pady=(20, 5))

        ctk.CTkLabel(sidebar, text=f"v{APP_VERSION}",
                     font=ctk.CTkFont(size=11), text_color="gray"
                     ).grid(row=1, column=0, padx=20, pady=(0, 15))

        # Tag Name
        ctk.CTkLabel(sidebar, text="Tag Name:", anchor="w"
                     ).grid(row=2, column=0, padx=20, pady=(5, 0), sticky="w")
        self.tag_name = ctk.CTkEntry(sidebar, placeholder_text="e.g. MEMORIES")
        self.tag_name.insert(0, "MEMORIES")
        self.tag_name.grid(row=3, column=0, padx=20, pady=(0, 10), sticky="ew")

        # Date Source
        ctk.CTkLabel(sidebar, text="Date Source:", anchor="w"
                     ).grid(row=4, column=0, padx=20, pady=(5, 0), sticky="w")
        self.date_type = ctk.CTkOptionMenu(
            sidebar, values=["taken", "today", "custom"],
            command=self._on_date_change)
        self.date_type.grid(row=5, column=0, padx=20, pady=(0, 10), sticky="ew")

        # Custom Date
        self.custom_date = ctk.CTkEntry(sidebar, placeholder_text="YYYY-MM-DD",
                                        state="disabled")
        self.custom_date.grid(row=6, column=0, padx=20, pady=(0, 15), sticky="ew")

        # Buttons
        ctk.CTkButton(sidebar, text="Select Images",
                      command=self._select_files
                      ).grid(row=7, column=0, padx=20, pady=(5, 2), sticky="ew")

        ctk.CTkButton(sidebar, text="Clear",
                      fg_color="transparent", hover_color="#e74c3c",
                      border_width=1, border_color="gray40",
                      command=self._clear_all
                      ).grid(row=8, column=0, padx=20, pady=(2, 5), sticky="ew")

        self.process_btn = ctk.CTkButton(
            sidebar, text="Tag & Save All",
            fg_color="#2ecc71", hover_color="#27ae60",
            command=self._process_all)
        self.process_btn.grid(row=9, column=0, padx=20, pady=(5, 5), sticky="sew")

        # About button
        ctk.CTkButton(sidebar, text="About",
                      fg_color="transparent", hover_color="gray25",
                      text_color="gray", height=28,
                      command=self._show_about
                      ).grid(row=10, column=0, padx=20, pady=(0, 10), sticky="sew")

    # ── Main Area ────────────────────────────────────────
    def _build_main(self):
        main = ctk.CTkFrame(self, corner_radius=10)
        main.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(1, weight=1)

        # File list (scrollable)
        self.file_list_frame = ctk.CTkScrollableFrame(main, label_text="Selected Images (0)")
        self.file_list_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=(10, 5))
        self.file_list_frame.grid_columnconfigure(0, weight=1)

        # Preview
        self.preview_frame = ctk.CTkFrame(main, fg_color="transparent")
        self.preview_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(5, 5))

        self.preview_label = ctk.CTkLabel(self.preview_frame,
                                          text="Select images to preview")
        self.preview_label.pack(expand=True, fill="both")

        # Progress bar
        self.progress = ctk.CTkProgressBar(main, height=8)
        self.progress.grid(row=2, column=0, sticky="ew", padx=10, pady=(0, 10))
        self.progress.set(0)

    # ── Callbacks ────────────────────────────────────────
    def _on_date_change(self, choice):
        if choice == "custom":
            self.custom_date.configure(state="normal")
        else:
            self.custom_date.configure(state="disabled")

    def _select_files(self):
        files = filedialog.askopenfilenames(
            title="Select Images",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.heic *.HEIC")])
        if not files:
            return

        self.selected_files = list(files)
        self._refresh_file_list()

        # Show preview of first image
        if self.selected_files:
            self._show_preview(self.selected_files[0])

    def _refresh_file_list(self):
        # Clear old widgets
        for widget in self.file_list_frame.winfo_children():
            widget.destroy()

        self.file_list_frame.configure(
            label_text=f"Selected Images ({len(self.selected_files)})")

        for i, fp in enumerate(self.selected_files):
            row = ctk.CTkFrame(self.file_list_frame, fg_color="transparent")
            row.grid(row=i, column=0, sticky="ew", pady=1)
            row.grid_columnconfigure(0, weight=1)

            lbl = ctk.CTkLabel(row, text=os.path.basename(fp), anchor="w",
                               cursor="hand2")
            lbl.grid(row=0, column=0, sticky="w", padx=5)
            lbl.bind("<Button-1>", lambda e, p=fp: self._show_preview(p))

            rm_btn = ctk.CTkButton(row, text="✕", width=28, height=24,
                                   fg_color="transparent",
                                   hover_color="#e74c3c",
                                   command=lambda p=fp: self._remove_file(p))
            rm_btn.grid(row=0, column=1, padx=5)

    def _remove_file(self, path):
        if path in self.selected_files:
            self.selected_files.remove(path)
            self._refresh_file_list()

    def _clear_all(self):
        self.selected_files = []
        self._refresh_file_list()
        self.preview_photo = None
        self.preview_label.configure(image=None, text="Select images to preview")
        self.progress.set(0)

    def _show_preview(self, path):
        try:
            img = Image.open(path)
            img.thumbnail((450, 320))
            self.preview_photo = ImageTk.PhotoImage(img)
            self.preview_label.configure(image=self.preview_photo, text="")
        except Exception as e:
            self.preview_label.configure(image=None,
                                         text=f"Preview error: {e}")

    def _show_about(self):
        if self.about_window is None or not self.about_window.winfo_exists():
            self.about_window = AboutWindow(self)
        else:
            self.about_window.focus()

    def _process_all(self):
        if not self.selected_files:
            messagebox.showwarning("Warning", "Please select images first!")
            return

        # Choose output directory
        out_dir = filedialog.askdirectory(title="Choose Output Folder")
        if not out_dir:
            return

        name = self.tag_name.get().strip()
        if not name:
            messagebox.showwarning("Warning", "Please enter a tag name!")
            return

        dt = self.date_type.get()
        custom = self.custom_date.get().strip()
        total = len(self.selected_files)
        errors = []

        self.process_btn.configure(state="disabled", text="Processing…")
        self.progress.set(0)
        self.update_idletasks()

        for i, fp in enumerate(self.selected_files):
            try:
                img = Image.open(fp)
                tagged = apply_tag(img, name, dt, custom)

                base = os.path.basename(fp)
                out_name = f"tagged_{base}"
                # Ensure output is always JPG/PNG (not HEIC)
                root, ext = os.path.splitext(out_name)
                if ext.lower() in (".heic",):
                    out_name = root + ".jpg"

                tagged.save(os.path.join(out_dir, out_name))
            except Exception as e:
                errors.append(f"{os.path.basename(fp)}: {e}")

            self.progress.set((i + 1) / total)
            self.update_idletasks()

        self.process_btn.configure(state="normal", text="Tag & Save All")

        if errors:
            messagebox.showwarning("Completed with errors",
                                   f"Processed {total - len(errors)}/{total}.\n\n"
                                   + "\n".join(errors))
        else:
            messagebox.showinfo("Done",
                                f"All {total} images tagged and saved to:\n{out_dir}")


if __name__ == "__main__":
    app = ImageTaggerApp()
    app.mainloop()
