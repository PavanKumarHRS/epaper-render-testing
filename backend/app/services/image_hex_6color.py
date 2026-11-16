from __future__ import annotations

from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import numpy as np

# 3.68" resolution
# WIDTH = 792
# HEIGHT = 528

WIDTH = 768
HEIGHT = 552

# 4-bit color codes (same as your Java)
COLOR_BLACK = 0x0
COLOR_WHITE = 0x1
COLOR_YELLOW = 0x2
COLOR_RED = 0x3
COLOR_BLUE = 0x5
COLOR_GREEN = 0x6

# RGB + code
PALETTE = [
    # R, G, B, code
    (0, 0, 0, COLOR_BLACK),
    (255, 255, 255, COLOR_WHITE),
    (0, 255, 0, COLOR_GREEN),
    (0, 0, 255, COLOR_BLUE),
    (255, 0, 0, COLOR_RED),
    (255, 255, 0, COLOR_YELLOW),
]


def _nearest_color(r: float, g: float, b: float):
    best = PALETTE[1]  # white default
    best_dist = 1e30
    for pr, pg, pb, code in PALETTE:
        dist = (r - pr) ** 2 + (g - pg) ** 2 + (b - pb) ** 2
        if dist < best_dist:
            best_dist = dist
            best = (pr, pg, pb, code)
    return best


def stucki_dither(img: Image.Image) -> np.ndarray:
    """
    Stucki dithering + serpentine (same weights as your Java).
    Returns 2D array of 4-bit color codes.
    """
    img = img.convert("RGB")
    if img.size != (WIDTH, HEIGHT):
        img = img.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)

    # Rotate 180° (same as your matrix.postRotate(180))
    img = img.rotate(180)

    # Light saturation boost
    img = ImageEnhance.Color(img).enhance(1.25)

    arr = np.array(img).astype(np.float32)
    h, w, _ = arr.shape
    if w % 2 != 0:
        raise ValueError(f"Image width must be even: {w}")

    err = np.zeros_like(arr)
    color_map = np.zeros((h, w), dtype=np.uint8)

    def diffuse(y, x, er, eg, eb, weight):
        if 0 <= y < h and 0 <= x < w:
            f = weight / 42.0
            err[y, x, 0] += er * f
            err[y, x, 1] += eg * f
            err[y, x, 2] += eb * f

    for y in range(h):
        left_to_right = (y % 2 == 0)
        xs = range(w) if left_to_right else range(w - 1, -1, -1)

        for x in xs:
            r = arr[y, x, 0] + err[y, x, 0]
            g = arr[y, x, 1] + err[y, x, 1]
            b = arr[y, x, 2] + err[y, x, 2]

            pr, pg, pb, code = _nearest_color(r, g, b)
            color_map[y, x] = code

            er = r - pr
            eg = g - pg
            eb = b - pb

            if left_to_right:
                diffuse(y, x + 1, er, eg, eb, 8)
                diffuse(y, x + 2, er, eg, eb, 4)

                diffuse(y + 1, x - 2, er, eg, eb, 2)
                diffuse(y + 1, x - 1, er, eg, eb, 4)
                diffuse(y + 1, x, er, eg, eb, 8)
                diffuse(y + 1, x + 1, er, eg, eb, 4)
                diffuse(y + 1, x + 2, er, eg, eb, 2)

                diffuse(y + 2, x - 2, er, eg, eb, 1)
                diffuse(y + 2, x - 1, er, eg, eb, 2)
                diffuse(y + 2, x, er, eg, eb, 4)
                diffuse(y + 2, x + 1, er, eg, eb, 2)
                diffuse(y + 2, x + 2, er, eg, eb, 1)
            else:
                diffuse(y, x - 1, er, eg, eb, 8)
                diffuse(y, x - 2, er, eg, eb, 4)

                diffuse(y + 1, x + 2, er, eg, eb, 2)
                diffuse(y + 1, x + 1, er, eg, eb, 4)
                diffuse(y + 1, x, er, eg, eb, 8)
                diffuse(y + 1, x - 1, er, eg, eb, 4)
                diffuse(y + 1, x - 2, er, eg, eb, 2)

                diffuse(y + 2, x + 2, er, eg, eb, 1)
                diffuse(y + 2, x + 1, er, eg, eb, 2)
                diffuse(y + 2, x, er, eg, eb, 4)
                diffuse(y + 2, x - 1, er, eg, eb, 2)
                diffuse(y + 2, x - 2, er, eg, eb, 1)

    return color_map


def pack_to_hex(color_map: np.ndarray, double_copy: bool = True) -> bytes:
    """
    Pack 2 pixels/byte and wrap with start# ... #end
    Same as your Java output.
    """
    h, w = color_map.shape
    body = bytearray()

    copies = 2 if double_copy else 1
    for _ in range(copies):
        for y in range(h):
            for x in range(0, w, 2):
                c1 = int(color_map[y, x]) & 0x0F
                c2 = int(color_map[y, x + 1]) & 0x0F
                body.append(((c1 << 4) | c2) & 0xFF)

    out = bytearray()
    out.extend(b"start#")
    out.extend(body)
    out.extend(b"#end")
    return bytes(out)


def create_demo_image(text: str = "DEMO 3.68") -> Image.Image:
    """Simple colorful demo image for all devices"""
    img = Image.new("RGB", (WIDTH, HEIGHT), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    # 6 color blocks
    colors = [
        (0, 0, 0),
        (255, 255, 255),
        (255, 0, 0),
        (255, 255, 0),
        (0, 0, 255),
        (0, 255, 0),
    ]
    bw, bh = WIDTH // 3, HEIGHT // 2
    i = 0
    for row in range(2):
        for col in range(3):
            x1, y1 = col * bw, row * bh
            draw.rectangle([x1, y1, x1 + bw, y1 + bh], fill=colors[i])
            i += 1

    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 52
        )
    except Exception:
        font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((WIDTH - tw) // 2, (HEIGHT - th) // 2), text, fill=(0, 0, 0), font=font)
    return img


def generate_6color_hex_from_image(img: Image.Image, double_copy: bool = True) -> str:
    color_map = stucki_dither(img)
    packed = pack_to_hex(color_map, double_copy=double_copy)
    # return as text (same style you used before)
    return packed.decode("latin-1")  # keeps raw bytes as string for API


def generate_6color_demo_hex(device_name: str = "DEMO") -> str:
    img = create_demo_image(text=device_name)
    return generate_6color_hex_from_image(img, double_copy=True)