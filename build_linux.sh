#!/bin/bash
set -e

# Check for python3-tk (required for CustomTkinter)
if ! python3 -c "import tkinter" 2>/dev/null; then
    echo "ERROR: python3-tk is not installed. Run: sudo apt install python3-tk"
    exit 1
fi

# Recreate venv with system-site-packages so tkinter is available
if [ ! -d "venv" ] || [ ! -f "venv/.system_site" ]; then
    echo "Creating virtual environment (with system-site-packages for tkinter)..."
    rm -rf venv
    python3 -m venv --system-site-packages venv
    touch venv/.system_site
fi
source venv/bin/activate

echo "Installing requirements..."
pip install --upgrade pip -q
pip install -r requirements.txt -q

echo "Building standalone executable..."
pyinstaller --noconfirm --onefile --windowed \
    --add-data "fonts/:fonts/" \
    --paths "app/" \
    --collect-data "customtkinter" \
    --hidden-import "PIL" \
    --hidden-import "pillow_heif" \
    --hidden-import "dateutil" \
    --hidden-import "customtkinter" \
    --name "ImageTagger" \
    --clean \
    app/gui_lite.py

deactivate
echo "Build complete! → dist/ImageTagger"
