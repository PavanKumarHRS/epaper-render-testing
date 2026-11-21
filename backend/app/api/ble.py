# # from fastapi import APIRouter, HTTPException
# # from fastapi.responses import Response
# # from pydantic import BaseModel
# # from typing import Optional
# # import binascii
# # import os
# #
# # from app.services.ble_sender import (
# #     create_job,
# #     get_job,
# #     update_job,
# #     get_pending_jobs,
# #     get_next_job,
# # )
# # from app.services.database import get_connection
# #
# # router = APIRouter(prefix="/api/ble", tags=["ble"])
# #
# #
# # class SendHexRequest(BaseModel):
# #     token_id: str
# #     hex_data: Optional[str] = None
# #     product_id: Optional[int] = None
# #     display_size: Optional[str] = "3.52"
# #
# #
# # class ConnectStatusRequest(BaseModel):
# #     job_id: str
# #     status: str  # "connected" or "failed"
# #     message: Optional[str] = None
# #
# #
# # class SendResultRequest(BaseModel):
# #     job_id: str
# #     status: str  # "success" or "failed"
# #     message: Optional[str] = None
# #
# #
# # def update_send_status(
# #     *,
# #     status: str,
# #     product_id: Optional[int] = None,
# #     token_id: Optional[str] = None,
# # ) -> None:
# #     if status not in ("success", "failed", "pending"):
# #         return
# #     if product_id is None and not token_id:
# #         print("[BLE] DB skip: no product_id/token_id", flush=True)
# #         return
# #
# #     try:
# #         conn = get_connection()
# #         try:
# #             cur = conn.cursor()
# #             if product_id is not None:
# #                 cur.execute(
# #                     "UPDATE products SET send_status=%s WHERE Id=%s",
# #                     (status, int(product_id)),
# #                 )
# #                 key = f"Id={product_id}"
# #             else:
# #                 cur.execute(
# #                     "UPDATE products SET send_status=%s WHERE displayId=%s",
# #                     (status, str(token_id).strip()),
# #                 )
# #                 key = f"displayId={token_id}"
# #             conn.commit()
# #             print(
# #                 f"[BLE] MySQL update → {status} | {key} | rows={cur.rowcount}",
# #                 flush=True,
# #             )
# #             cur.close()
# #         finally:
# #             conn.close()
# #     except Exception as e:
# #         print(f"[BLE] MySQL update failed: {e}", flush=True)
# #
# #
# # def _to_hex_string(data: bytes) -> str:
# #     """ESP streams hex digits from JSON and converts to binary."""
# #     return binascii.hexlify(data).decode("ascii")
# #
# #
# # def _payload_to_bytes(hex_data: str) -> bytes:
# #     """
# #     Frontend may send:
# #     - start#...#end as ASCII text
# #     - pure hex string
# #     """
# #     data = (hex_data or "").strip()
# #     if not data:
# #         return b""
# #
# #     if data.startswith("start#") and data.endswith("#end"):
# #         return data.encode("latin-1", errors="ignore")
# #
# #     cleaned = (
# #         data.replace(" ", "")
# #         .replace("\n", "")
# #         .replace("\r", "")
# #         .replace("\t", "")
# #     )
# #     try:
# #         return bytes.fromhex(cleaned)
# #     except Exception:
# #         # fallback: treat as raw text payload
# #         return data.encode("latin-1", errors="ignore")
# #
# #
# # # ====================== FRONTEND ======================
# #
# # @router.post("/send-hex")
# # async def send_hex(req: SendHexRequest):
# #     if not req.token_id or not str(req.token_id).strip():
# #         return {"success": False, "error": "token_id required"}
# #
# #     token_id = req.token_id.strip()
# #     display_size = (req.display_size or "3.52").strip()
# #
# #     # ---- build binary payload ----
# #     if display_size == "3.68":
# #         try:
# #             from app.services.image_hex_6color import generate_6color_demo_hex
# #
# #             raw = generate_6color_demo_hex("DEMO")
# #             # generate_6color_demo_hex currently returns latin-1 string of bytes
# #             if isinstance(raw, str):
# #                 payload = raw.encode("latin-1", errors="ignore")
# #             else:
# #                 payload = bytes(raw)
# #             print(f"[BLE] 3.68 payload bytes={len(payload)}", flush=True)
# #         except Exception as e:
# #             print(f"[BLE] 3.68 generate failed: {e}", flush=True)
# #             return {"success": False, "error": f"3.68 generate failed: {e}"}
# #     else:
# #         if not req.hex_data or not str(req.hex_data).strip():
# #             return {"success": False, "error": "hex_data required for this display size"}
# #         payload = _payload_to_bytes(req.hex_data)
# #         if not payload:
# #             return {"success": False, "error": "empty payload"}
# #
# #     # Store HEX STRING for ESP JSON streaming decoder
# #     hex_str = _to_hex_string(payload)
# #
# #     job_id = create_job(
# #         token_id=token_id,
# #         hex_data=hex_str,          # hex digits, not raw binary text
# #         product_id=req.product_id,
# #     )
# #
# #     # also keep raw length in job if update_job supports extra fields
# #     try:
# #         update_job(
# #             job_id,
# #             stage="pending_scan",
# #             percent=5,
# #             message=f"Queued ({len(payload)} bytes)",
# #         )
# #     except Exception:
# #         pass
# #
# #     update_send_status(
# #         status="pending",
# #         product_id=req.product_id,
# #         token_id=token_id,
# #     )
# #
# #     print(
# #         f"[BLE] Job created → {job_id} | token={token_id} | size={display_size} | payload={len(payload)} | hex_chars={len(hex_str)}",
# #         flush=True,
# #     )
# #
# #     return {
# #         "success": True,
# #         "job_id": job_id,
# #         "token_id": token_id,
# #         "display_size": display_size,
# #         "bytes": len(payload),
# #         "message": "Job created. Waiting for ESP...",
# #         "send_status": "pending",
# #     }
# #
# #
# # @router.get("/status/{job_id}")
# # def ble_status(job_id: str):
# #     job = get_job(job_id)
# #     if not job:
# #         return {"success": False, "error": "Job not found"}
# #
# #     # do not dump huge hex into status UI
# #     data = dict(job)
# #     hex_data = data.get("hex_data") or ""
# #     data["hex_len"] = len(hex_data)
# #     data["hex_data"] = None
# #     return {"success": True, "data": data}
# #
# #
# # # ====================== ESP ======================
# # #
# # # @router.get("/next-job")
# # # def next_job():
# # #     job = get_next_job()
# # #     if not job:
# # #         return {"success": True, "job": None}
# # #
# # #     # only small fields for poll
# # #     return {
# # #         "success": True,
# # #         "job": {
# # #             "job_id": job.get("job_id"),
# # #             "token_id": job.get("token_id"),
# # #             "action": "scan_connect",
# # #             "stage": job.get("stage"),
# # #         },
# # #     }
# #
# # @router.get("/next-job")
# # def next_job():
# #     job = get_next_job()
# #     if not job:
# #         return {"success": True, "job": None}
# #
# #     return {
# #         "success": True,
# #         "job": {
# #             "job_id": job.get("job_id"),
# #             "token_id": job.get("token_id"),
# #             "action": "scan_connect",
# #             "stage": job.get("stage"),
# #         },
# #     }
# #
# #
# # @router.get("/jobs")
# # def list_pending_jobs():
# #     return {"success": True, "jobs": get_pending_jobs()}
# #
# #
# # @router.post("/connect-status")
# # async def connect_status(req: ConnectStatusRequest):
# #     job = get_job(req.job_id)
# #     if not job:
# #         return {"success": False, "error": "Job not found"}
# #
# #     if req.status == "connected":
# #         update_job(
# #             req.job_id,
# #             stage="connected",
# #             percent=50,
# #             message="Connected by ESP",
# #         )
# #
# #         hex_data = job.get("hex_data") or ""
# #         # hex_data is already ASCII hex digits for ESP streamer
# #         print(
# #             f"[BLE] connect-status connected job={req.job_id} hex_chars={len(hex_data)}",
# #             flush=True,
# #         )
# #
# #         return {
# #             "success": True,
# #             "action": "send_data",
# #             "job_id": req.job_id,
# #             "token_id": job.get("token_id"),
# #             "hex_data": hex_data,  # large, but ESP streams it
# #         }
# #
# #     # failed / not found
# #     update_job(
# #         req.job_id,
# #         stage="failed",
# #         percent=100,
# #         message=req.message or "Connect failed",
# #         success=False,
# #     )
# #     update_send_status(
# #         status="failed",
# #         product_id=job.get("product_id"),
# #         token_id=job.get("token_id"),
# #     )
# #     return {"success": True, "action": "none"}
# #
# #
# # @router.post("/send-result")
# # async def send_result(req: SendResultRequest):
# #     job = get_job(req.job_id)
# #     if not job:
# #         return {"success": False, "error": "Job not found"}
# #
# #     if req.status == "success":
# #         update_job(
# #             req.job_id,
# #             stage="done",
# #             percent=100,
# #             message="Sent successfully",
# #             success=True,
# #         )
# #         update_send_status(
# #             status="success",
# #             product_id=job.get("product_id"),
# #             token_id=job.get("token_id"),
# #         )
# #     else:
# #         update_job(
# #             req.job_id,
# #             stage="failed",
# #             percent=100,
# #             message=req.message or "Send failed",
# #             success=False,
# #         )
# #         update_send_status(
# #             status="failed",
# #             product_id=job.get("product_id"),
# #             token_id=job.get("token_id"),
# #         )
# #
# #     return {"success": True}
# #
# #
# # # Optional: raw binary download (better long-term than JSON)
# # @router.get("/job-data/{job_id}")
# # def job_data(job_id: str):
# #     job = get_job(job_id)
# #     if not job:
# #         raise HTTPException(status_code=404, detail="Job not found")
# #
# #     hex_data = job.get("hex_data") or ""
# #     if not hex_data:
# #         raise HTTPException(status_code=404, detail="No payload")
# #
# #     try:
# #         payload = bytes.fromhex(hex_data)
# #     except Exception:
# #         payload = str(hex_data).encode("latin-1", errors="ignore")
# #
# #     return Response(
# #         content=payload,
# #         media_type="application/octet-stream",
# #         headers={
# #             "Content-Length": str(len(payload)),
# #             "X-Job-Id": job_id,
# #             "X-Token-Id": str(job.get("token_id") or ""),
# #         },
# #     )
#
#
# from fastapi import APIRouter, HTTPException
# from fastapi.responses import Response
# from pydantic import BaseModel
# from typing import Optional
# import binascii
# import os
#
# from app.services.ble_sender import (
#     create_job,
#     get_job,
#     update_job,
#     get_pending_jobs,
#     get_next_job,
# )
# from app.services.database import get_connection
#
# router = APIRouter(prefix="/api/ble", tags=["ble"])
#
#
# class SendHexRequest(BaseModel):
#     token_id: str
#     hex_data: Optional[str] = None
#     product_id: Optional[int] = None
#     display_size: Optional[str] = "3.52"
#
#
# class ConnectStatusRequest(BaseModel):
#     job_id: str
#     status: str  # "connected" or "failed"
#     message: Optional[str] = None
#     include_hex: bool = False  # legacy clients only; new ESP firmware uses /job-data
#
#
# class SendResultRequest(BaseModel):
#     job_id: str
#     status: str  # "success" or "failed"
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
#         print("[BLE] DB skip: no product_id/token_id", flush=True)
#         return
#
#     try:
#         conn = get_connection()
#         try:
#             cur = conn.cursor()
#             if product_id is not None:
#                 cur.execute(
#                     "UPDATE products SET send_status=%s WHERE Id=%s",
#                     (status, int(product_id)),
#                 )
#                 key = f"Id={product_id}"
#             else:
#                 cur.execute(
#                     "UPDATE products SET send_status=%s WHERE displayId=%s",
#                     (status, str(token_id).strip()),
#                 )
#                 key = f"displayId={token_id}"
#             conn.commit()
#             print(
#                 f"[BLE] MySQL update → {status} | {key} | rows={cur.rowcount}",
#                 flush=True,
#             )
#             cur.close()
#         finally:
#             conn.close()
#     except Exception as e:
#         print(f"[BLE] MySQL update failed: {e}", flush=True)
#
#
# def _to_hex_string(data: bytes) -> str:
#     """ESP streams hex digits from JSON and converts to binary."""
#     return binascii.hexlify(data).decode("ascii")
#
#
# def _payload_to_bytes(hex_data: str) -> bytes:
#     """
#     Frontend may send:
#     - start#...#end as ASCII text
#     - pure hex string
#     """
#     data = (hex_data or "").strip()
#     if not data:
#         return b""
#
#     if data.startswith("start#") and data.endswith("#end"):
#         return data.encode("latin-1", errors="ignore")
#
#     cleaned = (
#         data.replace(" ", "")
#         .replace("\n", "")
#         .replace("\r", "")
#         .replace("\t", "")
#     )
#     try:
#         return bytes.fromhex(cleaned)
#     except Exception:
#         # fallback: treat as raw text payload
#         return data.encode("latin-1", errors="ignore")
#
#
# # ====================== FRONTEND ======================
#
# @router.post("/send-hex")
# async def send_hex(req: SendHexRequest):
#     if not req.token_id or not str(req.token_id).strip():
#         return {"success": False, "error": "token_id required"}
#
#     token_id = req.token_id.strip()
#     display_size = (req.display_size or "3.52").strip()
#
#     # ---- build binary payload ----
#     if display_size == "3.68":
#         try:
#             from app.services.image_hex_6color import generate_6color_demo_hex
#
#             raw = generate_6color_demo_hex("DEMO")
#             # generate_6color_demo_hex currently returns latin-1 string of bytes
#             if isinstance(raw, str):
#                 payload = raw.encode("latin-1", errors="ignore")
#             else:
#                 payload = bytes(raw)
#             print(f"[BLE] 3.68 payload bytes={len(payload)}", flush=True)
#         except Exception as e:
#             print(f"[BLE] 3.68 generate failed: {e}", flush=True)
#             return {"success": False, "error": f"3.68 generate failed: {e}"}
#     else:
#         if not req.hex_data or not str(req.hex_data).strip():
#             return {"success": False, "error": "hex_data required for this display size"}
#         payload = _payload_to_bytes(req.hex_data)
#         if not payload:
#             return {"success": False, "error": "empty payload"}
#
#     # Store HEX STRING for ESP JSON streaming decoder
#     hex_str = _to_hex_string(payload)
#
#     job_id = create_job(
#         token_id=token_id,
#         hex_data=hex_str,          # hex digits, not raw binary text
#         product_id=req.product_id,
#     )
#
#     # also keep raw length in job if update_job supports extra fields
#     try:
#         update_job(
#             job_id,
#             stage="pending_scan",
#             percent=5,
#             message=f"Queued ({len(payload)} bytes)",
#         )
#     except Exception:
#         pass
#
#     update_send_status(
#         status="pending",
#         product_id=req.product_id,
#         token_id=token_id,
#     )
#
#     print(
#         f"[BLE] Job created → {job_id} | token={token_id} | size={display_size} | payload={len(payload)} | hex_chars={len(hex_str)}",
#         flush=True,
#     )
#
#     return {
#         "success": True,
#         "job_id": job_id,
#         "token_id": token_id,
#         "display_size": display_size,
#         "bytes": len(payload),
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
#
#     # do not dump huge hex into status UI
#     data = dict(job)
#     hex_data = data.get("hex_data") or ""
#     data["hex_len"] = len(hex_data)
#     data["hex_data"] = None
#     return {"success": True, "data": data}
#
#
# # ====================== ESP ======================
#
# @router.get("/next-job")
# def next_job():
#     job = get_next_job()
#     if not job:
#         return {"success": True, "job": None}
#
#     # only small fields for poll
#     return {
#         "success": True,
#         "job": {
#             "job_id": job.get("job_id"),
#             "token_id": job.get("token_id"),
#             "action": "scan_connect",
#             "stage": job.get("stage"),
#         },
#     }
#
#
# @router.get("/jobs")
# def list_pending_jobs():
#     return {"success": True, "jobs": get_pending_jobs()}
#
#
# @router.post("/connect-status")
# async def connect_status(req: ConnectStatusRequest):
#     job = get_job(req.job_id)
#     if not job:
#         return {"success": False, "error": "Job not found"}
#
#     if req.status == "connected":
#         update_job(
#             req.job_id,
#             stage="connected",
#             percent=50,
#             message="Connected by ESP",
#         )
#
#         hex_data = job.get("hex_data") or ""
#         # hex_data is already ASCII hex digits for ESP streamer
#         print(
#             f"[BLE] connect-status connected job={req.job_id} hex_chars={len(hex_data)}",
#             flush=True,
#         )
#
#         resp = {
#             "success": True,
#             "action": "send_data",
#             "job_id": req.job_id,
#             "token_id": job.get("token_id"),
#             "bytes": len(hex_data) // 2,
#             "data_url": f"/api/ble/job-data/{req.job_id}",
#         }
#         if req.include_hex:
#             resp["hex_data"] = hex_data
#         return resp
#
#     # failed / not found
#     update_job(
#         req.job_id,
#         stage="failed",
#         percent=100,
#         message=req.message or "Connect failed",
#         success=False,
#     )
#     update_send_status(
#         status="failed",
#         product_id=job.get("product_id"),
#         token_id=job.get("token_id"),
#     )
#     return {"success": True, "action": "none"}
#
#
# @router.post("/send-result")
# async def send_result(req: SendResultRequest):
#     job = get_job(req.job_id)
#     if not job:
#         return {"success": False, "error": "Job not found"}
#
#     if req.status == "success":
#         update_job(
#             req.job_id,
#             stage="done",
#             percent=100,
#             message="Sent successfully",
#             success=True,
#         )
#         update_send_status(
#             status="success",
#             product_id=job.get("product_id"),
#             token_id=job.get("token_id"),
#         )
#     else:
#         update_job(
#             req.job_id,
#             stage="failed",
#             percent=100,
#             message=req.message or "Send failed",
#             success=False,
#         )
#         update_send_status(
#             status="failed",
#             product_id=job.get("product_id"),
#             token_id=job.get("token_id"),
#         )
#
#     return {"success": True}
#
#
# # Optional: raw binary download (better long-term than JSON)
# @router.get("/job-data/{job_id}")
# def job_data(job_id: str):
#     job = get_job(job_id)
#     if not job:
#         raise HTTPException(status_code=404, detail="Job not found")
#
#     hex_data = job.get("hex_data") or ""
#     if not hex_data:
#         raise HTTPException(status_code=404, detail="No payload")
#
#     try:
#         payload = bytes.fromhex(hex_data)
#     except Exception:
#         payload = str(hex_data).encode("latin-1", errors="ignore")
#
#     return Response(
#         content=payload,
#         media_type="application/octet-stream",
#         headers={
#             "Content-Length": str(len(payload)),
#             "X-Job-Id": job_id,
#             "X-Token-Id": str(job.get("token_id") or ""),
#         },
#     )


from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from typing import Optional
import binascii
import json
import os

from app.services.ble_sender import (
    create_job,
    get_job,
    update_job,
    get_pending_jobs,
    get_next_job,
)
from app.services.database import get_connection

router = APIRouter(prefix="/api/ble", tags=["ble"])


class SendHexRequest(BaseModel):
    token_id: str
    hex_data: Optional[str] = None
    product_id: Optional[int] = None
    display_size: Optional[str] = "3.52"


class ConnectStatusRequest(BaseModel):
    job_id: str
    status: str  # "connected" or "failed"
    message: Optional[str] = None
    # True (default) = old firmware: payload inside the JSON reply as one char per byte.
    # New firmware sends include_hex=false and downloads raw bytes from /job-data instead.
    include_hex: bool = True


class SendResultRequest(BaseModel):
    job_id: str
    status: str  # "success" or "failed"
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
        print("[BLE] DB skip: no product_id/token_id", flush=True)
        return

    try:
        conn = get_connection()
        try:
            cur = conn.cursor()
            if product_id is not None:
                cur.execute(
                    "UPDATE products SET send_status=%s WHERE Id=%s",
                    (status, int(product_id)),
                )
                key = f"Id={product_id}"
            else:
                cur.execute(
                    "UPDATE products SET send_status=%s WHERE displayId=%s",
                    (status, str(token_id).strip()),
                )
                key = f"displayId={token_id}"
            conn.commit()
            print(
                f"[BLE] MySQL update → {status} | {key} | rows={cur.rowcount}",
                flush=True,
            )
            cur.close()
        finally:
            conn.close()
    except Exception as e:
        print(f"[BLE] MySQL update failed: {e}", flush=True)


def _to_hex_string(data: bytes) -> str:
    """ESP streams hex digits from JSON and converts to binary."""
    return binascii.hexlify(data).decode("ascii")


def _payload_to_bytes(hex_data: str) -> bytes:
    """
    Frontend may send:
    - start#...#end as ASCII text
    - pure hex string
    """
    data = (hex_data or "").strip()
    if not data:
        return b""

    if data.startswith("start#") and data.endswith("#end"):
        return data.encode("latin-1", errors="ignore")

    cleaned = (
        data.replace(" ", "")
        .replace("\n", "")
        .replace("\r", "")
        .replace("\t", "")
    )
    try:
        return bytes.fromhex(cleaned)
    except Exception:
        # fallback: treat as raw text payload
        return data.encode("latin-1", errors="ignore")


# ====================== FRONTEND ======================

@router.post("/send-hex")
def send_hex(req: SendHexRequest):  # sync def -> runs in threadpool; 3.68 dithering is CPU-heavy (~6s)
    if not req.token_id or not str(req.token_id).strip():
        return {"success": False, "error": "token_id required"}

    token_id = req.token_id.strip()
    display_size = (req.display_size or "3.52").strip()

    # ---- build binary payload ----
    if display_size == "3.68":
        try:
            from app.services.image_hex_6color import generate_6color_demo_hex

            raw = generate_6color_demo_hex("DEMO")
            # generate_6color_demo_hex currently returns latin-1 string of bytes
            if isinstance(raw, str):
                payload = raw.encode("latin-1", errors="ignore")
            else:
                payload = bytes(raw)
            print(f"[BLE] 3.68 payload bytes={len(payload)}", flush=True)
        except Exception as e:
            print(f"[BLE] 3.68 generate failed: {e}", flush=True)
            return {"success": False, "error": f"3.68 generate failed: {e}"}
    else:
        if not req.hex_data or not str(req.hex_data).strip():
            return {"success": False, "error": "hex_data required for this display size"}
        payload = _payload_to_bytes(req.hex_data)
        if not payload:
            return {"success": False, "error": "empty payload"}

    # Store HEX STRING for ESP JSON streaming decoder
    hex_str = _to_hex_string(payload)

    job_id = create_job(
        token_id=token_id,
        hex_data=hex_str,          # hex digits, not raw binary text
        product_id=req.product_id,
    )

    # also keep raw length in job if update_job supports extra fields
    try:
        update_job(
            job_id,
            stage="pending_scan",
            percent=5,
            message=f"Queued ({len(payload)} bytes)",
        )
    except Exception:
        pass

    update_send_status(
        status="pending",
        product_id=req.product_id,
        token_id=token_id,
    )

    print(
        f"[BLE] Job created → {job_id} | token={token_id} | size={display_size} | payload={len(payload)} | hex_chars={len(hex_str)}",
        flush=True,
    )

    return {
        "success": True,
        "job_id": job_id,
        "token_id": token_id,
        "display_size": display_size,
        "bytes": len(payload),
        "message": "Job created. Waiting for ESP...",
        "send_status": "pending",
    }


@router.get("/status/{job_id}")
def ble_status(job_id: str):
    job = get_job(job_id)
    if not job:
        return {"success": False, "error": "Job not found"}

    # do not dump huge hex into status UI
    data = dict(job)
    hex_data = data.get("hex_data") or ""
    data["hex_len"] = len(hex_data)
    data["hex_data"] = None
    return {"success": True, "data": data}


# ====================== ESP ======================

@router.get("/next-job")
def next_job():
    job = get_next_job()
    if not job:
        return {"success": True, "job": None}

    # only small fields for poll
    return {
        "success": True,
        "job": {
            "job_id": job.get("job_id"),
            "token_id": job.get("token_id"),
            "action": "scan_connect",
            "stage": job.get("stage"),
        },
    }


@router.get("/jobs")
def list_pending_jobs():
    return {"success": True, "jobs": get_pending_jobs()}


@router.post("/connect-status")
async def connect_status(req: ConnectStatusRequest):
    job = get_job(req.job_id)
    if not job:
        return {"success": False, "error": "Job not found"}

    if req.status == "connected":
        update_job(
            req.job_id,
            stage="connected",
            percent=50,
            message="Connected by ESP",
        )

        hex_data = job.get("hex_data") or ""
        # hex_data is already ASCII hex digits for ESP streamer
        print(
            f"[BLE] connect-status connected job={req.job_id} hex_chars={len(hex_data)}",
            flush=True,
        )

        resp = {
            "success": True,
            "action": "send_data",
            "job_id": req.job_id,
            "token_id": job.get("token_id"),
            "bytes": len(hex_data) // 2,
            "data_url": f"/api/ble/job-data/{req.job_id}",
        }
        if not req.include_hex:
            return resp

        # Old firmware decodes the JSON string char-by-char: ONE CHAR = ONE BYTE
        # (423,946 chars for 3.68"), with \uXXXX / \" / \\ escapes understood.
        # ensure_ascii=True makes bytes >= 0x80 come out as \u00XX (plain ASCII on the
        # wire); compact separators keep the key exactly  "hex_data":"
        try:
            raw = bytes.fromhex(hex_data)
        except Exception:
            raw = hex_data.encode("latin-1", errors="ignore")
        resp["hex_data"] = raw.decode("latin-1")
        return Response(
            content=json.dumps(resp, ensure_ascii=True, separators=(",", ":")),
            media_type="application/json",
        )

    # failed / not found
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
        token_id=job.get("token_id"),
    )
    return {"success": True, "action": "none"}


@router.post("/send-result")
async def send_result(req: SendResultRequest):
    job = get_job(req.job_id)
    if not job:
        return {"success": False, "error": "Job not found"}

    if req.status == "success":
        update_job(
            req.job_id,
            stage="done",
            percent=100,
            message="Sent successfully",
            success=True,
        )
        update_send_status(
            status="success",
            product_id=job.get("product_id"),
            token_id=job.get("token_id"),
        )
    else:
        update_job(
            req.job_id,
            stage="failed",
            percent=100,
            message=req.message or "Send failed",
            success=False,
        )
        update_send_status(
            status="failed",
            product_id=job.get("product_id"),
            token_id=job.get("token_id"),
        )

    return {"success": True}


# Optional: raw binary download (better long-term than JSON)
@router.get("/job-data/{job_id}")
def job_data(job_id: str):
    job = get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    hex_data = job.get("hex_data") or ""
    if not hex_data:
        raise HTTPException(status_code=404, detail="No payload")

    try:
        payload = bytes.fromhex(hex_data)
    except Exception:
        payload = str(hex_data).encode("latin-1", errors="ignore")

    return Response(
        content=payload,
        media_type="application/octet-stream",
        headers={
            "Content-Length": str(len(payload)),
            "X-Job-Id": job_id,
            "X-Token-Id": str(job.get("token_id") or ""),
        },
    )