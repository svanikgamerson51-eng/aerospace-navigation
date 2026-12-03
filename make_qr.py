"""
make_qr.py — makes a printable QR code for your website link.

Usage:
    python make_qr.py https://your-app-name.onrender.com

It saves qr_code.png (with the project title and link printed under it).
"""

import sys

import qrcode
from PIL import Image, ImageDraw, ImageFont

TITLE = "3D Geometry & Rotational Matrices in Aerospace Navigation"


def font(size):
    for name in ("DejaVuSans-Bold.ttf", "arialbd.ttf", "Arial Bold.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def make(url, out="qr_code.png"):
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=14, border=3)
    qr.add_data(url)
    qr.make(fit=True)
    code = qr.make_image(fill_color="#0b1220", back_color="white").convert("RGB")

    w, h = code.size
    canvas = Image.new("RGB", (w, h + 150), "white")
    canvas.paste(code, (0, 0))
    d = ImageDraw.Draw(canvas)
    f_title, f_text = font(26), font(20)
    for text, f, y in (("Scan to try our simulation", f_title, h + 10),
                       (TITLE, f_text, h + 55),
                       (url, f_text, h + 95)):
        tw = d.textlength(text, font=f)
        d.text(((w - tw) / 2, y), text, fill="#0b1220", font=f)
    canvas.save(out)
    print("Saved", out, "for", url)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python make_qr.py https://your-app-name.onrender.com")
        sys.exit(1)
    make(sys.argv[1])
