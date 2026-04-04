# Image Tagger 📸 v0.1.2

`Image Tagger has been discontinued, and is instead now offered as a main plugin in DNgine Desktop Plugin App.`

<p align="center">
  <strong>Lightweight desktop app for batch-tagging images with a stylish glassmorphic watermark.</strong>
</p>

---

## ✨ Features

- **Multi-Image Batch Processing** — Select multiple images, tag them all at once.
- **Smart Date Detection** — Extracts "Date Taken" from EXIF metadata (JPG/HEIC).
- **Format Support** — Handles **JPG**, **PNG**, and **HEIC**.
- **Stylish Tag** — One-line `NAME - DATE` with 75% transparency, bottom-right corner.
- **Cross-Platform** — Build for Linux or Windows from Linux.
- **Open Source** — MIT Licensed, non-profit.

---

## 📋 Requirements

- Python 3.10+
- Pillow
- python-dateutil
- pillow-heif
- customtkinter
- PyInstaller (build only)

---

## 🚀 Quick Start

### Build (Linux)

```bash
# Requires python3-tk
sudo apt install python3-tk

chmod +x build_linux.sh
./build_linux.sh
# → dist/ImageTagger
```

### Build (Windows — from Linux)

```bash
chmod +x build_windows.sh
./build_windows.sh
# → dist/ImageTagger.exe
```

### Docker (Gradio UI — Legacy)

```bash
docker compose up -d --build
# → http://localhost:7860
```

---

## 🖥️ Usage

1. Launch `ImageTagger` (or `ImageTagger.exe` on Windows).
2. Enter your **Tag Name** (e.g., `MEMORIES`).
3. Choose a **Date Source** (`taken` from EXIF, `today`, or `custom`).
4. Click **Select Images** — pick one or more files.
5. Click **Tag & Save All** — choose an output folder.
6. All tagged images are saved as `tagged_<original_name>`.

---

## 📂 Project Structure

```
image-tagger/
├── app/
│   ├── gui_lite.py      # CustomTkinter desktop UI
│   └── tagger.py        # Core tagging logic
├── fonts/
│   └── DejaVuSans-Bold.ttf
├── build_linux.sh       # Linux build script
├── build_windows.sh     # Windows cross-compile script
├── Dockerfile           # Legacy Gradio container
├── compose.yaml         # Legacy Docker Compose
├── requirements.txt
├── LICENSE              # MIT
└── README.md
```

---

## 👤 Author

**Ahmed DeBeski (micro)**
Libyan Economic Information and Documentation Center (EIDC)

🔗 [github.com/debeski](https://github.com/debeski)

---

## 📜 License

This project is licensed under the [MIT License](LICENSE) — open source, non-profit.

---

## 📌 Versioning

| Version | Changes |
|---------|---------|
| 0.1.2 | Fixed EXIF date extraction, added Clear button. |
| 0.1.1 | About dialog, MIT License, modern README. |
| 0.1.0 | Multi-image batch support, CustomTkinter UI, smaller binary. |
| 0.0.3 | Windows EXE cross-compilation via Docker/Wine. |
| 0.0.2 | Standalone Linux desktop executable. |
| 0.0.1 | Initial Docker/Gradio release with HEIC support. |
