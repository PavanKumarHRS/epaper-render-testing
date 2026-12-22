"""
Per-user controls stored on the users table:

  allowed_panels   '3.52-3c,2.9-bw,3.68-6c'   which tag hardware the user owns (see PANELS)
                                              NULL = fall back to the two columns below
  allowed_sizes    '3.52,3.68'                (older setting) NULL = every size
  allowed_colors   'black,white,red'          (older setting) NULL = all six colours
  payment_received 1 / 0                      default 1 (existing users keep working)
  paid_until       DATE or NULL               NULL = no expiry

A "panel" = a display size + its colour mode. Colours depend on the panel, so the
user picks a panel in the dashboard and the colours follow from it.

Payment is OK when payment_received = 1 AND (paid_until is empty OR not yet passed).
An unpaid user can still log in and look around, but cannot SEND to tags.
"""
from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends

from app.security import get_current_user
from app.services.database import get_connection

router = APIRouter(prefix="/api/permissions", tags=["Permissions"])

ALL_SIZES = ["3.52", "3.68", "2.9"]
ALL_COLORS = ["black", "white", "yellow", "red", "blue", "green"]

# Tag hardware catalogue.  ready=False -> listed but cannot be sent to yet,
# because the app has no encoder for that panel's payload format.
PANELS = [
    {"id": "3.52-bw", "size": "3.52", "label": "3.52 Inch - Black & White",
     "colors": ["black", "white"], "ready": True, "format": "threeColor"},
    {"id": "3.52-3c", "size": "3.52", "label": "3.52 Inch - Three Colour",
     "colors": ["black", "white", "red"], "ready": True, "format": "threeColor"},
    # 2.9" formats follow the Flutter app: B&W = one 1-bit layer, four colour = 2 bits per pixel
    {"id": "2.9-bw", "size": "2.9", "label": "2.9 Inch - Black & White",
     "colors": ["black", "white"], "ready": True, "format": "bw29"},
    {"id": "2.9-4c", "size": "2.9", "label": "2.9 Inch - Four Colour",
     "colors": ["black", "white", "red", "yellow"], "ready": True, "format": "fourColor29"},
    # older web-app format for 2.9" tags that take the two-layer black/red data
    {"id": "2.9-3c", "size": "2.9", "label": "2.9 Inch - Three Colour",
     "colors": ["black", "white", "red"], "ready": True, "format": "threeColor"},
    {"id": "3.68-6c", "size": "3.68", "label": "3.68 Inch - Six Colour",
     "colors": list(ALL_COLORS), "ready": True, "format": "sixColor368"},
]

# 3.68" panel: colour code stored per pixel (see PALETTE_368 in imageHex.js)
_CODE_TO_COLOR = {0x0: "black", 0x1: "white", 0x2: "yellow", 0x3: "red", 0x5: "blue", 0x6: "green"}
_MAP_BYTES_368 = (768 // 2) * 552  # 211,968

# 2.9" panels are 128 x 296: hex characters between "start#" and "#end"
_EXPECTED_HEX_CHARS = {"bw29": (128 * 296) // 8 * 2, "fourColor29": (128 * 296) // 4 * 2}  # 9,472 / 18,944


# --------------------------------------------------------------------------
# Columns
# --------------------------------------------------------------------------

def ensure_permission_columns() -> None:
    conn = get_connection()
    try:
        cur = conn.cursor()
        for col, ddl in (
            ("allowed_panels", "ALTER TABLE users ADD COLUMN allowed_panels VARCHAR(200) NULL"),
            ("allowed_sizes", "ALTER TABLE users ADD COLUMN allowed_sizes VARCHAR(100) NULL"),
            ("allowed_colors", "ALTER TABLE users ADD COLUMN allowed_colors VARCHAR(100) NULL"),
            # DEFAULT 1: every existing customer stays active after this update
            ("payment_received", "ALTER TABLE users ADD COLUMN payment_received TINYINT(1) NOT NULL DEFAULT 1"),
            ("paid_until", "ALTER TABLE users ADD COLUMN paid_until DATE NULL"),
        ):
            cur.execute("SHOW COLUMNS FROM users LIKE %s", (col,))
            if cur.fetchone() is None:
                cur.execute(ddl)
        conn.commit()
        cur.close()
    finally:
        conn.close()


# --------------------------------------------------------------------------
# Read
# --------------------------------------------------------------------------

def _parse_list(raw: Optional[str], universe: List[str], lower: bool, always: tuple = ()) -> List[str]:
    """NULL / empty -> everything. Otherwise only known values, in the universe's order."""
    if raw is None or not str(raw).strip():
        return list(universe)
    items = {x.strip().lower() if lower else x.strip() for x in str(raw).split(",") if x.strip()}
    items.update(always)
    return [u for u in universe if u in items]


def build_permissions(row: Optional[dict]) -> dict:
    """Pure function: users row -> permissions (easy to test)."""
    if not row:
        return {
            "payment_ok": False, "payment_received": False, "paid_until": None,
            "panels": [], "allowed_sizes": [], "allowed_colors": [],
        }

    raw_panels = (row.get("allowed_panels") or "").strip()
    if raw_panels:
        ids = {x.strip().lower() for x in raw_panels.split(",") if x.strip()}
        panels = [dict(p) for p in PANELS if p["id"] in ids]
    else:
        # older settings: sizes + colours. Each size's panel is kept, its colours are
        # limited to the allowed ones (black and white are always allowed).
        sizes = _parse_list(row.get("allowed_sizes"), ALL_SIZES, lower=False)
        colors = set(_parse_list(row.get("allowed_colors"), ALL_COLORS, lower=True,
                                 always=("black", "white")))
        panels = []
        for p in PANELS:
            if p["size"] in sizes:
                q = dict(p)
                q["colors"] = [c for c in p["colors"] if c in colors]
                panels.append(q)

    usable = [p for p in panels if p["ready"]]
    return {
        "payment_ok": bool(row.get("payment_ok")),
        "payment_received": bool(row.get("payment_received")),
        "paid_until": str(row["paid_until"]) if row.get("paid_until") else None,
        "panels": panels,
        # sizes the user can really send to (panels the app can encode)
        "allowed_sizes": [z for z in ALL_SIZES if any(p["size"] == z for p in usable)],
        # union of colours over usable panels (the server checks per size, see below)
        "allowed_colors": [c for c in ALL_COLORS if any(c in p["colors"] for p in usable)],
    }


def get_permissions(user_id: int) -> dict:
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT allowed_panels, allowed_sizes, allowed_colors, payment_received, paid_until,
                   (payment_received = 1
                    AND (paid_until IS NULL OR paid_until >= CURDATE())) AS payment_ok
            FROM users WHERE id = %s
            """,
            (int(user_id),),
        )
        row = cur.fetchone()
        cur.close()
    finally:
        conn.close()
    return build_permissions(row)


def colors_for_size(perms: dict, display_size: str) -> set:
    """Colours allowed on tags of this size (union over the user's usable panels of that size)."""
    out = set()
    for p in perms["panels"]:
        if p["ready"] and p["size"] == str(display_size):
            out.update(p["colors"])
    return out


# --------------------------------------------------------------------------
# Checks used when the user clicks Send  (return None = OK, or an error text)
# --------------------------------------------------------------------------

def _usable_panel(perms: dict, panel_id: Optional[str]) -> Optional[dict]:
    return next((p for p in perms["panels"] if p["ready"] and p["id"] == panel_id), None)


def check_send_allowed(user_id: Optional[int], display_size: str,
                       panel: Optional[str] = None) -> Optional[str]:
    """Payment + display size (+ the chosen panel, when the dashboard sends it)."""
    if user_id is None:
        return None  # the gateway check already rejects a missing user_id
    p = get_permissions(user_id)
    if not p["payment_ok"]:
        if p["payment_received"] and p["paid_until"]:
            return f"Your subscription expired on {p['paid_until']}. Please renew to send to tags."
        return "Payment not received. Sending to tags is disabled until payment is confirmed."
    if panel:
        chosen = _usable_panel(p, panel)
        if chosen is None:
            return f"Panel '{panel}' is not enabled for your account."
        if chosen["size"] != str(display_size):
            return f"Panel '{panel}' does not match display size {display_size}\"."
        return None
    if str(display_size) not in p["allowed_sizes"]:
        return f"Display size {display_size}\" is not enabled for your account."
    return None


def colors_used(payload: bytes, display_size: str, fmt: Optional[str] = None) -> Optional[set]:
    """Colours a payload really contains, or None if its layout is not recognised."""
    if not payload.startswith(b"start#") or not payload.endswith(b"#end"):
        return None

    if fmt is None:
        fmt = "sixColor368" if str(display_size) == "3.68" else "threeColor"

    if fmt == "bw29":
        # one 1-bit layer (white = 1): only black and white can be in it
        return {"black", "white"}

    if fmt == "fourColor29":
        # hex text, 2 bits per pixel, 4 pixels per byte (same as the Flutter app)
        # codes 0 black, 1 white, 2 yellow, 3 red   (keep in sync with imageHex.js)
        try:
            body = bytes.fromhex(payload[6:-4].decode("ascii"))
        except ValueError:
            return None
        names = {0: "black", 1: "white", 2: "yellow", 3: "red"}
        used = set()
        for b in set(body):
            for shift in (6, 4, 2, 0):
                used.add(names[(b >> shift) & 3])
        return used

    if fmt == "sixColor368":
        body = payload[6:6 + _MAP_BYTES_368]
        if len(body) < _MAP_BYTES_368:
            return None
        used = set()
        for b in set(body):  # at most 256 distinct byte values
            for code in (b >> 4, b & 0x0F):
                name = _CODE_TO_COLOR.get(code)
                if name:
                    used.add(name)
        return used

    # 3.52" / 2.9": "start#" + blackLayerHex + "2A" + redLayerHex + "#end"
    inner = payload[6:-4].decode("ascii", "ignore").upper()
    if len(inner) < 4 or (len(inner) - 2) % 2:
        return None
    half = (len(inner) - 2) // 2
    if inner[half:half + 2] != "2A":
        return None
    used = {"black", "white"}
    if inner[half + 2:].strip("F"):  # polarity: 0 = ink, so anything but 'F' is red ink
        used.add("red")
    return used


def check_payload_colors(user_id: Optional[int], display_size: str, payload: bytes,
                         panel: Optional[str] = None) -> Optional[str]:
    if user_id is None:
        return None
    perms = get_permissions(user_id)
    chosen = _usable_panel(perms, panel) if panel else None

    # wrong-sized data for these panels would show garbage on the tag
    expected = _EXPECTED_HEX_CHARS.get(chosen["format"]) if chosen else None
    if expected is not None:
        ok_frame = payload.startswith(b"start#") and payload.endswith(b"#end")
        if not ok_frame or len(payload) - 10 != expected:
            return f"Image data does not match the {chosen['label']} panel."

    used = colors_used(payload, display_size, chosen["format"] if chosen else None)
    if used is None:
        return None
    allowed = set(chosen["colors"]) if chosen else colors_for_size(perms, display_size)
    blocked = sorted(used - allowed)
    if blocked:
        return f"Colour not enabled for your account: {', '.join(blocked)}."
    return None


# --------------------------------------------------------------------------
# Route (the dashboard uses this to hide what the user may not use)
# --------------------------------------------------------------------------

@router.get("")
def my_permissions(current: dict = Depends(get_current_user)):
    return {
        "success": True, **get_permissions(current["id"]),
        "all_sizes": ALL_SIZES, "all_colors": ALL_COLORS, "all_panels": PANELS,
    }
