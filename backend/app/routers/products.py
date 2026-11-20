import io
import os
import sqlite3
from fastapi import APIRouter, UploadFile, File
from fastapi.responses import StreamingResponse

router = APIRouter(prefix="/api/products", tags=["products"])

DB_PATH = os.path.expanduser("~/flaskApp/backend/data/threecolor.db")
# DB_PATH = "/home/pi/flaskApp/backend/data/threecolor.db"


def _norm_header(h: str) -> str:
    return (h or "").strip().lower().replace(" ", "_").replace("-", "_")


HEADER_MAP = {
    "display_id": "displayId",
    "displayid": "displayId",
    "token_id": "displayId",
    "token": "displayId",
    "buffet_id": "displayId",
    "product_id": "displayId",
    "item_name": "itemName",
    "itemname": "itemName",
    "name": "itemName",
    "description": "description",
    "desc": "description",
    "day": "day",
    "meal": "meal",
    "time": "time",
    "calories": "calories",
    "calorie": "calories",
    "kcal": "calories",
    "calories_unit": "calories_unit",
    "unit": "calories_unit",
    "contents": "contents",
    "allergens": "contents",
    "allergen": "contents",
    "send_status": "send_status",
    "status": "send_status",
}


def _get_conn():
    return sqlite3.connect(DB_PATH, timeout=30.0)


# ---------------------------------------------------------------------------
# IMPORT
# ---------------------------------------------------------------------------

@router.post("/import-excel")
async def import_excel(file: UploadFile = File(...)):
    name = (file.filename or "").lower()
    if not name.endswith((".xlsx", ".xls")):
        return {"success": False, "error": "Upload .xlsx file"}

    try:
        from openpyxl import load_workbook
    except ImportError:
        return {"success": False, "error": "openpyxl not installed"}

    raw = await file.read()
    if not raw:
        return {"success": False, "error": "Empty file"}

    try:
        wb = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
        ws = wb.active
        rows = list(ws.iter_rows(values_only=True))
        wb.close()
    except Exception as e:
        return {"success": False, "error": f"Invalid Excel: {e}"}

    if not rows or len(rows) < 2:
        return {"success": False, "error": "Need header + data rows"}

    headers = [_norm_header(str(c) if c is not None else "") for c in rows[0]]
    col_index = {}
    for i, h in enumerate(headers):
        key = HEADER_MAP.get(h)
        if key and key not in col_index:
            col_index[key] = i

    if "displayId" not in col_index:
        return {
            "success": False,
            "error": "Missing column: display_id / token_id / product_id",
        }

    inserted = updated = skipped = 0
    conn = _get_conn()
    try:
        for row in rows[1:]:
            if not row or all(c is None or str(c).strip() == "" for c in row):
                continue

            def cell(field: str) -> str:
                i = col_index.get(field)
                if i is None or i >= len(row) or row[i] is None:
                    return ""
                return str(row[i]).strip()

            display_id = cell("displayId")
            if not display_id:
                skipped += 1
                continue

            item_name = cell("itemName") or display_id
            description = cell("description")
            day = cell("day")
            meal = cell("meal")
            time_val = cell("time")
            calories = cell("calories")
            calories_unit = cell("calories_unit") or "gm"
            contents = cell("contents")

            existing = conn.execute(
                "SELECT Id FROM products WHERE displayId = ? LIMIT 1",
                (display_id,),
            ).fetchone()

            if existing:
                # calories_unit column optional — skip if your schema has no such column
                try:
                    conn.execute(
                        """
                        UPDATE products SET
                          itemName = ?,
                          description = ?,
                          day = ?,
                          meal = ?,
                          time = ?,
                          calories = ?,
                          calories_unit = ?,
                          contents = ?
                        WHERE displayId = ?
                        """,
                        (
                            item_name,
                            description,
                            day,
                            meal,
                            time_val,
                            calories,
                            calories_unit,
                            contents,
                            display_id,
                        ),
                    )
                except sqlite3.OperationalError:
                    conn.execute(
                        """
                        UPDATE products SET
                          itemName = ?,
                          description = ?,
                          day = ?,
                          meal = ?,
                          time = ?,
                          calories = ?,
                          contents = ?
                        WHERE displayId = ?
                        """,
                        (
                            item_name,
                            description,
                            day,
                            meal,
                            time_val,
                            calories,
                            contents,
                            display_id,
                        ),
                    )
                updated += 1
            else:
                try:
                    conn.execute(
                        """
                        INSERT INTO products
                          (displayId, itemName, day, meal, time, calories,
                           calories_unit, contents, description, send_status)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending')
                        """,
                        (
                            display_id,
                            item_name,
                            day,
                            meal,
                            time_val,
                            calories,
                            calories_unit,
                            contents,
                            description,
                        ),
                    )
                except sqlite3.OperationalError:
                    conn.execute(
                        """
                        INSERT INTO products
                          (displayId, itemName, day, meal, time, calories,
                           contents, description, send_status)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'pending')
                        """,
                        (
                            display_id,
                            item_name,
                            day,
                            meal,
                            time_val,
                            calories,
                            contents,
                            description,
                        ),
                    )
                inserted += 1

        conn.commit()
    except Exception as e:
        conn.rollback()
        return {"success": False, "error": str(e)}
    finally:
        conn.close()

    return {
        "success": True,
        "inserted": inserted,
        "updated": updated,
        "skipped": skipped,
        "message": f"Imported {inserted} new, updated {updated}",
    }


# ---------------------------------------------------------------------------
# EXPORT
# ---------------------------------------------------------------------------

@router.get("/export-excel")
def export_excel():
    try:
        from openpyxl import Workbook
    except ImportError:
        return {"success": False, "error": "openpyxl not installed"}

    conn = _get_conn()
    conn.row_factory = sqlite3.Row
    try:
        # Prefer full columns; fall back if calories_unit missing
        try:
            cur = conn.execute(
                """
                SELECT displayId, itemName, description, calories, calories_unit,
                       contents, day, meal, time, send_status
                FROM products
                ORDER BY Id
                """
            )
            has_unit = True
        except sqlite3.OperationalError:
            cur = conn.execute(
                """
                SELECT displayId, itemName, description, calories,
                       contents, day, meal, time, send_status
                FROM products
                ORDER BY Id
                """
            )
            has_unit = False
        rows = cur.fetchall()
    finally:
        conn.close()

    wb = Workbook()
    ws = wb.active
    ws.title = "products"

    if has_unit:
        headers = [
            "display_id",
            "item_name",
            "description",
            "calories",
            "calories_unit",
            "contents",
            "day",
            "meal",
            "time",
            "send_status",
        ]
    else:
        headers = [
            "display_id",
            "item_name",
            "description",
            "calories",
            "contents",
            "day",
            "meal",
            "time",
            "send_status",
        ]
    ws.append(headers)

    for r in rows:
        if has_unit:
            ws.append(
                [
                    r["displayId"] or "",
                    r["itemName"] or "",
                    r["description"] or "",
                    r["calories"] or "",
                    r["calories_unit"] or "",
                    r["contents"] or "",
                    r["day"] or "",
                    r["meal"] or "",
                    r["time"] or "",
                    r["send_status"] or "",
                ]
            )
        else:
            ws.append(
                [
                    r["displayId"] or "",
                    r["itemName"] or "",
                    r["description"] or "",
                    r["calories"] or "",
                    r["contents"] or "",
                    r["day"] or "",
                    r["meal"] or "",
                    r["time"] or "",
                    r["send_status"] or "",
                ]
            )

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)

    return StreamingResponse(
        buf,
        media_type=(
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        ),
        headers={
            "Content-Disposition": "attachment; filename=products.xlsx"
        },
    )


# import io
# from typing import Optional, List
#
# from fastapi import APIRouter, UploadFile, File, Query
# from fastapi.responses import StreamingResponse
# from pydantic import BaseModel
#
# from app.services.database import (
#     get_connection,
#     get_all_products,
#     get_product_by_id,
#     add_product,
#     update_product,
#     delete_product,
#     delete_products,
# )
#
# router = APIRouter(prefix="/api/products", tags=["products"])
#
#
# def _norm_header(h: str) -> str:
#     return (h or "").strip().lower().replace(" ", "_").replace("-", "_")
#
#
# HEADER_MAP = {
#     "display_id": "displayId",
#     "displayid": "displayId",
#     "token_id": "displayId",
#     "token": "displayId",
#     "buffet_id": "displayId",
#     "product_id": "displayId",
#     "item_name": "itemName",
#     "itemname": "itemName",
#     "name": "itemName",
#     "description": "description",
#     "desc": "description",
#     "day": "day",
#     "meal": "meal",
#     "time": "time",
#     "calories": "calories",
#     "calorie": "calories",
#     "kcal": "calories",
#     "contents": "contents",
#     "allergens": "contents",
#     "allergen": "contents",
#     "send_status": "send_status",
#     "status": "send_status",
# }
#
#
# class ProductCreate(BaseModel):
#     display_id: Optional[str] = None
#     displayId: Optional[str] = None
#     item_name: Optional[str] = None
#     itemName: Optional[str] = None
#     day: Optional[str] = None
#     meal: Optional[str] = None
#     time: Optional[str] = None
#     calories: Optional[str] = None
#     contents: Optional[str] = None
#     description: Optional[str] = None
#     user_id: Optional[int] = None
#
#
# class ProductUpdate(BaseModel):
#     display_id: Optional[str] = None
#     displayId: Optional[str] = None
#     item_name: Optional[str] = None
#     itemName: Optional[str] = None
#     day: Optional[str] = None
#     meal: Optional[str] = None
#     time: Optional[str] = None
#     calories: Optional[str] = None
#     contents: Optional[str] = None
#     description: Optional[str] = None
#
#
# class BulkDeleteRequest(BaseModel):
#     ids: List[int]
#
#
# # ---------------------------------------------------------------------------
# # CRUD
# # ---------------------------------------------------------------------------
#
# @router.get("")
# def list_products(user_id: Optional[int] = Query(default=None)):
#     rows = get_all_products(user_id=user_id)
#     return {"success": True, "data": rows}
#
#
# @router.get("/{product_id}")
# def get_one(product_id: int):
#     row = get_product_by_id(int(product_id))
#     if not row:
#         return {"success": False, "error": "Not found"}
#     return {"success": True, "data": row}
#
#
# @router.post("")
# def create_one(body: ProductCreate):
#     display_id = (body.display_id or body.displayId or "").strip()
#     item_name = (body.item_name or body.itemName or "").strip()
#     if not display_id:
#         return {"success": False, "error": "display_id required"}
#
#     new_id = add_product(
#         displayId=display_id,
#         itemName=item_name or display_id,
#         day=body.day or "",
#         meal=body.meal or "",
#         time=body.time or "",
#         calories=body.calories or "",
#         contents=body.contents or "",
#         description=body.description or "",
#         user_id=body.user_id,
#     )
#     return {"success": True, "id": new_id}
#
#
# @router.put("/{product_id}")
# def update_one(product_id: int, body: ProductUpdate):
#     display_id = (body.display_id or body.displayId or "").strip()
#     item_name = (body.item_name or body.itemName or "").strip()
#
#     existing = get_product_by_id(int(product_id))
#     if not existing:
#         return {"success": False, "error": "Not found"}
#
#     update_product(
#         product_id=int(product_id),
#         displayId=display_id or existing.get("displayId") or "",
#         itemName=item_name or existing.get("itemName") or "",
#         day=body.day if body.day is not None else (existing.get("day") or ""),
#         meal=body.meal if body.meal is not None else (existing.get("meal") or ""),
#         time=body.time if body.time is not None else (existing.get("time") or ""),
#         calories=body.calories if body.calories is not None else (existing.get("calories") or ""),
#         contents=body.contents if body.contents is not None else (existing.get("contents") or ""),
#         description=body.description if body.description is not None else (existing.get("description") or ""),
#     )
#     return {"success": True}
#
#
# @router.delete("/{product_id}")
# def delete_one(product_id: int):
#     try:
#         delete_product(int(product_id))
#         return {"success": True}
#     except Exception as e:
#         return {"success": False, "error": str(e)}
#
#
# @router.post("/delete-bulk")
# def delete_bulk(body: BulkDeleteRequest):
#     if not body.ids:
#         return {"success": False, "error": "ids required"}
#     try:
#         delete_products([int(x) for x in body.ids])
#         return {"success": True, "deleted": len(body.ids)}
#     except Exception as e:
#         return {"success": False, "error": str(e)}
#
#
# # ---------------------------------------------------------------------------
# # IMPORT (MySQL + user_id)
# # ---------------------------------------------------------------------------
#
# @router.post("/import-excel")
# async def import_excel(
#     file: UploadFile = File(...),
#     user_id: Optional[int] = Query(default=None),
# ):
#     name = (file.filename or "").lower()
#     if not name.endswith((".xlsx", ".xls")):
#         return {"success": False, "error": "Upload .xlsx file"}
#
#     try:
#         from openpyxl import load_workbook
#     except ImportError:
#         return {"success": False, "error": "openpyxl not installed"}
#
#     raw = await file.read()
#     if not raw:
#         return {"success": False, "error": "Empty file"}
#
#     try:
#         wb = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
#         ws = wb.active
#         rows = list(ws.iter_rows(values_only=True))
#         wb.close()
#     except Exception as e:
#         return {"success": False, "error": f"Invalid Excel: {e}"}
#
#     if not rows or len(rows) < 2:
#         return {"success": False, "error": "Need header + data rows"}
#
#     headers = [_norm_header(str(c) if c is not None else "") for c in rows[0]]
#     col_index = {}
#     for i, h in enumerate(headers):
#         key = HEADER_MAP.get(h)
#         if key and key not in col_index:
#             col_index[key] = i
#
#     if "displayId" not in col_index:
#         return {
#             "success": False,
#             "error": "Missing column: display_id / token_id / product_id",
#         }
#
#     inserted = updated = skipped = 0
#     conn = get_connection()
#     try:
#         cur = conn.cursor(dictionary=True)
#
#         for row in rows[1:]:
#             if not row or all(c is None or str(c).strip() == "" for c in row):
#                 continue
#
#             def cell(field: str) -> str:
#                 i = col_index.get(field)
#                 if i is None or i >= len(row) or row[i] is None:
#                     return ""
#                 return str(row[i]).strip()
#
#             display_id = cell("displayId")
#             if not display_id:
#                 skipped += 1
#                 continue
#
#             item_name = cell("itemName") or display_id
#             description = cell("description")
#             day = cell("day")
#             meal = cell("meal")
#             time_val = cell("time")
#             calories = cell("calories")
#             contents = cell("contents")
#
#             # Match existing by displayId + user_id when provided
#             if user_id is not None:
#                 cur.execute(
#                     """
#                     SELECT Id FROM products
#                     WHERE displayId = %s AND user_id = %s
#                     LIMIT 1
#                     """,
#                     (display_id, int(user_id)),
#                 )
#             else:
#                 cur.execute(
#                     "SELECT Id FROM products WHERE displayId = %s LIMIT 1",
#                     (display_id,),
#                 )
#             existing = cur.fetchone()
#
#             if existing:
#                 cur.execute(
#                     """
#                     UPDATE products SET
#                       itemName = %s,
#                       description = %s,
#                       day = %s,
#                       meal = %s,
#                       time = %s,
#                       calories = %s,
#                       contents = %s
#                     WHERE Id = %s
#                     """,
#                     (
#                         item_name,
#                         description,
#                         day,
#                         meal,
#                         time_val,
#                         calories,
#                         contents,
#                         int(existing["Id"]),
#                     ),
#                 )
#                 updated += 1
#             else:
#                 cur.execute(
#                     """
#                     INSERT INTO products
#                       (displayId, itemName, day, meal, time, calories,
#                        contents, description, send_status, user_id)
#                     VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'pending', %s)
#                     """,
#                     (
#                         display_id,
#                         item_name,
#                         day,
#                         meal,
#                         time_val,
#                         calories,
#                         contents,
#                         description,
#                         int(user_id) if user_id is not None else None,
#                     ),
#                 )
#                 inserted += 1
#
#         conn.commit()
#         cur.close()
#     except Exception as e:
#         conn.rollback()
#         return {"success": False, "error": str(e)}
#     finally:
#         conn.close()
#
#     return {
#         "success": True,
#         "inserted": inserted,
#         "updated": updated,
#         "skipped": skipped,
#         "message": f"Imported {inserted} new, updated {updated}",
#     }
#
#
# # ---------------------------------------------------------------------------
# # EXPORT (MySQL + user_id)
# # ---------------------------------------------------------------------------
#
# @router.get("/export-excel")
# def export_excel(user_id: Optional[int] = Query(default=None)):
#     try:
#         from openpyxl import Workbook
#     except ImportError:
#         return {"success": False, "error": "openpyxl not installed"}
#
#     rows = get_all_products(user_id=user_id)
#
#     wb = Workbook()
#     ws = wb.active
#     ws.title = "products"
#
#     headers = [
#         "display_id",
#         "item_name",
#         "description",
#         "calories",
#         "contents",
#         "day",
#         "meal",
#         "time",
#         "send_status",
#     ]
#     ws.append(headers)
#
#     for r in rows:
#         ws.append(
#             [
#                 r.get("displayId") or "",
#                 r.get("itemName") or "",
#                 r.get("description") or "",
#                 r.get("calories") or "",
#                 r.get("contents") or "",
#                 r.get("day") or "",
#                 r.get("meal") or "",
#                 r.get("time") or "",
#                 r.get("send_status") or "",
#             ]
#         )
#
#     buf = io.BytesIO()
#     wb.save(buf)
#     buf.seek(0)
#
#     return StreamingResponse(
#         buf,
#         media_type=(
#             "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
#         ),
#         headers={"Content-Disposition": "attachment; filename=products.xlsx"},
#    )