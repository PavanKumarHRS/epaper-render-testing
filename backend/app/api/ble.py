# from fastapi import APIRouter
# from pydantic import BaseModel
# from typing import Optional
# import os
# from datetime import datetime
#
# from app.services.ble_sender import create_job, get_job, send_hex_to_device
#
# router = APIRouter(prefix="/api/ble", tags=["ble"])
#
# HEX_DIR = os.path.join(
#     os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
#     "data",
#     "hex",
# )
# os.makedirs(HEX_DIR, exist_ok=True)
#
#
# class SendHexRequest(BaseModel):
#     token_id: str
#     hex_data: str
#     product_id: Optional[int] = None
#
#
# def payload_to_bytes(hex_data: str) -> bytes:
#     data = (hex_data or "").strip()
#     if not data:
#         return b""
#
#     if data.startswith("start#") and data.endswith("#end"):
#         return data.encode("ascii")
#
#     cleaned = (
#         data.replace(" ", "")
#         .replace("\n", "")
#         .replace("\r", "")
#         .replace("\t", "")
#     )
#     return bytes.fromhex(cleaned)
#
#
# def save_hex_txt(token_id: str, hex_data: str, job_id: str) -> str:
#     safe_token = "".join(
#         c if c.isalnum() or c in "-_" else "_" for c in (token_id or "unknown")
#     )
#     ts = datetime.now().strftime("%Y%m%d_%H%M%S")
#     filename = f"{safe_token}_{ts}_{job_id}.txt"
#     path = os.path.join(HEX_DIR, filename)
#
#     with open(path, "w", encoding="utf-8") as f:
#         f.write(hex_data.strip())
#         f.write("\n")
#
#     print(f"[BLE] hex saved → {path} ({len(hex_data)} chars)", flush=True)
#     return path
#
# @router.post("/send-hex")
# async def send_hex(req: SendHexRequest):
#     """
#     Synchronous from the client POV:
#     scan → connect → send → REFRESH → disconnect → JSON.
#     Frontend only awaits this POST (no status polling).
#     """
#     raw_len = len(req.hex_data or "")
#     print(
#         f"[BLE] POST send-hex token={req.token_id!r} chars={raw_len}",
#         flush=True,
#     )
#
#     if not req.token_id or not str(req.token_id).strip():
#         return {"success": False, "error": "token_id required"}
#
#     if not req.hex_data or not str(req.hex_data).strip():
#         return {"success": False, "error": "hex_data required"}
#
#     hex_str = req.hex_data.strip()
#     token_id = req.token_id.strip()
#
#     print(
#         f"[BLE] head={hex_str[:16]!r} tail={hex_str[-8:]!r} "
#         f"has2A={'2A' in hex_str}",
#         flush=True,
#     )
#
#     if hex_str.startswith("start#") and hex_str.endswith("#end"):
#         if "2A" not in hex_str:
#             return {
#                 "success": False,
#                 "error": "Invalid threeColor hex (missing 2A separator)",
#             }
#     else:
#         print("[BLE] WARN: payload is not start#...#end", flush=True)
#
#     job_id = create_job(token_id)
#
#     try:
#         hex_path = save_hex_txt(token_id, hex_str, job_id)
#     except Exception as e:
#         print(f"[BLE] save hex failed: {e}", flush=True)
#         return {"success": False, "error": f"Could not save hex file: {e}"}
#
#     try:
#         raw = payload_to_bytes(hex_str)
#     except ValueError as e:
#         return {"success": False, "error": f"Invalid hex data: {e}"}
#
#     if not raw:
#         return {"success": False, "error": "Empty payload"}
#
#     print(
#         f"[BLE] payload bytes={len(raw)} job={job_id} chars={len(hex_str)}",
#         flush=True,
#     )
#     if hex_str.startswith("start#") and len(raw) != len(hex_str):
#         print(
#             "[BLE] ERROR: ASCII length mismatch — check payload_to_bytes",
#             flush=True,
#         )
#
#     # ★ Await full transfer (no create_task / no client polling)
#     result = await send_hex_to_device(job_id, token_id, raw)
#
#     if result.get("success"):
#         return {
#             "success": True,
#             "token_id": token_id,
#             "job_id": job_id,
#             "bytes": result.get("bytes", len(raw)),
#             "chars": len(hex_str),
#             "mac": result.get("mac"),
#             "hex_file": hex_path,
#             "message": result.get("message") or "Transfer complete",
#         }
#
#     return {
#         "success": False,
#         "token_id": token_id,
#         "job_id": job_id,
#         "error": result.get("message") or "BLE send failed",
#         "mac": result.get("mac"),
#         "hex_file": hex_path,
#     }
#
#
# @router.get("/status/{job_id}")
# def ble_status(job_id: str):
#     """Optional debug only — frontend must not poll this."""
#     job = get_job(job_id)
#     if not job:
#         return {"success": False, "error": "Job not found"}
#     return {"success": True, "data": job}


# from fastapi import APIRouter
# from pydantic import BaseModel
# from typing import Optional
# import os
# import sqlite3
#
# from app.services.ble_sender import create_job, get_job, send_hex_to_device
#
# router = APIRouter(prefix="/api/ble", tags=["ble"])
#
# # Adjust if your products DB path is different
# BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
# DB_PATH = os.path.join(BASE_DIR, "data", "threecolor.db")
#
#
# class SendHexRequest(BaseModel):
#     token_id: str
#     hex_data: str
#     product_id: Optional[int] = None
#
#
# def payload_to_bytes(hex_data: str) -> bytes:
#     """
#     threeColor: start#{black}2A{red}#end → ASCII (do NOT fromhex whole string).
#     Plain hex → bytes.fromhex.
#     """
#     data = (hex_data or "").strip()
#     if not data:
#         return b""
#
#     if data.startswith("start#") and data.endswith("#end"):
#         return data.encode("ascii")
#
#     cleaned = (
#         data.replace(" ", "")
#         .replace("\n", "")
#         .replace("\r", "")
#         .replace("\t", "")
#     )
#     return bytes.fromhex(cleaned)
#
#
# def update_send_status(
#     *,
#     status: str,
#     product_id: Optional[int] = None,
#     token_id: Optional[str] = None,
# ) -> None:
#     """Set products.send_status = pending | success | failed."""
#     if status not in ("success", "failed", "pending"):
#         return
#     if product_id is None and not token_id:
#         return
#
#     try:
#         conn = sqlite3.connect(DB_PATH, timeout=10.0)
#         try:
#             if product_id is not None:
#                 cur = conn.execute(
#                     "UPDATE products SET send_status=? WHERE Id=?",
#                     (status, product_id),
#                 )
#             else:
#                 cur = conn.execute(
#                     "UPDATE products SET send_status=? WHERE displayId=?",
#                     (status, token_id),
#                 )
#             conn.commit()
#             print(
#                 f"[BLE] DB send_status={status} "
#                 f"product_id={product_id} token={token_id} "
#                 f"rows={cur.rowcount}",
#                 flush=True,
#             )
#         finally:
#             conn.close()
#     except Exception as e:
#         print(f"[BLE] DB update send_status failed: {e}", flush=True)
#
#
# @router.post("/send-hex")
# async def send_hex(req: SendHexRequest):
#     """
#     Synchronous: scan → connect → send → REFRESH → disconnect → JSON.
#     Updates products.send_status to success / failed.
#     Does NOT save hex to disk.
#     """
#     raw_len = len(req.hex_data or "")
#     print(
#         f"[BLE] POST send-hex token={req.token_id!r} chars={raw_len}",
#         flush=True,
#     )
#
#     if not req.token_id or not str(req.token_id).strip():
#         return {"success": False, "error": "token_id required"}
#
#     if not req.hex_data or not str(req.hex_data).strip():
#         return {"success": False, "error": "hex_data required"}
#
#     hex_str = req.hex_data.strip()
#     token_id = req.token_id.strip()
#
#     print(
#         f"[BLE] head={hex_str[:16]!r} tail={hex_str[-8:]!r} "
#         f"has2A={'2A' in hex_str}",
#         flush=True,
#     )
#
#     if hex_str.startswith("start#") and hex_str.endswith("#end"):
#         if "2A" not in hex_str:
#             return {
#                 "success": False,
#                 "error": "Invalid threeColor hex (missing 2A separator)",
#             }
#     else:
#         print("[BLE] WARN: payload is not start#...#end", flush=True)
#
#     job_id = create_job(token_id)
#
#     # Mark pending when send starts
#     update_send_status(
#         status="pending",
#         product_id=req.product_id,
#         token_id=token_id,
#     )
#
#     try:
#         raw = payload_to_bytes(hex_str)
#     except ValueError as e:
#         update_send_status(
#             status="failed",
#             product_id=req.product_id,
#             token_id=token_id,
#         )
#         return {"success": False, "error": f"Invalid hex data: {e}"}
#
#     if not raw:
#         update_send_status(
#             status="failed",
#             product_id=req.product_id,
#             token_id=token_id,
#         )
#         return {"success": False, "error": "Empty payload"}
#
#     print(
#         f"[BLE] payload bytes={len(raw)} job={job_id} chars={len(hex_str)}",
#         flush=True,
#     )
#     if hex_str.startswith("start#") and len(raw) != len(hex_str):
#         print(
#             "[BLE] ERROR: ASCII length mismatch — check payload_to_bytes",
#             flush=True,
#         )
#
#     # Await full BLE transfer
#     result = await send_hex_to_device(job_id, token_id, raw)
#
#     ok = bool(result.get("success"))
#     status = "success" if ok else "failed"
#
#     # Update DB final status
#     update_send_status(
#         status=status,
#         product_id=req.product_id,
#         token_id=token_id,
#     )
#
#     if ok:
#         return {
#             "success": True,
#             "token_id": token_id,
#             "job_id": job_id,
#             "bytes": result.get("bytes", len(raw)),
#             "chars": len(hex_str),
#             "mac": result.get("mac"),
#             "message": result.get("message") or "Transfer complete",
#             "send_status": status,
#         }
#
#     return {
#         "success": False,
#         "token_id": token_id,
#         "job_id": job_id,
#         "error": result.get("message") or "BLE send failed",
#         "mac": result.get("mac"),
#         "send_status": status,
#     }
#
#
# @router.get("/status/{job_id}")
# def ble_status(job_id: str):
#     """Optional debug only — frontend should not poll this."""
#     job = get_job(job_id)
#     if not job:
#         return {"success": False, "error": "Job not found"}
#     return {"success": True, "data": job}


# from fastapi import APIRouter
# from pydantic import BaseModel
# from typing import Optional
# import os
# import sqlite3
#
# from app.services.ble_sender import create_job, get_job, send_hex_to_device
#
# router = APIRouter(prefix="/api/ble", tags=["ble"])
#
# # Matches your layout: ~/flaskApp/backend/data/threecolor.db
# BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
# DB_PATH = os.path.join(BASE_DIR, "data", "threecolor.db")
# # Absolute fallback if needed:
# # DB_PATH = "/home/pi/flaskApp/backend/data/threecolor.db"
#
#
# class SendHexRequest(BaseModel):
#     token_id: str
#     hex_data: str
#     product_id: Optional[int] = None
#
#
# def payload_to_bytes(hex_data: str) -> bytes:
#     data = (hex_data or "").strip()
#     if not data:
#         return b""
#     if data.startswith("start#") and data.endswith("#end"):
#         return data.encode("ascii")
#     cleaned = (
#         data.replace(" ", "")
#         .replace("\n", "")
#         .replace("\r", "")
#         .replace("\t", "")
#     )
#     return bytes.fromhex(cleaned)
#
#
# def update_send_status(
#     *,
#     status: str,
#     product_id: Optional[int] = None,
#     token_id: Optional[str] = None,
# ) -> None:
#     if status not in ("success", "failed", "pending"):
#         return
#     if product_id is None and not token_id:
#         return
#     try:
#         conn = sqlite3.connect(DB_PATH, timeout=10.0)
#         try:
#             if product_id is not None:
#                 cur = conn.execute(
#                     "UPDATE products SET send_status=? WHERE Id=?",
#                     (status, product_id),
#                 )
#             else:
#                 cur = conn.execute(
#                     "UPDATE products SET send_status=? WHERE displayId=?",
#                     (status, token_id),
#                 )
#             conn.commit()
#             print(
#                 f"[BLE] DB send_status={status} product_id={product_id} "
#                 f"token={token_id} rows={cur.rowcount}",
#                 flush=True,
#             )
#         finally:
#             conn.close()
#     except Exception as e:
#         print(f"[BLE] DB update send_status failed: {e}", flush=True)
#
#
# @router.post("/send-hex")
# async def send_hex(req: SendHexRequest):
#     raw_len = len(req.hex_data or "")
#     print(f"[BLE] POST send-hex token={req.token_id!r} chars={raw_len}", flush=True)
#
#     if not req.token_id or not str(req.token_id).strip():
#         return {"success": False, "error": "token_id required"}
#     if not req.hex_data or not str(req.hex_data).strip():
#         return {"success": False, "error": "hex_data required"}
#
#     hex_str = req.hex_data.strip()
#     token_id = req.token_id.strip()
#
#     if hex_str.startswith("start#") and hex_str.endswith("#end"):
#         if "2A" not in hex_str:
#             return {
#                 "success": False,
#                 "error": "Invalid threeColor hex (missing 2A separator)",
#             }
#
#     job_id = create_job(token_id)
#     update_send_status(
#         status="pending", product_id=req.product_id, token_id=token_id
#     )
#
#     try:
#         raw = payload_to_bytes(hex_str)
#     except ValueError as e:
#         update_send_status(
#             status="failed", product_id=req.product_id, token_id=token_id
#         )
#         return {"success": False, "error": f"Invalid hex data: {e}"}
#
#     if not raw:
#         update_send_status(
#             status="failed", product_id=req.product_id, token_id=token_id
#         )
#         return {"success": False, "error": "Empty payload"}
#
#     result = await send_hex_to_device(job_id, token_id, raw)
#     ok = bool(result.get("success"))
#     status = "success" if ok else "failed"
#     update_send_status(
#         status=status, product_id=req.product_id, token_id=token_id
#     )
#
#     if ok:
#         return {
#             "success": True,
#             "token_id": token_id,
#             "job_id": job_id,
#             "bytes": result.get("bytes", len(raw)),
#             "chars": len(hex_str),
#             "mac": result.get("mac"),
#             "message": result.get("message") or "Transfer complete",
#             "send_status": status,
#         }
#
#     return {
#         "success": False,
#         "token_id": token_id,
#         "job_id": job_id,
#         "error": result.get("message") or "BLE send failed",
#         "mac": result.get("mac"),
#         "send_status": status,
#     }
#
#
# @router.get("/status/{job_id}")
# def ble_status(job_id: str):
#     job = get_job(job_id)
#     if not job:
#         return {"success": False, "error": "Job not found"}
#     return {"success": True, "data": job}



#dbus
# from fastapi import APIRouter
# from pydantic import BaseModel
# from typing import Optional
# import os
# import sqlite3
#
# from app.services.ble_sender import create_job, get_job, send_hex_to_device
#
# router = APIRouter(prefix="/api/ble", tags=["ble"])
#
# BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
# DB_PATH = os.path.join(BASE_DIR, "data", "threecolor.db")
# # If needed:
# # DB_PATH = "/home/pi/flaskApp/backend/data/threecolor.db"
#
#
# class SendHexRequest(BaseModel):
#     token_id: str
#     hex_data: str
#     product_id: Optional[int] = None
#
#
# def payload_to_bytes(hex_data: str) -> bytes:
#     """
#     threeColor: start#{black}2A{red}#end → ASCII (do NOT fromhex whole string).
#     Plain hex → bytes.fromhex.
#     """
#     data = (hex_data or "").strip()
#     if not data:
#         return b""
#
#     if data.startswith("start#") and data.endswith("#end"):
#         return data.encode("ascii")
#
#     cleaned = (
#         data.replace(" ", "")
#         .replace("\n", "")
#         .replace("\r", "")
#         .replace("\t", "")
#     )
#     return bytes.fromhex(cleaned)
#
#
# def update_send_status(
#     *,
#     status: str,
#     product_id: Optional[int] = None,
#     token_id: Optional[str] = None,
# ) -> None:
#     if status not in ("success", "failed", "pending"):
#         return
#     if product_id is None and not token_id:
#         return
#
#     try:
#         conn = sqlite3.connect(DB_PATH, timeout=10.0)
#         try:
#             if product_id is not None:
#                 cur = conn.execute(
#                     "UPDATE products SET send_status=? WHERE Id=?",
#                     (status, product_id),
#                 )
#             else:
#                 cur = conn.execute(
#                     "UPDATE products SET send_status=? WHERE displayId=?",
#                     (status, token_id),
#                 )
#             conn.commit()
#             print(
#                 f"[BLE] DB send_status={status} product_id={product_id} "
#                 f"token={token_id} rows={cur.rowcount}",
#                 flush=True,
#             )
#         finally:
#             conn.close()
#     except Exception as e:
#         print(f"[BLE] DB update send_status failed: {e}", flush=True)
#
#
# @router.post("/send-hex")
# async def send_hex(req: SendHexRequest):
#     raw_len = len(req.hex_data or "")
#     print(
#         f"[BLE] POST send-hex token={req.token_id!r} chars={raw_len}",
#         flush=True,
#     )
#
#     if not req.token_id or not str(req.token_id).strip():
#         return {"success": False, "error": "token_id required"}
#
#     if not req.hex_data or not str(req.hex_data).strip():
#         return {"success": False, "error": "hex_data required"}
#
#     hex_str = req.hex_data.strip()
#     token_id = req.token_id.strip()
#
#     if hex_str.startswith("start#") and hex_str.endswith("#end"):
#         if "2A" not in hex_str:
#             return {
#                 "success": False,
#                 "error": "Invalid threeColor hex (missing 2A separator)",
#             }
#     else:
#         print("[BLE] WARN: payload is not start#...#end", flush=True)
#
#     job_id = create_job(token_id)
#
#     update_send_status(
#         status="pending",
#         product_id=req.product_id,
#         token_id=token_id,
#     )
#
#     try:
#         raw = payload_to_bytes(hex_str)
#     except ValueError as e:
#         update_send_status(
#             status="failed",
#             product_id=req.product_id,
#             token_id=token_id,
#         )
#         return {"success": False, "error": f"Invalid hex data: {e}"}
#
#     if not raw:
#         update_send_status(
#             status="failed",
#             product_id=req.product_id,
#             token_id=token_id,
#         )
#         return {"success": False, "error": "Empty payload"}
#
#     print(
#         f"[BLE] payload bytes={len(raw)} job={job_id} chars={len(hex_str)}",
#         flush=True,
#     )
#
#     result = await send_hex_to_device(job_id, token_id, raw)
#
#     ok = bool(result.get("success"))
#     status = "success" if ok else "failed"
#
#     update_send_status(
#         status=status,
#         product_id=req.product_id,
#         token_id=token_id,
#     )
#
#     if ok:
#         return {
#             "success": True,
#             "token_id": token_id,
#             "job_id": job_id,
#             "bytes": result.get("bytes", len(raw)),
#             "chars": len(hex_str),
#             "mac": result.get("mac"),
#             "message": result.get("message") or "Transfer complete",
#             "send_status": status,
#         }
#
#     return {
#         "success": False,
#         "token_id": token_id,
#         "job_id": job_id,
#         "error": result.get("message") or "BLE send failed",
#         "mac": result.get("mac"),
#         "send_status": status,
#     }
#
#
# @router.get("/status/{job_id}")
# def ble_status(job_id: str):
#     job = get_job(job_id)
#     if not job:
#         return {"success": False, "error": "Job not found"}
#     return {"success": True, "data": job}


#dbus and logs

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
import os
import sqlite3

from app.services.ble_sender import create_job, get_job, send_hex_to_device

router = APIRouter(prefix="/api/ble", tags=["ble"])

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "threecolor.db")


class SendHexRequest(BaseModel):
    token_id: str
    hex_data: str
    product_id: Optional[int] = None


def payload_to_bytes(hex_data: str) -> bytes:
    """
    threeColor: start#{black}2A{red}#end → ASCII (do NOT fromhex whole string).
    Plain hex → bytes.fromhex.
    """
    data = (hex_data or "").strip()
    if not data:
        return b""

    if data.startswith("start#") and data.endswith("#end"):
        return data.encode("ascii")

    cleaned = (
        data.replace(" ", "")
        .replace("\n", "")
        .replace("\r", "")
        .replace("\t", "")
    )
    return bytes.fromhex(cleaned)


def update_send_status(
    *,
    status: str,
    product_id: Optional[int] = None,
    token_id: Optional[str] = None,
) -> None:
    if status not in ("success", "failed", "pending"):
        return
    if product_id is None and not token_id:
        return

    try:
        conn = sqlite3.connect(DB_PATH, timeout=10.0)
        try:
            if product_id is not None:
                cur = conn.execute(
                    "UPDATE products SET send_status=? WHERE Id=?",
                    (status, product_id),
                )
            else:
                cur = conn.execute(
                    "UPDATE products SET send_status=? WHERE displayId=?",
                    (status, token_id),
                )
            conn.commit()
            if cur.rowcount == 0:
                print(
                    f"[BLE] DB warn: no row updated status={status} "
                    f"product_id={product_id} token={token_id}",
                    flush=True,
                )
        finally:
            conn.close()
    except Exception as e:
        print(f"[BLE] DB update send_status failed: {e}", flush=True)


@router.post("/send-hex")
async def send_hex(req: SendHexRequest):
    if not req.token_id or not str(req.token_id).strip():
        return {"success": False, "error": "token_id required"}

    if not req.hex_data or not str(req.hex_data).strip():
        return {"success": False, "error": "hex_data required"}

    hex_str = req.hex_data.strip()
    token_id = req.token_id.strip()

    if hex_str.startswith("start#") and hex_str.endswith("#end"):
        if "2A" not in hex_str:
            return {
                "success": False,
                "error": "Invalid threeColor hex (missing 2A separator)",
            }

    job_id = create_job(token_id)

    update_send_status(
        status="pending",
        product_id=req.product_id,
        token_id=token_id,
    )

    try:
        raw = payload_to_bytes(hex_str)
    except ValueError as e:
        update_send_status(
            status="failed",
            product_id=req.product_id,
            token_id=token_id,
        )
        return {"success": False, "error": f"Invalid hex data: {e}"}

    if not raw:
        update_send_status(
            status="failed",
            product_id=req.product_id,
            token_id=token_id,
        )
        return {"success": False, "error": "Empty payload"}

    print(f"[BLE] POST send-hex token={token_id!r} bytes={len(raw)}", flush=True)

    result = await send_hex_to_device(job_id, token_id, raw)

    ok = bool(result.get("success"))
    status = "success" if ok else "failed"

    update_send_status(
        status=status,
        product_id=req.product_id,
        token_id=token_id,
    )

    if ok:
        return {
            "success": True,
            "token_id": token_id,
            "job_id": job_id,
            "bytes": result.get("bytes", len(raw)),
            "chars": len(hex_str),
            "mac": result.get("mac"),
            "message": result.get("message") or "Transfer complete",
            "send_status": status,
        }

    return {
        "success": False,
        "token_id": token_id,
        "job_id": job_id,
        "error": result.get("message") or "BLE send failed",
        "mac": result.get("mac"),
        "send_status": status,
    }


@router.get("/status/{job_id}")
def ble_status(job_id: str):
    job = get_job(job_id)
    if not job:
        return {"success": False, "error": "Job not found"}
    return {"success": True, "data": job}