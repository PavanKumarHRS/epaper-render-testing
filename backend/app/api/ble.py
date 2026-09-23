# #dbus and logs

# from fastapi import APIRouter
# from pydantic import BaseModel
# from typing import Optional
# import os
# import sqlite3

# from app.services.ble_sender import create_job, get_job, send_hex_to_device

# router = APIRouter(prefix="/api/ble", tags=["ble"])

# BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
# DB_PATH = os.path.join(BASE_DIR, "data", "threecolor.db")


# class SendHexRequest(BaseModel):
#     token_id: str
#     hex_data: str
#     product_id: Optional[int] = None


# def payload_to_bytes(hex_data: str) -> bytes:
#     """
#     threeColor: start#{black}2A{red}#end → ASCII (do NOT fromhex whole string).
#     Plain hex → bytes.fromhex.
#     """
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
#             if cur.rowcount == 0:
#                 print(
#                     f"[BLE] DB warn: no row updated status={status} "
#                     f"product_id={product_id} token={token_id}",
#                     flush=True,
#                 )
#         finally:
#             conn.close()
#     except Exception as e:
#         print(f"[BLE] DB update send_status failed: {e}", flush=True)


# @router.post("/send-hex")
# async def send_hex(req: SendHexRequest):
#     if not req.token_id or not str(req.token_id).strip():
#         return {"success": False, "error": "token_id required"}

#     if not req.hex_data or not str(req.hex_data).strip():
#         return {"success": False, "error": "hex_data required"}

#     hex_str = req.hex_data.strip()
#     token_id = req.token_id.strip()

#     if hex_str.startswith("start#") and hex_str.endswith("#end"):
#         if "2A" not in hex_str:
#             return {
#                 "success": False,
#                 "error": "Invalid threeColor hex (missing 2A separator)",
#             }

#     job_id = create_job(token_id)

#     update_send_status(
#         status="pending",
#         product_id=req.product_id,
#         token_id=token_id,
#     )

#     try:
#         raw = payload_to_bytes(hex_str)
#     except ValueError as e:
#         update_send_status(
#             status="failed",
#             product_id=req.product_id,
#             token_id=token_id,
#         )
#         return {"success": False, "error": f"Invalid hex data: {e}"}

#     if not raw:
#         update_send_status(
#             status="failed",
#             product_id=req.product_id,
#             token_id=token_id,
#         )
#         return {"success": False, "error": "Empty payload"}

#     print(f"[BLE] POST send-hex token={token_id!r} bytes={len(raw)}", flush=True)

#     result = await send_hex_to_device(job_id, token_id, raw)

#     ok = bool(result.get("success"))
#     status = "success" if ok else "failed"

#     update_send_status(
#         status=status,
#         product_id=req.product_id,
#         token_id=token_id,
#     )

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

#     return {
#         "success": False,
#         "token_id": token_id,
#         "job_id": job_id,
#         "error": result.get("message") or "BLE send failed",
#         "mac": result.get("mac"),
#         "send_status": status,
#     }


# @router.get("/status/{job_id}")
# def ble_status(job_id: str):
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
# from app.services.ble_sender import (
#     create_job,
#     get_job,
#     update_job,
#     get_pending_jobs,
#     get_next_job,
# )
#
# router = APIRouter(prefix="/api/ble", tags=["ble"])
#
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
# class ConnectStatusRequest(BaseModel):
#     job_id: str
#     status: str                    # "connected" or "failed"
#     message: Optional[str] = None
#
#
# class SendResultRequest(BaseModel):
#     job_id: str
#     status: str                    # "success" or "failed"
#     message: Optional[str] = None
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
#         finally:
#             conn.close()
#     except Exception as e:
#         print(f"[BLE] DB update failed: {e}", flush=True)
#
#
# # ====================== FRONTEND APIs ======================
#
# @router.post("/send-hex")
# async def send_hex(req: SendHexRequest):
#     """Frontend calls this. We only create a job. ESP will do the real work."""
#     if not req.token_id or not str(req.token_id).strip():
#         return {"success": False, "error": "token_id required"}
#
#     if not req.hex_data or not str(req.hex_data).strip():
#         return {"success": False, "error": "hex_data required"}
#
#     token_id = req.token_id.strip()
#     hex_str = req.hex_data.strip()
#
#     job_id = create_job(token_id=token_id, hex_data=hex_str, product_id=req.product_id)
#
#     update_send_status(status="pending", product_id=req.product_id, token_id=token_id)
#
#     print(f"[BLE] Job created → {job_id} | token={token_id}", flush=True)
#
#     return {
#         "success": True,
#         "job_id": job_id,
#         "token_id": token_id,
#         "message": "Job created. Waiting for ESP...",
#         "send_status": "pending",
#     }
#
#
# @router.get("/status/{job_id}")
# def ble_status(job_id: str):
#     job = get_job(job_id)
#     if not job:
#         return {"success": False, "error": "Job not found"}
#     return {"success": True, "data": job}
#
#
# # ====================== ESP APIs ======================
#
# @router.get("/next-job")
# def next_job():
#     """ESP calls this to get next device to scan"""
#     job = get_next_job()
#     if not job:
#         return {"success": True, "job": None}
#     return {"success": True, "job": job}
#
#
# @router.get("/jobs")
# def list_pending_jobs():
#     """ESP can also get all pending jobs"""
#     return {"success": True, "jobs": get_pending_jobs()}
#
#
# @router.post("/connect-status")
# async def connect_status(req: ConnectStatusRequest):
#     """ESP reports connection result"""
#     job = get_job(req.job_id)
#     if not job:
#         return {"success": False, "error": "Job not found"}
#
#     if req.status == "connected":
#         update_job(req.job_id, stage="connected", percent=50, message="Connected by ESP")
#         # Return hex data so ESP can send it
#         return {
#             "success": True,
#             "action": "send_data",
#             "job_id": req.job_id,
#             "token_id": job["token_id"],
#             "hex_data": job["hex_data"],
#         }
#     else:
#         update_job(req.job_id, stage="failed", percent=100, message=req.message or "Connect failed", success=False)
#         update_send_status(status="failed", product_id=job.get("product_id"), token_id=job["token_id"])
#         return {"success": True, "action": "none"}
#
#
# @router.post("/send-result")
# async def send_result(req: SendResultRequest):
#     """ESP reports final send result"""
#     job = get_job(req.job_id)
#     if not job:
#         return {"success": False, "error": "Job not found"}
#
#     if req.status == "success":
#         update_job(req.job_id, stage="done", percent=100, message="Sent successfully", success=True)
#         update_send_status(status="success", product_id=job.get("product_id"), token_id=job["token_id"])
#     else:
#         update_job(req.job_id, stage="failed", percent=100, message=req.message or "Send failed", success=False)
#         update_send_status(status="failed", product_id=job.get("product_id"), token_id=job["token_id"])
#
#     return {"success": True}


from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
import os
import sqlite3

from app.services.ble_sender import (
    create_job,
    get_job,
    update_job,
    get_next_job,
    get_pending_jobs,
)

router = APIRouter(prefix="/api/ble", tags=["ble"])

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "threecolor.db")


class StartJobRequest(BaseModel):
    token_id: str
    product_id: Optional[int] = None


class ConnectStatusRequest(BaseModel):
    job_id: str
    status: str                    # "connected" or "failed"
    message: Optional[str] = None


class AttachHexRequest(BaseModel):
    job_id: str
    hex_data: str


class SendResultRequest(BaseModel):
    job_id: str
    status: str                    # "success" or "failed"
    message: Optional[str] = None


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
                conn.execute(
                    "UPDATE products SET send_status=? WHERE Id=?",
                    (status, product_id),
                )
            else:
                conn.execute(
                    "UPDATE products SET send_status=? WHERE displayId=?",
                    (status, token_id),
                )
            conn.commit()
        finally:
            conn.close()
    except Exception as e:
        print(f"[BLE] DB update failed: {e}", flush=True)


# ====================== FRONTEND APIs ======================

@router.post("/start")
async def start_job(req: StartJobRequest):
    """Frontend calls this first - only sends device name"""
    if not req.token_id or not str(req.token_id).strip():
        return {"success": False, "error": "token_id required"}

    token_id = req.token_id.strip()
    job_id = create_job(token_id=token_id, product_id=req.product_id)

    update_send_status(status="pending", product_id=req.product_id, token_id=token_id)

    print(f"[BLE] Job started → {job_id} | token={token_id}", flush=True)

    return {
        "success": True,
        "job_id": job_id,
        "token_id": token_id,
        "message": "Job created. Waiting for Pi to scan...",
        "send_status": "pending",
    }


@router.post("/attach-hex")
async def attach_hex(req: AttachHexRequest):
    """Frontend calls this AFTER Pi reports connected"""
    job = get_job(req.job_id)
    if not job:
        return {"success": False, "error": "Job not found"}

    if job["stage"] not in ("connected", "waiting_hex"):
        return {"success": False, "error": f"Job is in stage {job['stage']}, cannot attach hex"}

    update_job(
        req.job_id,
        stage="waiting_hex",
        percent=60,
        message="Hex received, waiting for Pi to send",
        hex_data=req.hex_data,
    )

    return {"success": True, "message": "Hex attached successfully"}


@router.get("/status/{job_id}")
def ble_status(job_id: str):
    job = get_job(job_id)
    if not job:
        return {"success": False, "error": "Job not found"}
    return {"success": True, "data": job}


# ====================== PI APIs ======================

@router.get("/next-job")
def next_job():
    """Pi calls this to get next device to scan"""
    job = get_next_job()
    if not job:
        return {"success": True, "job": None}
    return {"success": True, "job": job}


@router.post("/connect-status")
async def connect_status(req: ConnectStatusRequest):
    """Pi reports connection result"""
    job = get_job(req.job_id)
    if not job:
        return {"success": False, "error": "Job not found"}

    if req.status == "connected":
        update_job(
            req.job_id,
            stage="connected",
            percent=50,
            message="Connected - waiting for hex",
        )
        return {
            "success": True,
            "action": "wait_hex",          # tell Pi to wait
            "job_id": req.job_id,
        }
    else:
        update_job(
            req.job_id,
            stage="failed",
            percent=100,
            message=req.message or "Connect failed",
            success=False,
        )
        update_send_status(
            status="failed",
            product_id=job.get("product_id"),
            token_id=job["token_id"],
        )
        return {"success": True, "action": "none"}


@router.get("/job-hex/{job_id}")
def get_job_hex(job_id: str):
    """Pi calls this to get hex after it is attached"""
    job = get_job(job_id)
    if not job:
        return {"success": False, "error": "Job not found"}

    if not job.get("hex_data"):
        return {"success": True, "hex_data": None, "message": "Hex not ready yet"}

    update_job(job_id, stage="sending", percent=70, message="Sending data...")
    return {
        "success": True,
        "hex_data": job["hex_data"],
        "token_id": job["token_id"],
    }


@router.post("/send-result")
async def send_result(req: SendResultRequest):
    """Pi reports final send result"""
    job = get_job(req.job_id)
    if not job:
        return {"success": False, "error": "Job not found"}

    if req.status == "success":
        update_job(req.job_id, stage="done", percent=100, message="Sent successfully", success=True)
        update_send_status(status="success", product_id=job.get("product_id"), token_id=job["token_id"])
    else:
        update_job(req.job_id, stage="failed", percent=100, message=req.message or "Send failed", success=False)
        update_send_status(status="failed", product_id=job.get("product_id"), token_id=job["token_id"])

    return {"success": True}