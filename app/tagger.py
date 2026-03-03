import os
import sys
import math
from PIL import Image, ImageDraw, ImageFont, ExifTags
from pillow_heif import register_heif_opener
from datetime import datetime
from dateutil import parser

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# Register HEIF opener to support .heic files
register_heif_opener()

def get_exif_date(img):
    """Extract 'Date Taken' from EXIF data."""
    try:
        exif = img.getexif()
        if exif:
            # DateTimeOriginal (36867) lives in the EXIF sub-IFD (IFD 0x8769)
            exif_ifd = exif.get_ifd(0x8769)
            if exif_ifd:
                for tag_id in [36867, 36868]:  # DateTimeOriginal, DateTimeDigitized
                    if tag_id in exif_ifd:
                        return exif_ifd[tag_id]

            # Fallback: check root IFD for DateTime (306)
            if 306 in exif:
                return exif[306]

        # Fallback: try the legacy _getexif() method (works on some JPEGs)
        if hasattr(img, '_getexif') and img._getexif():
            legacy = img._getexif()
            for tag_id in [36867, 36868, 306]:
                if tag_id in legacy:
                    return legacy[tag_id]

    except Exception as e:
        print(f"EXIF error: {e}")
    return None

def format_date(date_val):
    """Helper to format various date inputs into yyyy-mm-dd."""
    if not date_val:
        return datetime.now().strftime("%Y-%m-%d")
    
    try:
        # EXIF dates are often 'YYYY:MM:DD HH:MM:SS'
        if isinstance(date_val, str) and ":" in date_val[:10]:
            parts = date_val.split(" ")[0].split(":")
            if len(parts) == 3:
                return f"{parts[0]}-{parts[1]}-{parts[2]}"
        
        dt = parser.parse(str(date_val))
        return dt.strftime("%Y-%m-%d")
    except Exception:
        return datetime.now().strftime("%Y-%m-%d")

def apply_tag(input_image, name, date_type, custom_date_str=None):
    """
    Applies a glassmorphic tag to the bottom-right of the image.
    input_image: PIL Image object
    """
    # 1. Determine the date
    final_date = ""
    if date_type == "taken":
        exif_date = get_exif_date(input_image)
        final_date = format_date(exif_date)
    elif date_type == "custom":
        final_date = format_date(custom_date_str)
    else:  # today
        final_date = datetime.now().strftime("%Y-%m-%d")

    # 2. Prepare for drawing
    # Work on a copy to avoid mutating original
    img = input_image.convert("RGBA")
    width, height = img.size
    
    # Scale dimensions based on image height (target ~3% of height for text)
    base_size = max(width, height)
    font_size = int(base_size * 0.02) 
    if font_size < 12: font_size = 12
    
    # Load font
    try:
        # In EXE version, we'll bundle the font in a local folder
        font_paths = [
            resource_path("fonts/DejaVuSans-Bold.ttf"),
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ]
        font = None
        for p in font_paths:
            if os.path.exists(p):
                font = ImageFont.truetype(p, font_size)
                break
        if not font:
            font = ImageFont.load_default()
    except:
        font = ImageFont.load_default()

    # 3. Calculate Tag size
    full_text = f"{name.upper()} - {final_date}"
    
    # Get text bounds
    draw = ImageDraw.Draw(img)
    text_bbox = draw.textbbox((0, 0), full_text, font=font)
    
    text_w = text_bbox[2] - text_bbox[0]
    text_h = text_bbox[3] - text_bbox[1]
    
    padding = int(font_size * 0.8)
    rect_w = text_w + padding * 2
    rect_h = text_h + padding * 2
    
    margin = int(base_size * 0.02)
    
    # Position: Bottom-Right
    rect_x1 = width - rect_w - margin
    rect_y1 = height - rect_h - margin
    rect_x2 = width - margin
    rect_y2 = height - margin
    
    # 4. Draw Tag (Glassmorphism effect)
    # Background layer for blur/transparency
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d_overlay = ImageDraw.Draw(overlay)
    
    # Rounded rectangle background (75% transparent = 64/255)
    corner_radius = int(font_size * 0.5)
    d_overlay.rounded_rectangle(
        [rect_x1, rect_y1, rect_x2, rect_y2],
        radius=corner_radius,
        fill=(0, 0, 0, 64), # 75% transparent
        outline=(255, 255, 255, 30), # Subtle border
        width=1
    )
    
    # Render text on overlay
    text_x = rect_x1 + padding
    text_y = rect_y1 + padding
    
    # White text with slight transparency
    d_overlay.text((text_x, text_y), full_text, font=font, fill=(255, 255, 255, 220))
    
    # Composite
    out = Image.alpha_composite(img, overlay)
    return out.convert("RGB")
