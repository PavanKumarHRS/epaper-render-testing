#claid code for bg and logo
import io
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional

from app.api.tags import token_allowed
from app.security import get_current_user
from app.services.database import (
    get_connection,
    get_all_products,
    get_product_by_id,
    add_product,
    update_product,
    delete_product,
)

router = APIRouter()


class ProductCreate(BaseModel):
    display_id: Optional[str] = None
    item_name: Optional[str] = None
    day: Optional[str] = None
    meal: Optional[str] = None
    time: Optional[str] = None
    calories: Optional[str] = None
    contents: Optional[str] = None
    description: Optional[str] = None
    user_id: Optional[int] = None
    food_type: Optional[str] = None


# ---------------------------------------------------------------------------
# LIST / CRUD
# ---------------------------------------------------------------------------

def _owned_product(product_id: int, current: dict) -> dict:
    """The product if it belongs to the logged-in user, otherwise 404 (do not reveal it exists)."""
    product = get_product_by_id(product_id)
    if not product or product.get("user_id") != current["id"]:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.get("/products")
def list_products(current: dict = Depends(get_current_user)):
    """Only the logged-in user's products (the user comes from the token, never from the URL)."""
    try:
        products = get_all_products(user_id=current["id"])
        return {"success": True, "data": products}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/products")
def create_product(product: ProductCreate, current: dict = Depends(get_current_user)):
    product.user_id = current["id"]  # whatever the client sent is ignored
    err = token_allowed(product.user_id, product.display_id)
    if err:
        raise HTTPException(status_code=400, detail=err)
    try:
        product_id = add_product(
            displayId=product.display_id,
            itemName=product.item_name,
            day=product.day,
            meal=product.meal,
            time=product.time,
            calories=product.calories,
            contents=product.contents,
            description=product.description,
            user_id=product.user_id,
            food_type=product.food_type,
        )
        return {"success": True, "message": "Product created", "id": product_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ---------------------------------------------------------------------------
# EXCEL
# ---------------------------------------------------------------------------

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
    "contents": "contents",
    "allergens": "contents",
    "allergen": "contents",
}


@router.get("/products/export-excel")
def export_excel(current: dict = Depends(get_current_user)):
    user_id = current["id"]
    try:
        from openpyxl import Workbook
    except ImportError:
        raise HTTPException(status_code=500, detail="openpyxl not installed")

    try:
        products = get_all_products(user_id=user_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    wb = Workbook()
    ws = wb.active
    ws.title = "products"
    ws.append([
        "display_id",
        "item_name",
        "description",
        "calories",
        "contents",
        "day",
        "meal",
        "time",
        "send_status",
    ])

    for p in products:
        ws.append([
            p.get("displayId") or p.get("display_id") or "",
            p.get("itemName") or p.get("item_name") or "",
            p.get("description") or "",
            p.get("calories") or "",
            p.get("contents") or "",
            p.get("day") or "",
            p.get("meal") or "",
            p.get("time") or "",
            p.get("send_status") or "",
        ])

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


@router.post("/products/import-excel")
async def import_excel(
    file: UploadFile = File(...),
    current: dict = Depends(get_current_user),
):
    user_id = current["id"]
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
    invalid = []  # tokens outside the user's assigned range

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
            if token_allowed(user_id, display_id):
                skipped += 1
                invalid.append(display_id)
                continue

            item_name = cell("itemName") or display_id
            description = cell("description")
            day = cell("day")
            meal = cell("meal")
            time_val = cell("time")
            calories = cell("calories")
            contents = cell("contents")

            # Find existing in this user's products only
            all_p = get_all_products(user_id=user_id)
            existing = next(
                (
                    p
                    for p in all_p
                    if str(p.get("displayId") or p.get("display_id") or "")
                    == display_id
                ),
                None,
            )

            if existing:
                pid = existing.get("Id") or existing.get("id")
                update_product(
                    product_id=pid,
                    displayId=display_id,
                    itemName=item_name,
                    day=day,
                    meal=meal,
                    time=time_val,
                    calories=calories,
                    contents=contents,
                    description=description,
                )
                updated += 1
            else:
                add_product(
                    displayId=display_id,
                    itemName=item_name,
                    day=day,
                    meal=meal,
                    time=time_val,
                    calories=calories,
                    contents=contents,
                    description=description,
                    user_id=user_id,   # <-- owner for imported rows
                )
                inserted += 1
    except Exception as e:
        return {"success": False, "error": str(e)}

    return {
        "success": True,
        "inserted": inserted,
        "updated": updated,
        "skipped": skipped,
        "invalid_tokens": invalid[:50],
        "message": f"Imported {inserted} new, updated {updated}"
        + (f", skipped {len(invalid)} not in your tag range" if invalid else ""),
    }


# ---------------------------------------------------------------------------
# PATH PARAM routes LAST
# ---------------------------------------------------------------------------

@router.get("/products/{product_id}")
def get_product(product_id: int, current: dict = Depends(get_current_user)):
    product = _owned_product(product_id, current)
    return {"success": True, "data": product}


@router.put("/products/{product_id}")
def edit_product(product_id: int, product: ProductCreate, current: dict = Depends(get_current_user)):
    existing = _owned_product(product_id, current)

    if product.display_id is not None and product.display_id != existing.get("displayId"):
        err = token_allowed(current["id"], product.display_id)
        if err:
            raise HTTPException(status_code=400, detail=err)

    update_product(
        product_id=product_id,
        displayId=product.display_id
        if product.display_id is not None
        else existing.get("displayId"),
        itemName=product.item_name
        if product.item_name is not None
        else existing.get("itemName"),
        day=product.day if product.day is not None else existing.get("day"),
        meal=product.meal if product.meal is not None else existing.get("meal"),
        time=product.time if product.time is not None else existing.get("time"),
        calories=product.calories
        if product.calories is not None
        else existing.get("calories"),
        contents=product.contents
        if product.contents is not None
        else existing.get("contents"),
        description=product.description
        if product.description is not None
        else existing.get("description"),
        food_type=product.food_type
        if product.food_type is not None
        else existing.get("food_type"),
    )
    return {"success": True, "message": "Product updated"}


@router.delete("/products")
def remove_all_my_products(current: dict = Depends(get_current_user)):
    """Delete every product of the logged-in user (the mobile app's "Delete All")."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM products WHERE user_id = %s", (current["id"],))
        deleted = cur.rowcount
        conn.commit()
        cur.close()
        return {"success": True, "deleted": deleted}
    finally:
        conn.close()


@router.delete("/products/{product_id}")
def remove_product(product_id: int, current: dict = Depends(get_current_user)):
    _owned_product(product_id, current)
    delete_product(product_id)
    return {"success": True, "message": "Product deleted"}