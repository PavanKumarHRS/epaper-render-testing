# # from fastapi import APIRouter
# # from pydantic import BaseModel
# # from typing import Optional
# # import os
# # import sqlite3
# #
# # from app.services.ble_sender import (
# #     create_job,
# #     get_job,
# #     update_job,
# #     get_pending_jobs,
# #     get_next_job,
# # )
# #
# # router = APIRouter(prefix="/api/ble", tags=["ble"])
# #
# # BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
# # DB_PATH = os.path.join(BASE_DIR, "data", "threecolor.db")
# #
# #
# # class SendHexRequest(BaseModel):
# #     token_id: str
# #     hex_data: str
# #     product_id: Optional[int] = None
# #
# #
# # class ConnectStatusRequest(BaseModel):
# #     job_id: str
# #     status: str                    # "connected" or "failed"
# #     message: Optional[str] = None
# #
# #
# # class SendResultRequest(BaseModel):
# #     job_id: str
# #     status: str                    # "success" or "failed"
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
# #         return
# #
# #     try:
# #         conn = sqlite3.connect(DB_PATH, timeout=10.0)
# #         try:
# #             if product_id is not None:
# #                 cur = conn.execute(
# #                     "UPDATE products SET send_status=? WHERE Id=?",
# #                     (status, product_id),
# #                 )
# #             else:
# #                 cur = conn.execute(
# #                     "UPDATE products SET send_status=? WHERE displayId=?",
# #                     (status, token_id),
# #                 )
# #             conn.commit()
# #         finally:
# #             conn.close()
# #     except Exception as e:
# #         print(f"[BLE] DB update failed: {e}", flush=True)
# #
# #
# # # ====================== FRONTEND APIs ======================
# #
# # @router.post("/send-hex")
# # async def send_hex(req: SendHexRequest):
# #     """Frontend calls this. We only create a job. ESP will do the real work."""
# #     if not req.token_id or not str(req.token_id).strip():
# #         return {"success": False, "error": "token_id required"}
# #
# #     if not req.hex_data or not str(req.hex_data).strip():
# #         return {"success": False, "error": "hex_data required"}
# #
# #     token_id = req.token_id.strip()
# #     hex_str = req.hex_data.strip()
# #
# #     job_id = create_job(token_id=token_id, hex_data=hex_str, product_id=req.product_id)
# #
# #     update_send_status(status="pending", product_id=req.product_id, token_id=token_id)
# #
# #     print(f"[BLE] Job created → {job_id} | token={token_id}", flush=True)
# #
# #     return {
# #         "success": True,
# #         "job_id": job_id,
# #         "token_id": token_id,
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
# #     return {"success": True, "data": job}
# #
# #
# # # ====================== ESP APIs ======================
# #
# # @router.get("/next-job")
# # def next_job():
# #     """ESP calls this to get next device to scan"""
# #     job = get_next_job()
# #     if not job:
# #         return {"success": True, "job": None}
# #     return {"success": True, "job": job}
# #
# #
# # @router.get("/jobs")
# # def list_pending_jobs():
# #     """ESP can also get all pending jobs"""
# #     return {"success": True, "jobs": get_pending_jobs()}
# #
# #
# # @router.post("/connect-status")
# # async def connect_status(req: ConnectStatusRequest):
# #     """ESP reports connection result"""
# #     job = get_job(req.job_id)
# #     if not job:
# #         return {"success": False, "error": "Job not found"}
# #
# #     if req.status == "connected":
# #         update_job(req.job_id, stage="connected", percent=50, message="Connected by ESP")
# #         # Return hex data so ESP can send it
# #         return {
# #             "success": True,
# #             "action": "send_data",
# #             "job_id": req.job_id,
# #             "token_id": job["token_id"],
# #             "hex_data": job["hex_data"],
# #         }
# #     else:
# #         update_job(req.job_id, stage="failed", percent=100, message=req.message or "Connect failed", success=False)
# #         update_send_status(status="failed", product_id=job.get("product_id"), token_id=job["token_id"])
# #         return {"success": True, "action": "none"}
# #
# #
# # @router.post("/send-result")
# # async def send_result(req: SendResultRequest):
# #     """ESP reports final send result"""
# #     job = get_job(req.job_id)
# #     if not job:
# #         return {"success": False, "error": "Job not found"}
# #
# #     if req.status == "success":
# #         update_job(req.job_id, stage="done", percent=100, message="Sent successfully", success=True)
# #         update_send_status(status="success", product_id=job.get("product_id"), token_id=job["token_id"])
# #     else:
# #         update_job(req.job_id, stage="failed", percent=100, message=req.message or "Send failed", success=False)
# #         update_send_status(status="failed", product_id=job.get("product_id"), token_id=job["token_id"])
# #
# #     return {"success": True}
#
#
#
# # from fastapi import APIRouter
# # from pydantic import BaseModel
# # from typing import Optional
# # import os
# # import sqlite3
# #
# # from app.services.ble_sender import (
# #     create_job,
# #     get_job,
# #     update_job,
# #     get_pending_jobs,
# #     get_next_job,
# # )
# #
# # router = APIRouter(prefix="/api/ble", tags=["ble"])
# #
# # BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
# # DB_PATH = os.path.join(BASE_DIR, "data", "threecolor.db")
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
# #     status: str                    # "connected" or "failed"
# #     message: Optional[str] = None
# #
# #
# # class SendResultRequest(BaseModel):
# #     job_id: str
# #     status: str                    # "success" or "failed"
# #     message: Optional[str] = None
# #
# # from app.services.database import get_connection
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
# #
# #             conn.commit()
# #             print(
# #                 f"[BLE] MySQL update → {status} | {key} | rows={cur.rowcount}",
# #                 flush=True,
# #             )
# #             if cur.rowcount == 0:
# #                 print(f"[BLE] MySQL WARNING: no row updated for {key}", flush=True)
# #             cur.close()
# #         finally:
# #             conn.close()
# #     except Exception as e:
# #         print(f"[BLE] MySQL update failed: {e}", flush=True)
# #
# #
# # # ====================== FRONTEND APIs ======================
# #
# # @router.post("/send-hex")
# # async def send_hex(req: SendHexRequest):
# #     """
# #     Frontend calls this.
# #     - 3.52 / 2.9  → frontend sends hex_data
# #     - 3.68        → backend generates same demo 6-color hex
# #     """
# #     if not req.token_id or not str(req.token_id).strip():
# #         return {"success": False, "error": "token_id required"}
# #
# #     token_id = req.token_id.strip()
# #     display_size = (req.display_size or "3.52").strip()
# #
# #     # ===== 3.68 → Backend generates one common demo hex =====
# #     if display_size == "3.68":
# #         try:
# #             from app.services.image_hex_6color import generate_6color_demo_hex
# #             hex_str = generate_6color_demo_hex("DEMO")
# #             print(f"[BLE] 3.68 demo hex generated | bytes={len(hex_str)}", flush=True)
# #         except Exception as e:
# #             print(f"[BLE] 3.68 hex generate failed: {e}", flush=True)
# #             return {"success": False, "error": f"3.68 hex generate failed: {e}"}
# #     else:
# #         # Old flow
# #         if not req.hex_data or not str(req.hex_data).strip():
# #             return {"success": False, "error": "hex_data required for this display size"}
# #         hex_str = req.hex_data.strip()
# #
# #     job_id = create_job(
# #         token_id=token_id,
# #         hex_data=hex_str,
# #         product_id=req.product_id,
# #     )
# #
# #     update_send_status(
# #         status="pending",
# #         product_id=req.product_id,
# #         token_id=token_id,
# #     )
# #
# #     print(
# #         f"[BLE] Job created → {job_id} | token={token_id} | size={display_size}",
# #         flush=True,
# #     )
# #
# #     return {
# #         "success": True,
# #         "job_id": job_id,
# #         "token_id": token_id,
# #         "display_size": display_size,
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
# #     return {"success": True, "data": job}
# #
# #
# # # ====================== ESP APIs ======================
# #
# # @router.get("/next-job")
# # def next_job():
# #     """ESP calls this to get next device to scan"""
# #     job = get_next_job()
# #     if not job:
# #         return {"success": True, "job": None}
# #     return {"success": True, "job": job}
# #
# #
# # @router.get("/jobs")
# # def list_pending_jobs():
# #     """ESP can also get all pending jobs"""
# #     return {"success": True, "jobs": get_pending_jobs()}
# #
# #
# # @router.post("/connect-status")
# # async def connect_status(req: ConnectStatusRequest):
# #     """ESP reports connection result"""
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
# #         return {
# #             "success": True,
# #             "action": "send_data",
# #             "job_id": req.job_id,
# #             "token_id": job["token_id"],
# #             "hex_data": job.get("hex_data") or "",
# #         }
# #     else:
# #         update_job(
# #             req.job_id,
# #             stage="failed",
# #             percent=100,
# #             message=req.message or "Connect failed",
# #             success=False,
# #         )
# #         update_send_status(
# #             status="failed",
# #             product_id=job.get("product_id"),
# #             token_id=job["token_id"],
# #         )
# #         return {"success": True, "action": "none"}
# #
# #
# # @router.post("/send-result")
# # async def send_result(req: SendResultRequest):
# #     """ESP reports final send result"""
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
# #             token_id=job["token_id"],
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
# #             token_id=job["token_id"],
# #         )
# #
# #     return {"success": True}
#
# from fastapi import APIRouter, Query
# from pydantic import BaseModel
# from typing import Optional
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
# BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
# DB_PATH = os.path.join(BASE_DIR, "data", "threecolor.db")
#
#
# class SendHexRequest(BaseModel):
#     token_id: str
#     hex_data: Optional[str] = None
#     product_id: Optional[int] = None
#     display_size: Optional[str] = "3.52"
#     esp_id: str  # required — which ESP handles this job
#
#
# class ConnectStatusRequest(BaseModel):
#     job_id: str
#     status: str  # "connected" or "failed"
#     message: Optional[str] = None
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
#
#             conn.commit()
#             print(
#                 f"[BLE] MySQL update → {status} | {key} | rows={cur.rowcount}",
#                 flush=True,
#             )
#             if cur.rowcount == 0:
#                 print(f"[BLE] MySQL WARNING: no row updated for {key}", flush=True)
#             cur.close()
#         finally:
#             conn.close()
#     except Exception as e:
#         print(f"[BLE] MySQL update failed: {e}", flush=True)
#
#
# # ====================== FRONTEND APIs ======================
#
# @router.post("/send-hex")
# async def send_hex(req: SendHexRequest):
#     """
#     Frontend calls this.
#     - 3.52 / 2.9  → frontend sends hex_data
#     - 3.68        → backend generates same demo 6-color hex
#     - esp_id      → which ESP should process this job
#     """
#     if not req.token_id or not str(req.token_id).strip():
#         return {"success": False, "error": "token_id required"}
#
#     esp_id = (req.esp_id or "").strip()
#     if not esp_id:
#         return {"success": False, "error": "esp_id required"}
#
#     token_id = req.token_id.strip()
#     display_size = (req.display_size or "3.52").strip()
#
#     # ===== 3.68 → Backend generates one common demo hex =====
#     if display_size == "3.68":
#         try:
#             from app.services.image_hex_6color import generate_6color_demo_hex
#             hex_str = generate_6color_demo_hex("DEMO")
#             print(f"[BLE] 3.68 demo hex generated | bytes={len(hex_str)}", flush=True)
#         except Exception as e:
#             print(f"[BLE] 3.68 hex generate failed: {e}", flush=True)
#             return {"success": False, "error": f"3.68 hex generate failed: {e}"}
#     else:
#         if not req.hex_data or not str(req.hex_data).strip():
#             return {"success": False, "error": "hex_data required for this display size"}
#         hex_str = req.hex_data.strip()
#
#     job_id = create_job(
#         token_id=token_id,
#         hex_data=hex_str,
#         product_id=req.product_id,
#         esp_id=esp_id,
#     )
#
#     update_send_status(
#         status="pending",
#         product_id=req.product_id,
#         token_id=token_id,
#     )
#
#     print(
#         f"[BLE] Job created → {job_id} | token={token_id} | esp={esp_id} | size={display_size}",
#         flush=True,
#     )
#
#     return {
#         "success": True,
#         "job_id": job_id,
#         "token_id": token_id,
#         "esp_id": esp_id,
#         "display_size": display_size,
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
#     # avoid returning huge hex_data in status poll
#     data = {k: v for k, v in job.items() if k != "hex_data"}
#     return {"success": True, "data": data}
#
#
# # ====================== ESP APIs ======================
#
# @router.get("/next-job")
# def next_job(esp_id: Optional[str] = Query(default=None)):
#     """
#     ESP must call:
#     GET /api/ble/next-job?esp_id=TAJ_ESP1
#     """
#     if not esp_id or not str(esp_id).strip():
#         return {"success": False, "error": "esp_id required", "job": None}
#
#     job = get_next_job(esp_id=esp_id.strip())
#     if not job:
#         return {"success": True, "job": None}
#     return {"success": True, "job": job}
#
#
# @router.get("/jobs")
# def list_pending_jobs(esp_id: Optional[str] = Query(default=None)):
#     """ESP can get pending jobs filtered by esp_id"""
#     return {"success": True, "jobs": get_pending_jobs(esp_id=esp_id)}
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
#         update_job(
#             req.job_id,
#             stage="connected",
#             percent=50,
#             message="Connected by ESP",
#         )
#         return {
#             "success": True,
#             "action": "send_data",
#             "job_id": req.job_id,
#             "token_id": job["token_id"],
#             "esp_id": job.get("esp_id") or "",
#             "hex_data": job.get("hex_data") or "",
#         }
#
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
#         token_id=job["token_id"],
#     )
#     return {"success": True, "action": "none"}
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
#             token_id=job["token_id"],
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
#             token_id=job["token_id"],
#         )
#
#     return {"success": True}


#last old
# from fastapi import APIRouter, Query
# from pydantic import BaseModel
# from typing import Optional
# import os
#
# from app.services.ble_sender import (
#     create_job,
#     get_job,
#     update_job,
#     get_pending_jobs,
#     get_next_job,
# )
# from app.services.database import (
#     get_connection,
#     get_esp_id_by_user_id,
#     get_esp_devices_by_user_id,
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
#     hex_data: Optional[str] = None
#     product_id: Optional[int] = None
#     display_size: Optional[str] = "3.52"
#     esp_id: Optional[str] = None      # optional if user_id given
#     user_id: Optional[int] = None     # used to resolve esp_id from DB
#
#
# class ConnectStatusRequest(BaseModel):
#     job_id: str
#     status: str  # "connected" or "failed"
#     message: Optional[str] = None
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
#
#             conn.commit()
#             print(
#                 f"[BLE] MySQL update → {status} | {key} | rows={cur.rowcount}",
#                 flush=True,
#             )
#             if cur.rowcount == 0:
#                 print(f"[BLE] MySQL WARNING: no row updated for {key}", flush=True)
#             cur.close()
#         finally:
#             conn.close()
#     except Exception as e:
#         print(f"[BLE] MySQL update failed: {e}", flush=True)
#
#
# def resolve_esp_id(esp_id: Optional[str], user_id: Optional[int]) -> Optional[str]:
#     """
#     1) use esp_id if provided
#     2) else look up from esp_devices by user_id
#     """
#     esp_id = (esp_id or "").strip()
#     if esp_id:
#         return esp_id
#
#     if user_id is None:
#         return None
#
#     found = get_esp_id_by_user_id(int(user_id))
#     return (found or "").strip() or None
#
#
# # ====================== FRONTEND APIs ======================
#
# @router.post("/send-hex")
# async def send_hex(req: SendHexRequest):
#     """
#     Frontend calls this.
#     - 3.52 / 2.9  → frontend sends hex_data
#     - 3.68        → backend generates same demo 6-color hex
#     - esp_id      → direct, or resolved from user_id via esp_devices table
#     """
#     if not req.token_id or not str(req.token_id).strip():
#         return {"success": False, "error": "token_id required"}
#
#     esp_id = resolve_esp_id(req.esp_id, req.user_id)
#     if not esp_id:
#         return {
#             "success": False,
#             "error": "esp_id required (or user_id with esp_devices row)",
#         }
#
#     token_id = req.token_id.strip()
#     display_size = (req.display_size or "3.52").strip()
#
#     # ===== 3.68 → Backend generates one common demo hex =====
#     if display_size == "3.68":
#         try:
#             from app.services.image_hex_6color import generate_6color_demo_hex
#
#             hex_str = generate_6color_demo_hex("DEMO")
#             print(f"[BLE] 3.68 demo hex generated | bytes={len(hex_str)}", flush=True)
#         except Exception as e:
#             print(f"[BLE] 3.68 hex generate failed: {e}", flush=True)
#             return {"success": False, "error": f"3.68 hex generate failed: {e}"}
#     else:
#         if not req.hex_data or not str(req.hex_data).strip():
#             return {"success": False, "error": "hex_data required for this display size"}
#         hex_str = req.hex_data.strip()
#
#     job_id = create_job(
#         token_id=token_id,
#         hex_data=hex_str,
#         product_id=req.product_id,
#         esp_id=esp_id,
#     )
#
#     update_send_status(
#         status="pending",
#         product_id=req.product_id,
#         token_id=token_id,
#     )
#
#     print(
#         f"[BLE] Job created → {job_id} | token={token_id} | esp={esp_id} | size={display_size}",
#         flush=True,
#     )
#
#     return {
#         "success": True,
#         "job_id": job_id,
#         "token_id": token_id,
#         "esp_id": esp_id,
#         "display_size": display_size,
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
#     # avoid returning huge hex_data in status poll
#     data = {k: v for k, v in job.items() if k != "hex_data"}
#     return {"success": True, "data": data}
#
#
# @router.get("/esp-devices")
# def list_esp_devices(user_id: int = Query(...)):
#     """List active ESP gateways for a user"""
#     rows = get_esp_devices_by_user_id(int(user_id))
#     return {"success": True, "data": rows}
#
#
# # ====================== ESP APIs ======================
#
# @router.get("/next-job")
# def next_job(esp_id: Optional[str] = Query(default=None)):
#     """
#     ESP must call:
#     GET /api/ble/next-job?esp_id=TAJ_ESP1
#     """
#     if not esp_id or not str(esp_id).strip():
#         return {"success": False, "error": "esp_id required", "job": None}
#
#     job = get_next_job(esp_id=esp_id.strip())
#     if not job:
#         return {"success": True, "job": None}
#     return {"success": True, "job": job}
#
#
# @router.get("/jobs")
# def list_pending_jobs(esp_id: Optional[str] = Query(default=None)):
#     """ESP can get pending jobs filtered by esp_id"""
#     return {"success": True, "jobs": get_pending_jobs(esp_id=esp_id)}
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
#         update_job(
#             req.job_id,
#             stage="connected",
#             percent=50,
#             message="Connected by ESP",
#         )
#         return {
#             "success": True,
#             "action": "send_data",
#             "job_id": req.job_id,
#             "token_id": job["token_id"],
#             "esp_id": job.get("esp_id") or "",
#             "hex_data": job.get("hex_data") or "",
#         }
#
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
#         token_id=job["token_id"],
#     )
#     return {"success": True, "action": "none"}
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
#             token_id=job["token_id"],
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
#             token_id=job["token_id"],
#         )
#
#     return {"success": True}


from fastapi import APIRouter, Query
from pydantic import BaseModel
from typing import Optional
import os

from app.services.ble_sender import (
    create_job,
    get_job,
    update_job,
    get_pending_jobs,
    get_next_job,
)
from app.services.database import (
    get_connection,
    get_esp_id_by_user_id,
    get_esp_devices_by_user_id,
)

router = APIRouter(prefix="/api/ble", tags=["ble"])

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "threecolor.db")


class SendHexRequest(BaseModel):
    token_id: str
    hex_data: Optional[str] = None
    product_id: Optional[int] = None
    display_size: Optional[str] = "3.52"
    esp_id: Optional[str] = None
    user_id: Optional[int] = None


class ConnectStatusRequest(BaseModel):
    job_id: str
    status: str  # "connected" or "failed"
    message: Optional[str] = None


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
            if cur.rowcount == 0:
                print(f"[BLE] MySQL WARNING: no row updated for {key}", flush=True)
            cur.close()
        finally:
            conn.close()
    except Exception as e:
        print(f"[BLE] MySQL update failed: {e}", flush=True)


def resolve_esp_id(esp_id: Optional[str], user_id: Optional[int]) -> Optional[str]:
    """1) use esp_id if provided  2) else lookup from esp_devices by user_id"""
    esp_id = (esp_id or "").strip()
    if esp_id:
        return esp_id

    if user_id is None:
        return None

    found = get_esp_id_by_user_id(int(user_id))
    return (found or "").strip() or None


# ====================== FRONTEND APIs ======================

@router.post("/send-hex")
async def send_hex(req: SendHexRequest):
    """
    Frontend generates hex for ALL sizes (3.52 / 2.9 / 3.68).
    Backend only creates job + routes by esp_id.
    """
    if not req.token_id or not str(req.token_id).strip():
        return {"success": False, "error": "token_id required"}

    hex_str = (req.hex_data or "").strip()
    if not hex_str:
        return {"success": False, "error": "hex_data required"}

    if not hex_str.startswith("start#") or not hex_str.endswith("#end"):
        return {"success": False, "error": "hex_data must start with start# and end with #end"}

    esp_id = resolve_esp_id(req.esp_id, req.user_id)
    if not esp_id:
        return {
            "success": False,
            "error": "esp_id required (or user_id with esp_devices row)",
        }

    token_id = req.token_id.strip()
    display_size = (req.display_size or "3.52").strip()

    # Optional size checks (soft — log only)
    hex_len = len(hex_str)
    if display_size == "3.52" and hex_len != 43212:
        print(f"[BLE] WARN 3.52 hex length={hex_len} expected 43212", flush=True)
    if display_size == "3.68" and hex_len != 423946:
        print(f"[BLE] WARN 3.68 hex length={hex_len} expected 423946", flush=True)

    job_id = create_job(
        token_id=token_id,
        hex_data=hex_str,
        product_id=req.product_id,
        esp_id=esp_id,
    )

    update_send_status(
        status="pending",
        product_id=req.product_id,
        token_id=token_id,
    )

    print(
        f"[BLE] Job created → {job_id} | token={token_id} | esp={esp_id} "
        f"| size={display_size} | hex_len={hex_len}",
        flush=True,
    )

    return {
        "success": True,
        "job_id": job_id,
        "token_id": token_id,
        "esp_id": esp_id,
        "display_size": display_size,
        "hex_len": hex_len,
        "message": "Job created. Waiting for ESP...",
        "send_status": "pending",
    }


@router.get("/status/{job_id}")
def ble_status(job_id: str):
    job = get_job(job_id)
    if not job:
        return {"success": False, "error": "Job not found"}

    # Do not return huge hex in status poll
    data = {k: v for k, v in job.items() if k != "hex_data"}
    return {"success": True, "data": data}


@router.get("/esp-devices")
def list_esp_devices(user_id: int = Query(...)):
    rows = get_esp_devices_by_user_id(int(user_id))
    return {"success": True, "data": rows}


# ====================== ESP APIs ======================

@router.get("/next-job")
def next_job(esp_id: Optional[str] = Query(default=None)):
    """
    ESP must call:
    GET /api/ble/next-job?esp_id=TAJ_ESP1
    """
    if not esp_id or not str(esp_id).strip():
        return {"success": False, "error": "esp_id required", "job": None}

    job = get_next_job(esp_id=esp_id.strip())
    if not job:
        return {"success": True, "job": None}
    return {"success": True, "job": job}


@router.get("/jobs")
def list_pending_jobs(esp_id: Optional[str] = Query(default=None)):
    return {"success": True, "jobs": get_pending_jobs(esp_id=esp_id)}


@router.post("/connect-status")
async def connect_status(req: ConnectStatusRequest):
    """ESP reports connection; on connected returns hex_data for BLE send."""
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
        return {
            "success": True,
            "action": "send_data",
            "job_id": req.job_id,
            "token_id": job["token_id"],
            "esp_id": job.get("esp_id") or "",
            "hex_data": job.get("hex_data") or "",
        }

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
            token_id=job["token_id"],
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
            token_id=job["token_id"],
        )

    return {"success": True}