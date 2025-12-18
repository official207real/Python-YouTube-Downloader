import customtkinter as ctk
import subprocess
import sys
import threading
from tkinter import filedialog

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class YTDownloader(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window setup
        self.title("YouTube Downloader")
        self.geometry("900x600")
        self.minsize(720, 520)
        self.resizable(True, True)

        # Try to start maximized on Windows
        try:
            self.state("zoomed")
        except Exception:
            pass

        self.download_path = ctk.StringVar(value="")
        self.mode = ctk.StringVar(value="playlist")

        # MAIN CONTAINER (this is what makes resizing work)
        self.container = ctk.CTkFrame(self)
        self.container.pack(fill="both", expand=True, padx=20, pady=20)

        # Title
        ctk.CTkLabel(
            self.container,
            text="🎬 YouTube Downloader",
            font=ctk.CTkFont(size=28, weight="bold")
        ).pack(pady=(0, 15))

        # URL Entry
        self.url_entry = ctk.CTkEntry(
            self.container,
            height=42,
            corner_radius=20,
            placeholder_text="Paste YouTube Video or Playlist URL here"
        )
        self.url_entry.pack(fill="x", pady=10)

        # Mode selector
        self.mode_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        self.mode_frame.pack(pady=10)

        ctk.CTkRadioButton(
            self.mode_frame,
            text="📃 Playlist",
            variable=self.mode,
            value="playlist"
        ).pack(side="left", padx=25)

        ctk.CTkRadioButton(
            self.mode_frame,
            text="🎥 Single Video",
            variable=self.mode,
            value="video"
        ).pack(side="left", padx=25)

        # Folder picker
        self.folder_frame = ctk.CTkFrame(self.container)
        self.folder_frame.pack(fill="x", pady=10)

        ctk.CTkButton(
            self.folder_frame,
            text="📂 Choose Download Folder",
            corner_radius=20,
            command=self.choose_folder
        ).pack(side="left")

        self.folder_label = ctk.CTkLabel(
            self.folder_frame,
            textvariable=self.download_path,
            wraplength=420,
            anchor="w"
        )
        self.folder_label.pack(side="left", padx=15, fill="x", expand=True)

        # Download button
        ctk.CTkButton(
            self.container,
            text="⬇ Download (MP4 720p)",
            height=48,
            corner_radius=25,
            font=ctk.CTkFont(size=16, weight="bold"),
            command=self.start_download
        ).pack(pady=15)

        # Status box (EXPANDS WITH WINDOW)
        self.status_box = ctk.CTkTextbox(
            self.container,
            corner_radius=15
        )
        self.status_box.pack(fill="both", expand=True, pady=(10, 0))
        self.status_box.insert("end", "Ready.\n")
        self.status_box.configure(state="disabled")

    def choose_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.download_path.set(folder)

    def log(self, text):
        self.status_box.configure(state="normal")
        self.status_box.insert("end", text + "\n")
        self.status_box.see("end")
        self.status_box.configure(state="disabled")

    def start_download(self):
        threading.Thread(target=self.download, daemon=True).start()

    def download(self):
        url = self.url_entry.get().strip()
        folder = self.download_path.get()
        mode = self.mode.get()

        if not url:
            self.log("❌ Please enter a URL.")
            return

        if not folder:
            self.log("❌ Please choose a download folder.")
            return

        self.log("🚀 Starting download...")

        output_template = (
            f"{folder}/%(playlist_title)s/%(title)s.%(ext)s"
            if mode == "playlist"
            else f"{folder}/%(title)s.%(ext)s"
        )

        command = [
            sys.executable, "-m", "yt_dlp",
            "-f", "bestvideo[ext=mp4][height<=720]+bestaudio[ext=m4a]/mp4",
            "--merge-output-format", "mp4",
            "--add-metadata",
            "-o", output_template,
            url
        ]

        if mode == "playlist":
            command.insert(6, "--yes-playlist")
        else:
            command.insert(6, "--no-playlist")

        try:
            subprocess.run(command, check=True)
            self.log("✅ Download complete!")
        except subprocess.CalledProcessError:
            self.log("❌ Download failed. Check the URL or connection.")

if __name__ == "__main__":
    app = YTDownloader()
    app.mainloop()