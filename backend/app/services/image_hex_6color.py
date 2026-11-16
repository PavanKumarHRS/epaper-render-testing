# from __future__ import annotations
#
# from PIL import Image, ImageDraw, ImageFont, ImageEnhance
# import numpy as np
#
# WIDTH = 768
# HEIGHT = 552
#
# # 4-bit color codes (same as your Java)
# COLOR_BLACK = 0x0
# COLOR_WHITE = 0x1
# COLOR_YELLOW = 0x2
# COLOR_RED = 0x3
# COLOR_BLUE = 0x5
# COLOR_GREEN = 0x6
#
# # RGB + code
# PALETTE = [
#     # R, G, B, code
#     (0, 0, 0, COLOR_BLACK),
#     (255, 255, 255, COLOR_WHITE),
#     (0, 255, 0, COLOR_GREEN),
#     (0, 0, 255, COLOR_BLUE),
#     (255, 0, 0, COLOR_RED),
#     (255, 255, 0, COLOR_YELLOW),
# ]
#
#
# def _nearest_color(r: float, g: float, b: float):
#     best = PALETTE[1]  # white default
#     best_dist = 1e30
#     for pr, pg, pb, code in PALETTE:
#         dist = (r - pr) ** 2 + (g - pg) ** 2 + (b - pb) ** 2
#         if dist < best_dist:
#             best_dist = dist
#             best = (pr, pg, pb, code)
#     return best
#
#
# def stucki_dither(img: Image.Image) -> np.ndarray:
#     """
#     Stucki dithering + serpentine (same weights as your Java).
#     Returns 2D array of 4-bit color codes.
#     """
#     img = img.convert("RGB")
#     if img.size != (WIDTH, HEIGHT):
#         img = img.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
#
#     # Rotate 180° (same as your matrix.postRotate(180))
#     img = img.rotate(180)
#
#     # Light saturation boost
#     img = ImageEnhance.Color(img).enhance(1.25)
#
#     arr = np.array(img).astype(np.float32)
#     h, w, _ = arr.shape
#     if w % 2 != 0:
#         raise ValueError(f"Image width must be even: {w}")
#
#     err = np.zeros_like(arr)
#     color_map = np.zeros((h, w), dtype=np.uint8)
#
#     def diffuse(y, x, er, eg, eb, weight):
#         if 0 <= y < h and 0 <= x < w:
#             f = weight / 42.0
#             err[y, x, 0] += er * f
#             err[y, x, 1] += eg * f
#             err[y, x, 2] += eb * f
#
#     for y in range(h):
#         left_to_right = (y % 2 == 0)
#         xs = range(w) if left_to_right else range(w - 1, -1, -1)
#
#         for x in xs:
#             r = arr[y, x, 0] + err[y, x, 0]
#             g = arr[y, x, 1] + err[y, x, 1]
#             b = arr[y, x, 2] + err[y, x, 2]
#
#             pr, pg, pb, code = _nearest_color(r, g, b)
#             color_map[y, x] = code
#
#             er = r - pr
#             eg = g - pg
#             eb = b - pb
#
#             if left_to_right:
#                 diffuse(y, x + 1, er, eg, eb, 8)
#                 diffuse(y, x + 2, er, eg, eb, 4)
#
#                 diffuse(y + 1, x - 2, er, eg, eb, 2)
#                 diffuse(y + 1, x - 1, er, eg, eb, 4)
#                 diffuse(y + 1, x, er, eg, eb, 8)
#                 diffuse(y + 1, x + 1, er, eg, eb, 4)
#                 diffuse(y + 1, x + 2, er, eg, eb, 2)
#
#                 diffuse(y + 2, x - 2, er, eg, eb, 1)
#                 diffuse(y + 2, x - 1, er, eg, eb, 2)
#                 diffuse(y + 2, x, er, eg, eb, 4)
#                 diffuse(y + 2, x + 1, er, eg, eb, 2)
#                 diffuse(y + 2, x + 2, er, eg, eb, 1)
#             else:
#                 diffuse(y, x - 1, er, eg, eb, 8)
#                 diffuse(y, x - 2, er, eg, eb, 4)
#
#                 diffuse(y + 1, x + 2, er, eg, eb, 2)
#                 diffuse(y + 1, x + 1, er, eg, eb, 4)
#                 diffuse(y + 1, x, er, eg, eb, 8)
#                 diffuse(y + 1, x - 1, er, eg, eb, 4)
#                 diffuse(y + 1, x - 2, er, eg, eb, 2)
#
#                 diffuse(y + 2, x + 2, er, eg, eb, 1)
#                 diffuse(y + 2, x + 1, er, eg, eb, 2)
#                 diffuse(y + 2, x, er, eg, eb, 4)
#                 diffuse(y + 2, x - 1, er, eg, eb, 2)
#                 diffuse(y + 2, x - 2, er, eg, eb, 1)
#
#     return color_map
#
#
# def pack_to_hex(color_map: np.ndarray, double_copy: bool = True) -> bytes:
#     """
#     Pack 2 pixels/byte and wrap with start# ... #end
#     Same as your Java output.
#     """
#     h, w = color_map.shape
#     body = bytearray()
#
#     copies = 2 if double_copy else 1
#     for _ in range(copies):
#         for y in range(h):
#             for x in range(0, w, 2):
#                 c1 = int(color_map[y, x]) & 0x0F
#                 c2 = int(color_map[y, x + 1]) & 0x0F
#                 body.append(((c1 << 4) | c2) & 0xFF)
#
#     out = bytearray()
#     out.extend(b"start#")
#     out.extend(body)
#     out.extend(b"#end")
#     return bytes(out)
#
#
# def create_demo_image(text: str = "DEMO 3.68") -> Image.Image:
#     """Simple colorful demo image for all devices"""
#     img = Image.new("RGB", (WIDTH, HEIGHT), (255, 255, 255))
#     draw = ImageDraw.Draw(img)
#
#     # 6 color blocks
#     colors = [
#         (0, 0, 0),
#         (255, 255, 255),
#         (255, 0, 0),
#         (255, 255, 0),
#         (0, 0, 255),
#         (0, 255, 0),
#     ]
#     bw, bh = WIDTH // 3, HEIGHT // 2
#     i = 0
#     for row in range(2):
#         for col in range(3):
#             x1, y1 = col * bw, row * bh
#             draw.rectangle([x1, y1, x1 + bw, y1 + bh], fill=colors[i])
#             i += 1
#
#     try:
#         font = ImageFont.truetype(
#             "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 52
#         )
#     except Exception:
#         font = ImageFont.load_default()
#
#     bbox = draw.textbbox((0, 0), text, font=font)
#     tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
#     draw.text(((WIDTH - tw) // 2, (HEIGHT - th) // 2), text, fill=(0, 0, 0), font=font)
#     return img
#
#
# def generate_6color_hex_from_image(img: Image.Image, double_copy: bool = True) -> str:
#     color_map = stucki_dither(img)
#     packed = pack_to_hex(color_map, double_copy=double_copy)
#     # return as text (same style you used before)
#     return packed.decode("latin-1")  # keeps raw bytes as string for API
#
#
# def generate_6color_demo_hex(device_name: str = "DEMO") -> str:
#     img = create_demo_image(text=device_name)
#     return generate_6color_hex_from_image(img, double_copy=True)




from __future__ import annotations

from PIL import Image, ImageDraw, ImageFont
import numpy as np
import math


# =========================================================
# IMAGE CONFIGURATION
# =========================================================

WIDTH = 768
HEIGHT = 552

SATURATION = 1.25

DOUBLE_COPY = True

# Supported end markers (same as Java)
SELECTED_END_MARKER = "#end"


# =========================================================
# 4-BIT COLOR CODES (SAME AS JAVA)
# =========================================================

COLOR_BLACK = 0x0
COLOR_WHITE = 0x1
COLOR_YELLOW = 0x2
COLOR_RED = 0x3
COLOR_BLUE = 0x5
COLOR_GREEN = 0x6


# =========================================================
# RGB PALETTE
# =========================================================

PALETTE = [
    (0, 0, 0, COLOR_BLACK),
    (255, 255, 255, COLOR_WHITE),
    (0, 255, 0, COLOR_GREEN),
    (0, 0, 255, COLOR_BLUE),
    (255, 0, 0, COLOR_RED),
    (255, 255, 0, COLOR_YELLOW),
]


# =========================================================
# END MARKERS (SAME AS JAVA)
# =========================================================

END_MARKERS = {
    "#end": b"#end",
}


# =========================================================
# JAVA-COMPATIBLE ROUNDING
# Math.round(float) for non-negative values
# =========================================================

def java_round(value: float) -> int:
    return math.floor(value + 0.5)


def clamp_8bit(value: float) -> int:
    return max(0, min(255, java_round(value)))


# =========================================================
# ANDROID COLOR MATRIX SATURATION
# Equivalent in principle to:
#
# ColorMatrix cm = new ColorMatrix();
# cm.setSaturation(1.25f);
#
# =========================================================

def apply_saturation(img: Image.Image,
                     saturation: float = SATURATION) -> Image.Image:

    arr = np.asarray(
        img.convert("RGB"),
        dtype=np.float32
    )

    inv_sat = np.float32(1.0 - saturation)

    # Android ColorMatrix.setSaturation coefficients
    R = np.float32(0.213) * inv_sat
    G = np.float32(0.715) * inv_sat
    B = np.float32(0.072) * inv_sat

    # Matrix:
    # [R + sat, G,       B      ]
    # [R,       G + sat, B      ]
    # [R,       G,       B + sat]

    red = (
        arr[:, :, 0] * (R + saturation)
        + arr[:, :, 1] * G
        + arr[:, :, 2] * B
    )

    green = (
        arr[:, :, 0] * R
        + arr[:, :, 1] * (G + saturation)
        + arr[:, :, 2] * B
    )

    blue = (
        arr[:, :, 0] * R
        + arr[:, :, 1] * G
        + arr[:, :, 2] * (B + saturation)
    )

    result = np.stack(
        [red, green, blue],
        axis=2
    )

    # Convert back to 8-bit RGB.
    # Java Bitmap stores 8-bit channels.
    result = np.floor(
        np.clip(result, 0, 255) + 0.5
    ).astype(np.uint8)

    return Image.fromarray(result, "RGB")


# =========================================================
# NEAREST COLOR
# IMPORTANT:
# Java rounds and clamps RGB before palette selection.
# =========================================================

def nearest_color(r: float, g: float, b: float):

    ri = clamp_8bit(r)
    gi = clamp_8bit(g)
    bi = clamp_8bit(b)

    best = PALETTE[1]

    best_dist = float("inf")

    for pr, pg, pb, code in PALETTE:

        dr = ri - pr
        dg = gi - pg
        db = bi - pb

        dist = (
            dr * dr
            + dg * dg
            + db * db
        )

        if dist < best_dist:

            best_dist = dist

            best = (pr, pg, pb, code)

    return best


# =========================================================
# STUCKI DITHERING
# SAME WEIGHTS AND SERPENTINE AS JAVA
# =========================================================

def stucki_dither(img: Image.Image) -> np.ndarray:

    """
    Java-compatible Stucki dithering.

    Returns:
        2D numpy array containing 4-bit color codes.
    """

    img = img.convert("RGB")

    # Java code does not resize the image.
    # Therefore, dimensions must match.
    if img.size != (WIDTH, HEIGHT):

        raise ValueError(
            f"Image must be {WIDTH}x{HEIGHT}. "
            f"Received {img.width}x{img.height}. "
            "Resize before calling this function "
            "using the same preprocessing as Java."
        )

    # -----------------------------------------------------
    # Rotate 180 degrees
    # -----------------------------------------------------

    img = img.rotate(180)

    # -----------------------------------------------------
    # Saturation boost
    # -----------------------------------------------------

    img = apply_saturation(img, SATURATION)

    arr = np.array(
        img,
        dtype=np.float32
    )

    h, w, _ = arr.shape

    if w % 2 != 0:
        raise ValueError("Image width must be even")

    # Error buffers
    err = np.zeros(
        (h, w, 3),
        dtype=np.float32
    )

    color_map = np.zeros(
        (h, w),
        dtype=np.uint8
    )

    # -----------------------------------------------------
    # Error diffusion helper
    # -----------------------------------------------------

    def diffuse(y, x, er, eg, eb, weight):

        if 0 <= y < h and 0 <= x < w:

            factor = weight / 42.0

            err[y, x, 0] += er * factor
            err[y, x, 1] += eg * factor
            err[y, x, 2] += eb * factor

    # -----------------------------------------------------
    # Main dithering loop
    # -----------------------------------------------------

    for y in range(h):

        left_to_right = (y % 2 == 0)

        if left_to_right:
            xs = range(w)
        else:
            xs = range(w - 1, -1, -1)

        for x in xs:

            # Original RGB + accumulated error
            r = float(arr[y, x, 0] + err[y, x, 0])
            g = float(arr[y, x, 1] + err[y, x, 1])
            b = float(arr[y, x, 2] + err[y, x, 2])

            # Find nearest colour using Java rounding
            pr, pg, pb, code = nearest_color(r, g, b)

            color_map[y, x] = code

            # IMPORTANT:
            # Same as Java:
            # er = r - pr
            # eg = g - pg
            # eb = b - pb

            er = r - pr
            eg = g - pg
            eb = b - pb

            # -------------------------------------------------
            # Left-to-right diffusion
            # -------------------------------------------------

            if left_to_right:

                # Current row
                diffuse(y, x + 1, er, eg, eb, 8)
                diffuse(y, x + 2, er, eg, eb, 4)

                # Next row
                diffuse(y + 1, x - 2, er, eg, eb, 2)
                diffuse(y + 1, x - 1, er, eg, eb, 4)
                diffuse(y + 1, x,     er, eg, eb, 8)
                diffuse(y + 1, x + 1, er, eg, eb, 4)
                diffuse(y + 1, x + 2, er, eg, eb, 2)

                # Row +2
                diffuse(y + 2, x - 2, er, eg, eb, 1)
                diffuse(y + 2, x - 1, er, eg, eb, 2)
                diffuse(y + 2, x,     er, eg, eb, 4)
                diffuse(y + 2, x + 1, er, eg, eb, 2)
                diffuse(y + 2, x + 2, er, eg, eb, 1)

            # -------------------------------------------------
            # Right-to-left diffusion (mirrored)
            # -------------------------------------------------

            else:

                # Current row
                diffuse(y, x - 1, er, eg, eb, 8)
                diffuse(y, x - 2, er, eg, eb, 4)

                # Next row
                diffuse(y + 1, x + 2, er, eg, eb, 2)
                diffuse(y + 1, x + 1, er, eg, eb, 4)
                diffuse(y + 1, x,     er, eg, eb, 8)
                diffuse(y + 1, x - 1, er, eg, eb, 4)
                diffuse(y + 1, x - 2, er, eg, eb, 2)

                # Row +2
                diffuse(y + 2, x + 2, er, eg, eb, 1)
                diffuse(y + 2, x + 1, er, eg, eb, 2)
                diffuse(y + 2, x,     er, eg, eb, 4)
                diffuse(y + 2, x - 1, er, eg, eb, 2)
                diffuse(y + 2, x - 2, er, eg, eb, 1)

    return color_map


# =========================================================
# PACK IMAGE INTO 4-BIT HEX
#
# 2 pixels = 1 byte
#
# First pixel  = Upper nibble
# Second pixel = Lower nibble
#
# =========================================================

def pack_to_hex(
    color_map: np.ndarray,
    double_copy: bool = DOUBLE_COPY,
    end_marker: str = SELECTED_END_MARKER
) -> bytes:

    h, w = color_map.shape

    if w % 2 != 0:
        raise ValueError("Image width must be even")

    if end_marker not in END_MARKERS:
        raise ValueError(
            f"Invalid end marker: {end_marker}"
        )

    body = bytearray()

    copies = 2 if double_copy else 1

    for _ in range(copies):

        for y in range(h):

            for x in range(0, w, 2):

                c1 = int(color_map[y, x]) & 0x0F

                c2 = int(color_map[y, x + 1]) & 0x0F

                packed_byte = (
                    (c1 << 4) | c2
                ) & 0xFF

                body.append(packed_byte)

    # -----------------------------------------------------
    # Start marker
    # -----------------------------------------------------

    output = bytearray()

    output.extend(b"start#")

    # Image data
    output.extend(body)

    # -----------------------------------------------------
    # Configurable end marker
    # -----------------------------------------------------

    end_bytes = END_MARKERS[end_marker]

    output.extend(end_bytes)

    return bytes(output)


# =========================================================
# GENERATE IMAGE HEX DATA
# =========================================================

def generate_6color_hex_from_image(
    img: Image.Image,
    double_copy: bool = DOUBLE_COPY,
    end_marker: str = SELECTED_END_MARKER
) -> bytes:

    color_map = stucki_dither(img)

    packed = pack_to_hex(
        color_map,
        double_copy=double_copy,
        end_marker=end_marker
    )

    return packed


# =========================================================
# DEMO IMAGE
# =========================================================


def create_demo_image(text: str = "RIGHTO 3.68") -> Image.Image:

    img = Image.new("RGB", (WIDTH, HEIGHT), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    # 1. Colourful gradient sky
    for y in range(HEIGHT):

        t = y / HEIGHT

        r = int(30 + (255 - 30) * t)
        g = int(80 + (220 - 80) * t)
        b = int(180 + (255 - 180) * t)

        draw.line(
            [(0, y), (WIDTH, y)],
            fill=(r, g, b)
        )

    # 2. Sun
    draw.ellipse(
        (WIDTH - 190, 45, WIDTH - 80, 155),
        fill=(255, 255, 0)
    )

    # 3. Background mountains
    draw.polygon(
        [
            (0, 360),
            (150, 160),
            (300, 360),
            (450, 180),
            (650, 370),
            (WIDTH, 200),
            (WIDTH, 430),
            (0, 430)
        ],
        fill=(0, 0, 255)
    )

    # 4. Foreground mountains
    draw.polygon(
        [
            (0, 420),
            (180, 270),
            (350, 440),
            (520, 290),
            (WIDTH, 440),
            (WIDTH, HEIGHT),
            (0, HEIGHT)
        ],
        fill=(0, 255, 0)
    )

    # 5. Colourful flowers
    flower_colors = [
        (255, 0, 0),
        (255, 255, 0),
        (0, 0, 255),
        (255, 255, 255)
    ]

    positions = [
        (100, 470),
        (220, 510),
        (400, 475),
        (590, 510),
        (700, 460)
    ]

    for i, (cx, cy) in enumerate(positions):

        color = flower_colors[i % len(flower_colors)]

        for angle in range(0, 360, 90):

            import math

            rad = math.radians(angle)

            px = cx + int(15 * math.cos(rad))
            py = cy + int(15 * math.sin(rad))

            draw.ellipse(
                (px - 12, py - 12, px + 12, py + 12),
                fill=color
            )

        draw.ellipse(
            (cx - 8, cy - 8, cx + 8, cy + 8),
            fill=(255, 255, 0)
        )

    # 6. Colourful decorative circles
    draw.ellipse(
        (35, 35, 100, 100),
        fill=(255, 0, 0)
    )

    draw.ellipse(
        (120, 60, 165, 105),
        fill=(0, 255, 0)
    )

    draw.ellipse(
        (200, 35, 250, 85),
        fill=(255, 255, 0)
    )

    # 7. Text
    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            48
        )
    except Exception:
        font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), text, font=font)

    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]

    tx = (WIDTH - tw) // 2
    ty = 15

    # Black text outline
    draw.text(
        (tx, ty),
        text,
        fill=(255, 255, 255),
        font=font,
        stroke_width=3,
        stroke_fill=(0, 0, 0)
    )

    return img

# =========================================================
# DEMO HEX GENERATOR
# =========================================================

def generate_6color_demo_hex(
    device_name: str = "DEMO"
) -> bytes:

    img = create_demo_image(
        text=device_name
    )

    return generate_6color_hex_from_image(
        img,
        double_copy=True,
        end_marker=SELECTED_END_MARKER
    )


# =========================================================
# SAVE OUTPUT
# =========================================================

def save_hex_file(
    data: bytes,
    filename: str = "output.bin"
):

    with open(filename, "wb") as f:
        f.write(data)

    print("File saved:", filename)
    print("Total bytes:", len(data))

    print("Start marker:", data[:6].hex(" ").upper())

    print("End marker:", data[-4:].hex(" ").upper())

    print("First 20 image bytes:", data[6:26].hex(" ").upper())


# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":

    # Create demo image
    img = create_demo_image("DEMO 3.68")

    # Generate binary HEX payload
    data = generate_6color_hex_from_image(
        img,
        double_copy=True,
        end_marker="#end"
    )

    # Save binary output
    save_hex_file(
        data,
        "six_color_output.bin"
    )

    # Print actual HEX representation of initial bytes
    print("\nFirst 50 bytes in HEX:")

    print(data[:50].hex(" ").upper())

    print("\nExpected total size:")

    expected = 6 + ((WIDTH // 2) * HEIGHT * 2) + 4

    print(expected)

    print("Actual total size:")
    print(len(data))
