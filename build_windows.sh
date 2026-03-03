#!/bin/bash
# Cross-compile to Windows EXE using Docker (Wine-based)
set -e

echo "Starting Windows Build..."
rm -rf build/ *.spec

docker run --rm -v "$(pwd):/src" batonogov/pyinstaller-windows \
    "pip install -r requirements.txt && \
     pyinstaller --noconfirm --onefile --windowed \
     --add-data 'fonts/;fonts/' \
     --paths 'app/' \
     --collect-data 'customtkinter' \
     --hidden-import 'PIL' \
     --hidden-import 'pillow_heif' \
     --hidden-import 'dateutil' \
     --hidden-import 'customtkinter' \
     --name 'ImageTagger' \
     --clean \
     app/gui_lite.py"

echo "Build complete! → dist/ImageTagger.exe"
