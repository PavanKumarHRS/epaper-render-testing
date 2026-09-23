from __future__ import annotations

import os
import sqlite3
from datetime import datetime, timezone

from fastapi import APIRouter
from pydantic import BaseModel, Field

router = APIRouter(prefix="/format-settings", tags=["Format"])

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "threecolor.db")


class FormatSettings(BaseModel):
    generation_method: str = "method1"
    display_size: str = "3.52"
    name_font: str = "Arial"
    name_size: int = Field(default=24, ge=8, le=72)
    name_align: str = "center"
    desc_font: str = "Arial"
    desc_size: int = Field(default=20, ge=8, le=72)
    desc_align: str = "center"
    calories_font: str = "Arial"
    calories_size: int = Field(default=26, ge=8, le=72)
    calories_unit: str = "kcal"
    cal_align: str = "center"
    allergen_align: str = "center"


DEFAULTS = FormatSettings().model_dump()

ALLOWED_ALIGN = {"left", "center", "right"}
ALLOWED_METHOD = {"method1", "method2", "method3"}
ALLOWED_SIZE = {"2.9", "3.52"}


def _conn():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=10.0)
    conn.row_factory = sqlite3.Row
    return conn


def _ensure_table() -> None:
    conn = _conn()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS format_settings (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                generation_method TEXT,
                display_size TEXT,
                name_font TEXT,
                name_size INTEGER,
                name_align TEXT,
                desc_font TEXT,
                desc_size INTEGER,
                desc_align TEXT,
                calories_font TEXT,
                calories_size INTEGER,
                calories_unit TEXT,
                cal_align TEXT,
                allergen_align TEXT,
                updated_at TEXT
            )
            """
        )
        conn.execute("INSERT OR IGNORE INTO format_settings (id) VALUES (1)")
        conn.commit()
    finally:
        conn.close()


def _normalize(data: dict) -> dict:
    out = {**DEFAULTS, **{k: v for k, v in data.items() if v is not None}}

    if out["name_align"] not in ALLOWED_ALIGN:
        out["name_align"] = "center"
    if out["desc_align"] not in ALLOWED_ALIGN:
        out["desc_align"] = "center"
    if out["cal_align"] not in ALLOWED_ALIGN:
        out["cal_align"] = "center"
    if out["allergen_align"] not in ALLOWED_ALIGN:
        out["allergen_align"] = "center"
    if out["generation_method"] not in ALLOWED_METHOD:
        out["generation_method"] = "method1"
    if out["display_size"] not in ALLOWED_SIZE:
        out["display_size"] = "3.52"

    out["name_size"] = int(out["name_size"] or 24)
    out["desc_size"] = int(out["desc_size"] or 20)
    out["calories_size"] = int(out["calories_size"] or 26)

    for key in ("name_font", "desc_font", "calories_font"):
        out[key] = str(out[key] or "Arial").strip() or "Arial"

    out["calories_unit"] = str(out.get("calories_unit") or "kcal")
    return out


def _row_to_dict(row: sqlite3.Row | None) -> dict:
    if not row:
        return dict(DEFAULTS)
    data = {k: row[k] for k in DEFAULTS.keys() if k in row.keys()}
    return _normalize(data)


@router.get("")
def get_format_settings():
    """Frontend + cycle send: load fonts/align from DB."""
    try:
        _ensure_table()
        conn = _conn()
        try:
            row = conn.execute(
                "SELECT * FROM format_settings WHERE id = 1"
            ).fetchone()
            return {"success": True, "data": _row_to_dict(row)}
        finally:
            conn.close()
    except Exception as e:
        print(f"[format-settings] GET failed: {e}", flush=True)
        return {"success": False, "error": str(e), "data": dict(DEFAULTS)}


@router.put("")
@router.post("")
def save_format_settings(body: FormatSettings):
    """Make Format → Save: store fonts for all devices / cycle send."""
    try:
        _ensure_table()
        d = _normalize(body.model_dump())
        now = datetime.now(timezone.utc).isoformat()

        conn = _conn()
        try:
            conn.execute(
                """
                UPDATE format_settings SET
                    generation_method = ?,
                    display_size = ?,
                    name_font = ?,
                    name_size = ?,
                    name_align = ?,
                    desc_font = ?,
                    desc_size = ?,
                    desc_align = ?,
                    calories_font = ?,
                    calories_size = ?,
                    calories_unit = ?,
                    cal_align = ?,
                    allergen_align = ?,
                    updated_at = ?
                WHERE id = 1
                """,
                (
                    d["generation_method"],
                    d["display_size"],
                    d["name_font"],
                    d["name_size"],
                    d["name_align"],
                    d["desc_font"],
                    d["desc_size"],
                    d["desc_align"],
                    d["calories_font"],
                    d["calories_size"],
                    d["calories_unit"],
                    d["cal_align"],
                    d["allergen_align"],
                    now,
                ),
            )
            # if UPDATE hit 0 rows, insert
            if conn.total_changes == 0:
                conn.execute(
                    """
                    INSERT INTO format_settings (
                        id, generation_method, display_size,
                        name_font, name_size, name_align,
                        desc_font, desc_size, desc_align,
                        calories_font, calories_size, calories_unit,
                        cal_align, allergen_align, updated_at
                    ) VALUES (1,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                    """,
                    (
                        d["generation_method"],
                        d["display_size"],
                        d["name_font"],
                        d["name_size"],
                        d["name_align"],
                        d["desc_font"],
                        d["desc_size"],
                        d["desc_align"],
                        d["calories_font"],
                        d["calories_size"],
                        d["calories_unit"],
                        d["cal_align"],
                        d["allergen_align"],
                        now,
                    ),
                )
            conn.commit()
            return {"success": True, "data": d}
        finally:
            conn.close()
    except Exception as e:
        print(f"[format-settings] SAVE failed: {e}", flush=True)
        return {"success": False, "error": str(e)}