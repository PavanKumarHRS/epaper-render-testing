# #working code
# from fastapi import APIRouter, HTTPException
# from fastapi.responses import Response
# from pydantic import BaseModel
# from typing import Optional
# import binascii
# import json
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
#     # True (default) = old firmware: payload inside the JSON reply as one char per byte.
#     # New firmware sends include_hex=false and downloads raw bytes from /job-data instead.
#     include_hex: bool = True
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
# def send_hex(req: SendHexRequest):  # sync def -> runs in threadpool; 3.68 dithering is CPU-heavy (~6s)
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
#         if not req.include_hex:
#             return resp
#
#         # Old firmware decodes the JSON string char-by-char: ONE CHAR = ONE BYTE
#         # (423,946 chars for 3.68"), with \uXXXX / \" / \\ escapes understood.
#         # ensure_ascii=True makes bytes >= 0x80 come out as \u00XX (plain ASCII on the
#         # wire); compact separators keep the key exactly  "hex_data":"
#         try:
#             raw = bytes.fromhex(hex_data)
#         except Exception:
#             raw = hex_data.encode("latin-1", errors="ignore")
#         resp["hex_data"] = raw.decode("latin-1")
#         return Response(
#             content=json.dumps(resp, ensure_ascii=True, separators=(",", ":")),
#             media_type="application/json",
#         )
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

#2 code for 24 nov
# from fastapi import APIRouter, HTTPException
# from fastapi.responses import Response
# from starlette.concurrency import run_in_threadpool
# from pydantic import BaseModel
# from typing import Optional
# import asyncio
# import binascii
# import json
# import os
# import time
#
# from app.services.ble_sender import (
#     create_job,
#     jobs as _jobs,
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
#     text: Optional[str] = None  # 3.68 only: text to show on the display
#
#
# class StartRequest(BaseModel):
#     token_id: Optional[str] = None
#     device_name: Optional[str] = None   # alias used by some clients
#     product_id: Optional[int] = None
#     display_size: Optional[str] = "3.52"
#
#
# class AttachHexRequest(BaseModel):
#     job_id: str
#     hex_data: Optional[str] = None
#     text: Optional[str] = None          # 3.68 only
#     display_size: Optional[str] = None
#
#
# class ConnectStatusRequest(BaseModel):
#     job_id: str
#     status: str  # "connected" or "failed"
#     message: Optional[str] = None
#     format: Optional[str] = None  # "raw" | "hex" (default: raw for 3.68, hex otherwise)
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
#
# PAYLOAD_368_BYTES = 423946          # 768*552/2 * 2 copies + "start#" + "#end"
# PREPARE_WAIT_SECONDS = 30           # max time connect-status waits for the image
# _bg_tasks = set()                   # keep references so tasks are not garbage collected
#
#
# async def _prepare_368(job_id: str, text: Optional[str]):
#     """Build the 3.68 image AFTER the job exists; ESP scan/connect runs in parallel."""
#     job = get_job(job_id)
#     if not job:
#         return
#     t0 = time.time()
#     try:
#         from app.services.image_hex_6color import (
#             generate_6color_demo_hex,
#             generate_6color_text_hex,
#         )
#         if text and text.strip():
#             raw = await run_in_threadpool(generate_6color_text_hex, text.strip())
#         else:
#             raw = await run_in_threadpool(generate_6color_demo_hex, "DEMO")
#         payload = raw.encode("latin-1", errors="ignore") if isinstance(raw, str) else bytes(raw)
#         job["hex_data"] = _to_hex_string(payload)
#         job["preparing"] = False
#         if job.get("stage") == "pending_scan":
#             job["message"] = f"Queued ({len(payload)} bytes)"
#         print(f"[BLE] 3.68 image ready job={job_id} bytes={len(payload)} in {time.time()-t0:.1f}s", flush=True)
#     except Exception as e:
#         job["prep_error"] = str(e)
#         job["preparing"] = False
#         print(f"[BLE] 3.68 generate failed job={job_id}: {e}", flush=True)
#         update_job(job_id, stage="failed", percent=100, message=f"Image build failed: {e}", success=False)
#         update_send_status(status="failed", product_id=job.get("product_id"), token_id=job.get("token_id"))
#
#
# def _wait_until_prepared(job, seconds=PREPARE_WAIT_SECONDS):
#     """Blocking wait (use only inside a thread)."""
#     end = time.time() + seconds
#     while job.get("preparing") and time.time() < end:
#         time.sleep(0.2)
#     return not job.get("preparing") and not job.get("prep_error")
#
#
# @router.post("/send-hex")
# async def send_hex(req: SendHexRequest):
#     if not req.token_id or not str(req.token_id).strip():
#         return {"success": False, "error": "token_id required"}
#
#     token_id = req.token_id.strip()
#     display_size = (req.display_size or "3.52").strip()
#
#     # ---- 3.68: create the job FIRST, build the image in the background ----
#     if display_size == "3.68":
#         job_id = create_job(token_id=token_id, hex_data="", product_id=req.product_id)
#         _jobs[job_id]["display_size"] = display_size
#         _jobs[job_id]["preparing"] = True
#         update_job(job_id, stage="pending_scan", percent=5, message="Preparing image...")
#         update_send_status(status="pending", product_id=req.product_id, token_id=token_id)
#
#         task = asyncio.create_task(_prepare_368(job_id, req.text))
#         _bg_tasks.add(task)
#         task.add_done_callback(_bg_tasks.discard)
#
#         print(f"[BLE] Job created (3.68, image building in background) → {job_id} | token={token_id}", flush=True)
#         return {
#             "success": True,
#             "job_id": job_id,
#             "token_id": token_id,
#             "display_size": display_size,
#             "bytes": PAYLOAD_368_BYTES,
#             "message": "Job created. Preparing image, waiting for ESP...",
#             "send_status": "pending",
#         }
#
#     # ---- other sizes: payload comes from the request ----
#     if not req.hex_data or not str(req.hex_data).strip():
#         return {"success": False, "error": "hex_data required for this display size"}
#     payload = _payload_to_bytes(req.hex_data)
#     if not payload:
#         return {"success": False, "error": "empty payload"}
#
#     # Store HEX STRING for ESP JSON streaming decoder
#     hex_str = _to_hex_string(payload)
#
#     job_id = create_job(
#         token_id=token_id,
#         hex_data=hex_str,          # hex digits, not raw binary text
#         product_id=req.product_id,
#     )
#     _jobs[job_id]["display_size"] = display_size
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
#         return Response(
#             content=json.dumps({"success": False, "error": "Job not found"}),
#             media_type="application/json",
#             status_code=404,
#         )
#
#     if req.status == "connected":
#         update_job(
#             req.job_id,
#             stage="connected",
#             percent=50,
#             message="Connected by ESP",
#         )
#
#         # 3.68: the image may still be building. Hold the reply until it is ready.
#         # (The ESP firmware has a 35 s read timeout and does not retry.)
#         if job.get("preparing"):
#             update_job(req.job_id, stage="connected", percent=50, message="Connected, waiting for image...")
#             ok = await run_in_threadpool(_wait_until_prepared, job)
#             if not ok:
#                 msg = job.get("prep_error") or "image not ready in time"
#                 update_job(req.job_id, stage="failed", percent=100, message=f"Image build failed: {msg}", success=False)
#                 update_send_status(status="failed", product_id=job.get("product_id"), token_id=job.get("token_id"))
#                 # non-200 makes the ESP stop immediately and report failure
#                 return Response(
#                     content=json.dumps({"success": False, "action": "none", "error": msg}),
#                     media_type="application/json",
#                     status_code=503,
#                 )
#             update_job(req.job_id, stage="connected", percent=50, message="Connected by ESP")
#         elif job.get("prep_error"):
#             return Response(
#                 content=json.dumps({"success": False, "action": "none", "error": job["prep_error"]}),
#                 media_type="application/json",
#                 status_code=503,
#             )
#
#         hex_data = job.get("hex_data") or ""
#         # hex_data is already ASCII hex digits for ESP streamer
#         print(
#             f"[BLE] connect-status connected job={req.job_id} hex_chars={len(hex_data)}",
#             flush=True,
#         )
#
#         fmt = (req.format or ("raw" if job.get("display_size") == "3.68" else "hex")).lower()
#         body = {
#             "success": True,
#             "action": "send_data",
#             "job_id": req.job_id,
#             "token_id": job.get("token_id"),
#         }
#         if fmt == "raw" and hex_data:
#             # ESP (3.98"/3.68") decodes a JSON string with \uXXXX escapes into raw bytes
#             body["hex_data"] = bytes.fromhex(hex_data).decode("latin-1")
#         else:
#             body["hex_data"] = hex_data  # ASCII hex digits (2 chars per byte)
#         # compact + ASCII-only JSON so every byte arrives as a plain char or \u00XX
#         return Response(
#             content=json.dumps(body, ensure_ascii=True, separators=(",", ":")),
#             media_type="application/json",
#         )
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
#     if job.get("preparing"):
#         _wait_until_prepared(job)          # runs in the threadpool (sync endpoint)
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
#
#
# # ====================== TWO-STEP FLOW (start -> attach-hex -> job-hex) ======================
#
# def _build_payload(display_size: str, hex_data: Optional[str], text: Optional[str]):
#     """Return (payload_bytes, error_message)."""
#     if display_size == "3.68":
#         from app.services.image_hex_6color import (
#             generate_6color_demo_hex,
#             generate_6color_text_hex,
#         )
#         raw = (
#             generate_6color_text_hex(text.strip())
#             if text and text.strip()
#             else generate_6color_demo_hex("DEMO")
#         )
#         return (raw.encode("latin-1", errors="ignore") if isinstance(raw, str) else bytes(raw)), None
#     if not hex_data or not str(hex_data).strip():
#         return None, "hex_data required for this display size"
#     payload = _payload_to_bytes(hex_data)
#     return (payload, None) if payload else (None, "empty payload")
#
#
# @router.post("/start")
# async def start_job(req: StartRequest):
#     """Frontend starts a job with only the device name. Hex is attached later."""
#     token_id = (req.token_id or req.device_name or "").strip()
#     if not token_id:
#         return {"success": False, "error": "token_id (device name) required"}
#
#     job_id = create_job(token_id=token_id, hex_data="", product_id=req.product_id)
#     job = get_job(job_id)
#     job["display_size"] = (req.display_size or "3.52").strip()
#     update_job(job_id, stage="pending_scan", percent=5, message="Waiting for ESP to scan")
#     update_send_status(status="pending", product_id=req.product_id, token_id=token_id)
#     print(f"[BLE] start job={job_id} token={token_id}", flush=True)
#     return {
#         "success": True,
#         "job_id": job_id,
#         "token_id": token_id,
#         "message": "Job created. Waiting for ESP...",
#     }
#
#
# @router.post("/attach-hex")
# async def attach_hex(req: AttachHexRequest):
#     """Frontend attaches the image data (usually after the ESP reported connected)."""
#     job = get_job(req.job_id)
#     if not job:
#         return {"success": False, "error": "Job not found"}
#
#     display_size = (req.display_size or job.get("display_size") or "3.52").strip()
#     try:
#         payload, err = await run_in_threadpool(_build_payload, display_size, req.hex_data, req.text)
#     except Exception as e:
#         return {"success": False, "error": f"payload build failed: {e}"}
#     if err:
#         return {"success": False, "error": err}
#
#     job["hex_data"] = _to_hex_string(payload)
#     job["display_size"] = display_size
#     # keep the current stage (do NOT reset to pending_scan, or another poll would re-claim it)
#     job["message"] = f"Hex ready ({len(payload)} bytes)"
#     print(f"[BLE] attach-hex job={req.job_id} bytes={len(payload)}", flush=True)
#     return {
#         "success": True,
#         "job_id": req.job_id,
#         "bytes": len(payload),
#         "hex_chars": len(job["hex_data"]),
#         "message": "Hex attached",
#     }
#
#
# @router.get("/job-hex/{job_id}")
# def job_hex(job_id: str):
#     """ESP fetches the hex. ready=false means the frontend has not attached it yet: poll again."""
#     job = get_job(job_id)
#     if not job:
#         return {"success": False, "ready": False, "error": "Job not found"}
#
#     hex_data = job.get("hex_data") or ""
#     if not hex_data:
#         return {"success": True, "ready": False, "job_id": job_id, "hex_data": ""}
#
#     return {
#         "success": True,
#         "ready": True,
#         "job_id": job_id,
#         "token_id": job.get("token_id"),
#         "hex_data": hex_data,
#         "hex_len": len(hex_data),
#     }

#claud code logo and bg
# from fastapi import APIRouter, HTTPException
# from fastapi.responses import Response
# from starlette.concurrency import run_in_threadpool
# from pydantic import BaseModel
# from typing import Optional
# import asyncio
# import binascii
# import json
# import os
# import time
#
# from app.services.ble_sender import (
#     create_job,
#     jobs as _jobs,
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
#     text: Optional[str] = None  # 3.68 only: text to show on the display
#
#
# class StartRequest(BaseModel):
#     token_id: Optional[str] = None
#     device_name: Optional[str] = None   # alias used by some clients
#     product_id: Optional[int] = None
#     display_size: Optional[str] = "3.52"
#
#
# class AttachHexRequest(BaseModel):
#     job_id: str
#     hex_data: Optional[str] = None
#     text: Optional[str] = None          # 3.68 only
#     display_size: Optional[str] = None
#
#
# class ConnectStatusRequest(BaseModel):
#     job_id: str
#     status: str  # "connected" or "failed"
#     message: Optional[str] = None
#     format: Optional[str] = None  # "raw" | "hex" (default: raw for 3.68, hex otherwise)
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
#
# PAYLOAD_368_BYTES = 423946          # 768*552/2 * 2 copies + "start#" + "#end"
# PREPARE_WAIT_SECONDS = 30           # max time connect-status waits for the image
# _bg_tasks = set()                   # keep references so tasks are not garbage collected
#
#
# async def _prepare_368(job_id: str, text: Optional[str]):
#     """Build the 3.68 image AFTER the job exists; ESP scan/connect runs in parallel."""
#     job = get_job(job_id)
#     if not job:
#         return
#     t0 = time.time()
#     try:
#         from app.services.image_hex_6color import (
#             generate_6color_demo_hex,
#             generate_6color_text_hex,
#         )
#         if text and text.strip():
#             raw = await run_in_threadpool(generate_6color_text_hex, text.strip())
#         else:
#             raw = await run_in_threadpool(generate_6color_demo_hex, "DEMO")
#         payload = raw.encode("latin-1", errors="ignore") if isinstance(raw, str) else bytes(raw)
#         job["hex_data"] = _to_hex_string(payload)
#         job["preparing"] = False
#         if job.get("stage") == "pending_scan":
#             job["message"] = f"Queued ({len(payload)} bytes)"
#         print(f"[BLE] 3.68 image ready job={job_id} bytes={len(payload)} in {time.time()-t0:.1f}s", flush=True)
#     except Exception as e:
#         job["prep_error"] = str(e)
#         job["preparing"] = False
#         print(f"[BLE] 3.68 generate failed job={job_id}: {e}", flush=True)
#         update_job(job_id, stage="failed", percent=100, message=f"Image build failed: {e}", success=False)
#         update_send_status(status="failed", product_id=job.get("product_id"), token_id=job.get("token_id"))
#
#
# def _wait_until_prepared(job, seconds=PREPARE_WAIT_SECONDS):
#     """Blocking wait (use only inside a thread)."""
#     end = time.time() + seconds
#     while job.get("preparing") and time.time() < end:
#         time.sleep(0.2)
#     return not job.get("preparing") and not job.get("prep_error")
#
#
# @router.post("/send-hex")
# async def send_hex(req: SendHexRequest):
#     if not req.token_id or not str(req.token_id).strip():
#         return {"success": False, "error": "token_id required"}
#
#     token_id = req.token_id.strip()
#     display_size = (req.display_size or "3.52").strip()
#
#     # ---- 3.68 without hex_data: create the job FIRST, build the image in the background ----
#     # (when the browser sends hex_data for 3.68 it goes through the normal path below)
#     if display_size == "3.68" and not (req.hex_data and str(req.hex_data).strip()):
#         job_id = create_job(token_id=token_id, hex_data="", product_id=req.product_id)
#         _jobs[job_id]["display_size"] = display_size
#         _jobs[job_id]["preparing"] = True
#         update_job(job_id, stage="pending_scan", percent=5, message="Preparing image...")
#         update_send_status(status="pending", product_id=req.product_id, token_id=token_id)
#
#         task = asyncio.create_task(_prepare_368(job_id, req.text))
#         _bg_tasks.add(task)
#         task.add_done_callback(_bg_tasks.discard)
#
#         print(f"[BLE] Job created (3.68, image building in background) → {job_id} | token={token_id}", flush=True)
#         return {
#             "success": True,
#             "job_id": job_id,
#             "token_id": token_id,
#             "display_size": display_size,
#             "bytes": PAYLOAD_368_BYTES,
#             "message": "Job created. Preparing image, waiting for ESP...",
#             "send_status": "pending",
#         }
#
#     # ---- other sizes: payload comes from the request ----
#     if not req.hex_data or not str(req.hex_data).strip():
#         return {"success": False, "error": "hex_data required for this display size"}
#     payload = _payload_to_bytes(req.hex_data)
#     if not payload:
#         return {"success": False, "error": "empty payload"}
#
#     # Store HEX STRING for ESP JSON streaming decoder
#     hex_str = _to_hex_string(payload)
#
#     job_id = create_job(
#         token_id=token_id,
#         hex_data=hex_str,          # hex digits, not raw binary text
#         product_id=req.product_id,
#     )
#     _jobs[job_id]["display_size"] = display_size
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
#         return Response(
#             content=json.dumps({"success": False, "error": "Job not found"}),
#             media_type="application/json",
#             status_code=404,
#         )
#
#     if req.status == "connected":
#         update_job(
#             req.job_id,
#             stage="connected",
#             percent=50,
#             message="Connected by ESP",
#         )
#
#         # 3.68: the image may still be building. Hold the reply until it is ready.
#         # (The ESP firmware has a 35 s read timeout and does not retry.)
#         if job.get("preparing"):
#             update_job(req.job_id, stage="connected", percent=50, message="Connected, waiting for image...")
#             ok = await run_in_threadpool(_wait_until_prepared, job)
#             if not ok:
#                 msg = job.get("prep_error") or "image not ready in time"
#                 update_job(req.job_id, stage="failed", percent=100, message=f"Image build failed: {msg}", success=False)
#                 update_send_status(status="failed", product_id=job.get("product_id"), token_id=job.get("token_id"))
#                 # non-200 makes the ESP stop immediately and report failure
#                 return Response(
#                     content=json.dumps({"success": False, "action": "none", "error": msg}),
#                     media_type="application/json",
#                     status_code=503,
#                 )
#             update_job(req.job_id, stage="connected", percent=50, message="Connected by ESP")
#         elif job.get("prep_error"):
#             return Response(
#                 content=json.dumps({"success": False, "action": "none", "error": job["prep_error"]}),
#                 media_type="application/json",
#                 status_code=503,
#             )
#
#         hex_data = job.get("hex_data") or ""
#         # hex_data is already ASCII hex digits for ESP streamer
#         print(
#             f"[BLE] connect-status connected job={req.job_id} hex_chars={len(hex_data)}",
#             flush=True,
#         )
#
#         fmt = (req.format or ("raw" if job.get("display_size") == "3.68" else "hex")).lower()
#         body = {
#             "success": True,
#             "action": "send_data",
#             "job_id": req.job_id,
#             "token_id": job.get("token_id"),
#         }
#         if fmt == "raw" and hex_data:
#             # ESP (3.98"/3.68") decodes a JSON string with \uXXXX escapes into raw bytes
#             body["hex_data"] = bytes.fromhex(hex_data).decode("latin-1")
#         else:
#             body["hex_data"] = hex_data  # ASCII hex digits (2 chars per byte)
#         # compact + ASCII-only JSON so every byte arrives as a plain char or \u00XX
#         return Response(
#             content=json.dumps(body, ensure_ascii=True, separators=(",", ":")),
#             media_type="application/json",
#         )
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
#     if job.get("preparing"):
#         _wait_until_prepared(job)          # runs in the threadpool (sync endpoint)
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
#
#
# # ====================== TWO-STEP FLOW (start -> attach-hex -> job-hex) ======================
#
# def _build_payload(display_size: str, hex_data: Optional[str], text: Optional[str]):
#     """Return (payload_bytes, error_message)."""
#     if display_size == "3.68":
#         from app.services.image_hex_6color import (
#             generate_6color_demo_hex,
#             generate_6color_text_hex,
#         )
#         raw = (
#             generate_6color_text_hex(text.strip())
#             if text and text.strip()
#             else generate_6color_demo_hex("DEMO")
#         )
#         return (raw.encode("latin-1", errors="ignore") if isinstance(raw, str) else bytes(raw)), None
#     if not hex_data or not str(hex_data).strip():
#         return None, "hex_data required for this display size"
#     payload = _payload_to_bytes(hex_data)
#     return (payload, None) if payload else (None, "empty payload")
#
#
# @router.post("/start")
# async def start_job(req: StartRequest):
#     """Frontend starts a job with only the device name. Hex is attached later."""
#     token_id = (req.token_id or req.device_name or "").strip()
#     if not token_id:
#         return {"success": False, "error": "token_id (device name) required"}
#
#     job_id = create_job(token_id=token_id, hex_data="", product_id=req.product_id)
#     job = get_job(job_id)
#     job["display_size"] = (req.display_size or "3.52").strip()
#     update_job(job_id, stage="pending_scan", percent=5, message="Waiting for ESP to scan")
#     update_send_status(status="pending", product_id=req.product_id, token_id=token_id)
#     print(f"[BLE] start job={job_id} token={token_id}", flush=True)
#     return {
#         "success": True,
#         "job_id": job_id,
#         "token_id": token_id,
#         "message": "Job created. Waiting for ESP...",
#     }
#
#
# @router.post("/attach-hex")
# async def attach_hex(req: AttachHexRequest):
#     """Frontend attaches the image data (usually after the ESP reported connected)."""
#     job = get_job(req.job_id)
#     if not job:
#         return {"success": False, "error": "Job not found"}
#
#     display_size = (req.display_size or job.get("display_size") or "3.52").strip()
#     try:
#         payload, err = await run_in_threadpool(_build_payload, display_size, req.hex_data, req.text)
#     except Exception as e:
#         return {"success": False, "error": f"payload build failed: {e}"}
#     if err:
#         return {"success": False, "error": err}
#
#     job["hex_data"] = _to_hex_string(payload)
#     job["display_size"] = display_size
#     # keep the current stage (do NOT reset to pending_scan, or another poll would re-claim it)
#     job["message"] = f"Hex ready ({len(payload)} bytes)"
#     print(f"[BLE] attach-hex job={req.job_id} bytes={len(payload)}", flush=True)
#     return {
#         "success": True,
#         "job_id": req.job_id,
#         "bytes": len(payload),
#         "hex_chars": len(job["hex_data"]),
#         "message": "Hex attached",
#     }
#
#
# @router.get("/job-hex/{job_id}")
# def job_hex(job_id: str):
#     """ESP fetches the hex. ready=false means the frontend has not attached it yet: poll again."""
#     job = get_job(job_id)
#     if not job:
#         return {"success": False, "ready": False, "error": "Job not found"}
#
#     hex_data = job.get("hex_data") or ""
#     if not hex_data:
#         return {"success": True, "ready": False, "job_id": job_id, "hex_data": ""}
#
#     return {
#         "success": True,
#         "ready": True,
#         "job_id": job_id,
#         "token_id": job.get("token_id"),
#         "hex_data": hex_data,
#         "hex_len": len(hex_data),
#     }


#claud code logo and bg
# #working code
# from fastapi import APIRouter, HTTPException
# from fastapi.responses import Response
# from pydantic import BaseModel
# from typing import Optional
# import binascii
# import json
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
#     # True (default) = old firmware: payload inside the JSON reply as one char per byte.
#     # New firmware sends include_hex=false and downloads raw bytes from /job-data instead.
#     include_hex: bool = True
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
# def send_hex(req: SendHexRequest):  # sync def -> runs in threadpool; 3.68 dithering is CPU-heavy (~6s)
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
#         if not req.include_hex:
#             return resp
#
#         # Old firmware decodes the JSON string char-by-char: ONE CHAR = ONE BYTE
#         # (423,946 chars for 3.68"), with \uXXXX / \" / \\ escapes understood.
#         # ensure_ascii=True makes bytes >= 0x80 come out as \u00XX (plain ASCII on the
#         # wire); compact separators keep the key exactly  "hex_data":"
#         try:
#             raw = bytes.fromhex(hex_data)
#         except Exception:
#             raw = hex_data.encode("latin-1", errors="ignore")
#         resp["hex_data"] = raw.decode("latin-1")
#         return Response(
#             content=json.dumps(resp, ensure_ascii=True, separators=(",", ":")),
#             media_type="application/json",
#         )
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

#2 code for 24 nov
# from fastapi import APIRouter, HTTPException
# from fastapi.responses import Response
# from starlette.concurrency import run_in_threadpool
# from pydantic import BaseModel
# from typing import Optional
# import asyncio
# import binascii
# import json
# import os
# import time
#
# from app.services.ble_sender import (
#     create_job,
#     jobs as _jobs,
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
#     text: Optional[str] = None  # 3.68 only: text to show on the display
#
#
# class StartRequest(BaseModel):
#     token_id: Optional[str] = None
#     device_name: Optional[str] = None   # alias used by some clients
#     product_id: Optional[int] = None
#     display_size: Optional[str] = "3.52"
#
#
# class AttachHexRequest(BaseModel):
#     job_id: str
#     hex_data: Optional[str] = None
#     text: Optional[str] = None          # 3.68 only
#     display_size: Optional[str] = None
#
#
# class ConnectStatusRequest(BaseModel):
#     job_id: str
#     status: str  # "connected" or "failed"
#     message: Optional[str] = None
#     format: Optional[str] = None  # "raw" | "hex" (default: raw for 3.68, hex otherwise)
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
#
# PAYLOAD_368_BYTES = 423946          # 768*552/2 * 2 copies + "start#" + "#end"
# PREPARE_WAIT_SECONDS = 30           # max time connect-status waits for the image
# _bg_tasks = set()                   # keep references so tasks are not garbage collected
#
#
# async def _prepare_368(job_id: str, text: Optional[str]):
#     """Build the 3.68 image AFTER the job exists; ESP scan/connect runs in parallel."""
#     job = get_job(job_id)
#     if not job:
#         return
#     t0 = time.time()
#     try:
#         from app.services.image_hex_6color import (
#             generate_6color_demo_hex,
#             generate_6color_text_hex,
#         )
#         if text and text.strip():
#             raw = await run_in_threadpool(generate_6color_text_hex, text.strip())
#         else:
#             raw = await run_in_threadpool(generate_6color_demo_hex, "DEMO")
#         payload = raw.encode("latin-1", errors="ignore") if isinstance(raw, str) else bytes(raw)
#         job["hex_data"] = _to_hex_string(payload)
#         job["preparing"] = False
#         if job.get("stage") == "pending_scan":
#             job["message"] = f"Queued ({len(payload)} bytes)"
#         print(f"[BLE] 3.68 image ready job={job_id} bytes={len(payload)} in {time.time()-t0:.1f}s", flush=True)
#     except Exception as e:
#         job["prep_error"] = str(e)
#         job["preparing"] = False
#         print(f"[BLE] 3.68 generate failed job={job_id}: {e}", flush=True)
#         update_job(job_id, stage="failed", percent=100, message=f"Image build failed: {e}", success=False)
#         update_send_status(status="failed", product_id=job.get("product_id"), token_id=job.get("token_id"))
#
#
# def _wait_until_prepared(job, seconds=PREPARE_WAIT_SECONDS):
#     """Blocking wait (use only inside a thread)."""
#     end = time.time() + seconds
#     while job.get("preparing") and time.time() < end:
#         time.sleep(0.2)
#     return not job.get("preparing") and not job.get("prep_error")
#
#
# @router.post("/send-hex")
# async def send_hex(req: SendHexRequest):
#     if not req.token_id or not str(req.token_id).strip():
#         return {"success": False, "error": "token_id required"}
#
#     token_id = req.token_id.strip()
#     display_size = (req.display_size or "3.52").strip()
#
#     # ---- 3.68: create the job FIRST, build the image in the background ----
#     if display_size == "3.68":
#         job_id = create_job(token_id=token_id, hex_data="", product_id=req.product_id)
#         _jobs[job_id]["display_size"] = display_size
#         _jobs[job_id]["preparing"] = True
#         update_job(job_id, stage="pending_scan", percent=5, message="Preparing image...")
#         update_send_status(status="pending", product_id=req.product_id, token_id=token_id)
#
#         task = asyncio.create_task(_prepare_368(job_id, req.text))
#         _bg_tasks.add(task)
#         task.add_done_callback(_bg_tasks.discard)
#
#         print(f"[BLE] Job created (3.68, image building in background) → {job_id} | token={token_id}", flush=True)
#         return {
#             "success": True,
#             "job_id": job_id,
#             "token_id": token_id,
#             "display_size": display_size,
#             "bytes": PAYLOAD_368_BYTES,
#             "message": "Job created. Preparing image, waiting for ESP...",
#             "send_status": "pending",
#         }
#
#     # ---- other sizes: payload comes from the request ----
#     if not req.hex_data or not str(req.hex_data).strip():
#         return {"success": False, "error": "hex_data required for this display size"}
#     payload = _payload_to_bytes(req.hex_data)
#     if not payload:
#         return {"success": False, "error": "empty payload"}
#
#     # Store HEX STRING for ESP JSON streaming decoder
#     hex_str = _to_hex_string(payload)
#
#     job_id = create_job(
#         token_id=token_id,
#         hex_data=hex_str,          # hex digits, not raw binary text
#         product_id=req.product_id,
#     )
#     _jobs[job_id]["display_size"] = display_size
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
#         return Response(
#             content=json.dumps({"success": False, "error": "Job not found"}),
#             media_type="application/json",
#             status_code=404,
#         )
#
#     if req.status == "connected":
#         update_job(
#             req.job_id,
#             stage="connected",
#             percent=50,
#             message="Connected by ESP",
#         )
#
#         # 3.68: the image may still be building. Hold the reply until it is ready.
#         # (The ESP firmware has a 35 s read timeout and does not retry.)
#         if job.get("preparing"):
#             update_job(req.job_id, stage="connected", percent=50, message="Connected, waiting for image...")
#             ok = await run_in_threadpool(_wait_until_prepared, job)
#             if not ok:
#                 msg = job.get("prep_error") or "image not ready in time"
#                 update_job(req.job_id, stage="failed", percent=100, message=f"Image build failed: {msg}", success=False)
#                 update_send_status(status="failed", product_id=job.get("product_id"), token_id=job.get("token_id"))
#                 # non-200 makes the ESP stop immediately and report failure
#                 return Response(
#                     content=json.dumps({"success": False, "action": "none", "error": msg}),
#                     media_type="application/json",
#                     status_code=503,
#                 )
#             update_job(req.job_id, stage="connected", percent=50, message="Connected by ESP")
#         elif job.get("prep_error"):
#             return Response(
#                 content=json.dumps({"success": False, "action": "none", "error": job["prep_error"]}),
#                 media_type="application/json",
#                 status_code=503,
#             )
#
#         hex_data = job.get("hex_data") or ""
#         # hex_data is already ASCII hex digits for ESP streamer
#         print(
#             f"[BLE] connect-status connected job={req.job_id} hex_chars={len(hex_data)}",
#             flush=True,
#         )
#
#         fmt = (req.format or ("raw" if job.get("display_size") == "3.68" else "hex")).lower()
#         body = {
#             "success": True,
#             "action": "send_data",
#             "job_id": req.job_id,
#             "token_id": job.get("token_id"),
#         }
#         if fmt == "raw" and hex_data:
#             # ESP (3.98"/3.68") decodes a JSON string with \uXXXX escapes into raw bytes
#             body["hex_data"] = bytes.fromhex(hex_data).decode("latin-1")
#         else:
#             body["hex_data"] = hex_data  # ASCII hex digits (2 chars per byte)
#         # compact + ASCII-only JSON so every byte arrives as a plain char or \u00XX
#         return Response(
#             content=json.dumps(body, ensure_ascii=True, separators=(",", ":")),
#             media_type="application/json",
#         )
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
#     if job.get("preparing"):
#         _wait_until_prepared(job)          # runs in the threadpool (sync endpoint)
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
#
#
# # ====================== TWO-STEP FLOW (start -> attach-hex -> job-hex) ======================
#
# def _build_payload(display_size: str, hex_data: Optional[str], text: Optional[str]):
#     """Return (payload_bytes, error_message)."""
#     if display_size == "3.68":
#         from app.services.image_hex_6color import (
#             generate_6color_demo_hex,
#             generate_6color_text_hex,
#         )
#         raw = (
#             generate_6color_text_hex(text.strip())
#             if text and text.strip()
#             else generate_6color_demo_hex("DEMO")
#         )
#         return (raw.encode("latin-1", errors="ignore") if isinstance(raw, str) else bytes(raw)), None
#     if not hex_data or not str(hex_data).strip():
#         return None, "hex_data required for this display size"
#     payload = _payload_to_bytes(hex_data)
#     return (payload, None) if payload else (None, "empty payload")
#
#
# @router.post("/start")
# async def start_job(req: StartRequest):
#     """Frontend starts a job with only the device name. Hex is attached later."""
#     token_id = (req.token_id or req.device_name or "").strip()
#     if not token_id:
#         return {"success": False, "error": "token_id (device name) required"}
#
#     job_id = create_job(token_id=token_id, hex_data="", product_id=req.product_id)
#     job = get_job(job_id)
#     job["display_size"] = (req.display_size or "3.52").strip()
#     update_job(job_id, stage="pending_scan", percent=5, message="Waiting for ESP to scan")
#     update_send_status(status="pending", product_id=req.product_id, token_id=token_id)
#     print(f"[BLE] start job={job_id} token={token_id}", flush=True)
#     return {
#         "success": True,
#         "job_id": job_id,
#         "token_id": token_id,
#         "message": "Job created. Waiting for ESP...",
#     }
#
#
# @router.post("/attach-hex")
# async def attach_hex(req: AttachHexRequest):
#     """Frontend attaches the image data (usually after the ESP reported connected)."""
#     job = get_job(req.job_id)
#     if not job:
#         return {"success": False, "error": "Job not found"}
#
#     display_size = (req.display_size or job.get("display_size") or "3.52").strip()
#     try:
#         payload, err = await run_in_threadpool(_build_payload, display_size, req.hex_data, req.text)
#     except Exception as e:
#         return {"success": False, "error": f"payload build failed: {e}"}
#     if err:
#         return {"success": False, "error": err}
#
#     job["hex_data"] = _to_hex_string(payload)
#     job["display_size"] = display_size
#     # keep the current stage (do NOT reset to pending_scan, or another poll would re-claim it)
#     job["message"] = f"Hex ready ({len(payload)} bytes)"
#     print(f"[BLE] attach-hex job={req.job_id} bytes={len(payload)}", flush=True)
#     return {
#         "success": True,
#         "job_id": req.job_id,
#         "bytes": len(payload),
#         "hex_chars": len(job["hex_data"]),
#         "message": "Hex attached",
#     }
#
#
# @router.get("/job-hex/{job_id}")
# def job_hex(job_id: str):
#     """ESP fetches the hex. ready=false means the frontend has not attached it yet: poll again."""
#     job = get_job(job_id)
#     if not job:
#         return {"success": False, "ready": False, "error": "Job not found"}
#
#     hex_data = job.get("hex_data") or ""
#     if not hex_data:
#         return {"success": True, "ready": False, "job_id": job_id, "hex_data": ""}
#
#     return {
#         "success": True,
#         "ready": True,
#         "job_id": job_id,
#         "token_id": job.get("token_id"),
#         "hex_data": hex_data,
#         "hex_len": len(hex_data),
#     }

#claud code logo and bg
# from fastapi import APIRouter, HTTPException
# from fastapi.responses import Response
# from starlette.concurrency import run_in_threadpool
# from pydantic import BaseModel
# from typing import Optional
# import asyncio
# import binascii
# import json
# import os
# import time
#
# from app.services.ble_sender import (
#     create_job,
#     jobs as _jobs,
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
#     text: Optional[str] = None  # 3.68 only: text to show on the display
#
#
# class StartRequest(BaseModel):
#     token_id: Optional[str] = None
#     device_name: Optional[str] = None   # alias used by some clients
#     product_id: Optional[int] = None
#     display_size: Optional[str] = "3.52"
#
#
# class AttachHexRequest(BaseModel):
#     job_id: str
#     hex_data: Optional[str] = None
#     text: Optional[str] = None          # 3.68 only
#     display_size: Optional[str] = None
#
#
# class ConnectStatusRequest(BaseModel):
#     job_id: str
#     status: str  # "connected" or "failed"
#     message: Optional[str] = None
#     format: Optional[str] = None  # "raw" | "hex" (default: raw for 3.68, hex otherwise)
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
#
# PAYLOAD_368_BYTES = 423946          # 768*552/2 * 2 copies + "start#" + "#end"
# PREPARE_WAIT_SECONDS = 30           # max time connect-status waits for the image
# _bg_tasks = set()                   # keep references so tasks are not garbage collected
#
#
# async def _prepare_368(job_id: str, text: Optional[str]):
#     """Build the 3.68 image AFTER the job exists; ESP scan/connect runs in parallel."""
#     job = get_job(job_id)
#     if not job:
#         return
#     t0 = time.time()
#     try:
#         from app.services.image_hex_6color import (
#             generate_6color_demo_hex,
#             generate_6color_text_hex,
#         )
#         if text and text.strip():
#             raw = await run_in_threadpool(generate_6color_text_hex, text.strip())
#         else:
#             raw = await run_in_threadpool(generate_6color_demo_hex, "DEMO")
#         payload = raw.encode("latin-1", errors="ignore") if isinstance(raw, str) else bytes(raw)
#         job["hex_data"] = _to_hex_string(payload)
#         job["preparing"] = False
#         if job.get("stage") == "pending_scan":
#             job["message"] = f"Queued ({len(payload)} bytes)"
#         print(f"[BLE] 3.68 image ready job={job_id} bytes={len(payload)} in {time.time()-t0:.1f}s", flush=True)
#     except Exception as e:
#         job["prep_error"] = str(e)
#         job["preparing"] = False
#         print(f"[BLE] 3.68 generate failed job={job_id}: {e}", flush=True)
#         update_job(job_id, stage="failed", percent=100, message=f"Image build failed: {e}", success=False)
#         update_send_status(status="failed", product_id=job.get("product_id"), token_id=job.get("token_id"))
#
#
# def _wait_until_prepared(job, seconds=PREPARE_WAIT_SECONDS):
#     """Blocking wait (use only inside a thread)."""
#     end = time.time() + seconds
#     while job.get("preparing") and time.time() < end:
#         time.sleep(0.2)
#     return not job.get("preparing") and not job.get("prep_error")
#
#
# @router.post("/send-hex")
# async def send_hex(req: SendHexRequest):
#     if not req.token_id or not str(req.token_id).strip():
#         return {"success": False, "error": "token_id required"}
#
#     token_id = req.token_id.strip()
#     display_size = (req.display_size or "3.52").strip()
#
#     # ---- 3.68 without hex_data: create the job FIRST, build the image in the background ----
#     # (when the browser sends hex_data for 3.68 it goes through the normal path below)
#     if display_size == "3.68" and not (req.hex_data and str(req.hex_data).strip()):
#         job_id = create_job(token_id=token_id, hex_data="", product_id=req.product_id)
#         _jobs[job_id]["display_size"] = display_size
#         _jobs[job_id]["preparing"] = True
#         update_job(job_id, stage="pending_scan", percent=5, message="Preparing image...")
#         update_send_status(status="pending", product_id=req.product_id, token_id=token_id)
#
#         task = asyncio.create_task(_prepare_368(job_id, req.text))
#         _bg_tasks.add(task)
#         task.add_done_callback(_bg_tasks.discard)
#
#         print(f"[BLE] Job created (3.68, image building in background) → {job_id} | token={token_id}", flush=True)
#         return {
#             "success": True,
#             "job_id": job_id,
#             "token_id": token_id,
#             "display_size": display_size,
#             "bytes": PAYLOAD_368_BYTES,
#             "message": "Job created. Preparing image, waiting for ESP...",
#             "send_status": "pending",
#         }
#
#     # ---- other sizes: payload comes from the request ----
#     if not req.hex_data or not str(req.hex_data).strip():
#         return {"success": False, "error": "hex_data required for this display size"}
#     payload = _payload_to_bytes(req.hex_data)
#     if not payload:
#         return {"success": False, "error": "empty payload"}
#
#     # Store HEX STRING for ESP JSON streaming decoder
#     hex_str = _to_hex_string(payload)
#
#     job_id = create_job(
#         token_id=token_id,
#         hex_data=hex_str,          # hex digits, not raw binary text
#         product_id=req.product_id,
#     )
#     _jobs[job_id]["display_size"] = display_size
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
#         return Response(
#             content=json.dumps({"success": False, "error": "Job not found"}),
#             media_type="application/json",
#             status_code=404,
#         )
#
#     if req.status == "connected":
#         update_job(
#             req.job_id,
#             stage="connected",
#             percent=50,
#             message="Connected by ESP",
#         )
#
#         # 3.68: the image may still be building. Hold the reply until it is ready.
#         # (The ESP firmware has a 35 s read timeout and does not retry.)
#         if job.get("preparing"):
#             update_job(req.job_id, stage="connected", percent=50, message="Connected, waiting for image...")
#             ok = await run_in_threadpool(_wait_until_prepared, job)
#             if not ok:
#                 msg = job.get("prep_error") or "image not ready in time"
#                 update_job(req.job_id, stage="failed", percent=100, message=f"Image build failed: {msg}", success=False)
#                 update_send_status(status="failed", product_id=job.get("product_id"), token_id=job.get("token_id"))
#                 # non-200 makes the ESP stop immediately and report failure
#                 return Response(
#                     content=json.dumps({"success": False, "action": "none", "error": msg}),
#                     media_type="application/json",
#                     status_code=503,
#                 )
#             update_job(req.job_id, stage="connected", percent=50, message="Connected by ESP")
#         elif job.get("prep_error"):
#             return Response(
#                 content=json.dumps({"success": False, "action": "none", "error": job["prep_error"]}),
#                 media_type="application/json",
#                 status_code=503,
#             )
#
#         hex_data = job.get("hex_data") or ""
#         # hex_data is already ASCII hex digits for ESP streamer
#         print(
#             f"[BLE] connect-status connected job={req.job_id} hex_chars={len(hex_data)}",
#             flush=True,
#         )
#
#         fmt = (req.format or ("raw" if job.get("display_size") == "3.68" else "hex")).lower()
#         body = {
#             "success": True,
#             "action": "send_data",
#             "job_id": req.job_id,
#             "token_id": job.get("token_id"),
#         }
#         if fmt == "raw" and hex_data:
#             # ESP (3.98"/3.68") decodes a JSON string with \uXXXX escapes into raw bytes
#             body["hex_data"] = bytes.fromhex(hex_data).decode("latin-1")
#         else:
#             body["hex_data"] = hex_data  # ASCII hex digits (2 chars per byte)
#         # compact + ASCII-only JSON so every byte arrives as a plain char or \u00XX
#         return Response(
#             content=json.dumps(body, ensure_ascii=True, separators=(",", ":")),
#             media_type="application/json",
#         )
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
#     if job.get("preparing"):
#         _wait_until_prepared(job)          # runs in the threadpool (sync endpoint)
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
#
#
# # ====================== TWO-STEP FLOW (start -> attach-hex -> job-hex) ======================
#
# def _build_payload(display_size: str, hex_data: Optional[str], text: Optional[str]):
#     """Return (payload_bytes, error_message)."""
#     if display_size == "3.68":
#         from app.services.image_hex_6color import (
#             generate_6color_demo_hex,
#             generate_6color_text_hex,
#         )
#         raw = (
#             generate_6color_text_hex(text.strip())
#             if text and text.strip()
#             else generate_6color_demo_hex("DEMO")
#         )
#         return (raw.encode("latin-1", errors="ignore") if isinstance(raw, str) else bytes(raw)), None
#     if not hex_data or not str(hex_data).strip():
#         return None, "hex_data required for this display size"
#     payload = _payload_to_bytes(hex_data)
#     return (payload, None) if payload else (None, "empty payload")
#
#
# @router.post("/start")
# async def start_job(req: StartRequest):
#     """Frontend starts a job with only the device name. Hex is attached later."""
#     token_id = (req.token_id or req.device_name or "").strip()
#     if not token_id:
#         return {"success": False, "error": "token_id (device name) required"}
#
#     job_id = create_job(token_id=token_id, hex_data="", product_id=req.product_id)
#     job = get_job(job_id)
#     job["display_size"] = (req.display_size or "3.52").strip()
#     update_job(job_id, stage="pending_scan", percent=5, message="Waiting for ESP to scan")
#     update_send_status(status="pending", product_id=req.product_id, token_id=token_id)
#     print(f"[BLE] start job={job_id} token={token_id}", flush=True)
#     return {
#         "success": True,
#         "job_id": job_id,
#         "token_id": token_id,
#         "message": "Job created. Waiting for ESP...",
#     }
#
#
# @router.post("/attach-hex")
# async def attach_hex(req: AttachHexRequest):
#     """Frontend attaches the image data (usually after the ESP reported connected)."""
#     job = get_job(req.job_id)
#     if not job:
#         return {"success": False, "error": "Job not found"}
#
#     display_size = (req.display_size or job.get("display_size") or "3.52").strip()
#     try:
#         payload, err = await run_in_threadpool(_build_payload, display_size, req.hex_data, req.text)
#     except Exception as e:
#         return {"success": False, "error": f"payload build failed: {e}"}
#     if err:
#         return {"success": False, "error": err}
#
#     job["hex_data"] = _to_hex_string(payload)
#     job["display_size"] = display_size
#     # keep the current stage (do NOT reset to pending_scan, or another poll would re-claim it)
#     job["message"] = f"Hex ready ({len(payload)} bytes)"
#     print(f"[BLE] attach-hex job={req.job_id} bytes={len(payload)}", flush=True)
#     return {
#         "success": True,
#         "job_id": req.job_id,
#         "bytes": len(payload),
#         "hex_chars": len(job["hex_data"]),
#         "message": "Hex attached",
#     }
#
#
# @router.get("/job-hex/{job_id}")
# def job_hex(job_id: str):
#     """ESP fetches the hex. ready=false means the frontend has not attached it yet: poll again."""
#     job = get_job(job_id)
#     if not job:
#         return {"success": False, "ready": False, "error": "Job not found"}
#
#     hex_data = job.get("hex_data") or ""
#     if not hex_data:
#         return {"success": True, "ready": False, "job_id": job_id, "hex_data": ""}
#
#     return {
#         "success": True,
#         "ready": True,
#         "job_id": job_id,
#         "token_id": job.get("token_id"),
#         "hex_data": hex_data,
#         "hex_len": len(hex_data),
#     }


#claud code logo and bg
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import Response
from starlette.concurrency import run_in_threadpool
from pydantic import BaseModel
from typing import Optional
import asyncio
import binascii
import json
import os
import time

from app.services.ble_sender import (
    create_job,
    attach_job_hex,
    set_job_prep_error,
    get_job,
    load_job_payload,
    mark_job_chunked,
    mark_chunks_served,
    read_job_payload_slice,
    update_job,
    get_pending_jobs,
    get_next_job,
)
from app.services.database import get_connection

CHUNK_BYTES = 21606
# "compact" (default): 3.68 reply carries real bytes. Set BLE_REPLY_MODE=json to go back to \u00XX escapes.
BLE_REPLY_MODE = os.getenv("BLE_REPLY_MODE", "compact").strip().lower()
# 3.52 / 2.9 firmware (46,000-byte buffer) stores the chars of "hex_data" as-is and sends them to the tag,
# so it needs the plain "start#...#end" text (43,212 chars). "hex" = old behaviour (hex of that text, 86,424 chars).
BLE_352_REPLY = os.getenv("BLE_352_REPLY", "text").strip().lower()
# Which job sizes a gateway gets when it polls next-job WITHOUT ?size=  (empty = any size, old behaviour).
BLE_UNTAGGED_POLL_SIZES = [s.strip() for s in os.getenv("BLE_UNTAGGED_POLL_SIZES", "").split(",") if s.strip()]
# A failed job may be re-opened by the ESP's own recovery retries this many times (3.52 firmware does this).
BLE_MAX_REOPEN = int(os.getenv("BLE_MAX_REOPEN", "3"))
_REOPEN_COUNT = {}  # job_id -> times re-opened (per process; good enough to stop retry storms)

router = APIRouter(prefix="/api/ble", tags=["ble"])


class SendHexRequest(BaseModel):
    token_id: str
    hex_data: Optional[str] = None
    product_id: Optional[int] = None
    display_size: Optional[str] = "3.52"
    text: Optional[str] = None  # 3.68 only: text to show on the display


class StartRequest(BaseModel):
    token_id: Optional[str] = None
    device_name: Optional[str] = None   # alias used by some clients
    product_id: Optional[int] = None
    display_size: Optional[str] = "3.52"


class AttachHexRequest(BaseModel):
    job_id: str
    hex_data: Optional[str] = None
    text: Optional[str] = None          # 3.68 only
    display_size: Optional[str] = None


class ConnectStatusRequest(BaseModel):
    job_id: str
    status: str  # "connected" or "failed"
    message: Optional[str] = None
    format: Optional[str] = None  # "raw" | "hex" (default: raw for 3.68, hex otherwise)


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
    except ValueError:
        # Never turn bad hex into garbage bytes: reject the request instead.
        raise ValueError("hex_data is not valid hex (odd length or non-hex characters)")


# ====================== FRONTEND ======================


PAYLOAD_368_BYTES = 423946          # 768*552/2 * 2 copies + "start#" + "#end"
PREPARE_WAIT_SECONDS = 30           # max time connect-status waits for the image
_bg_tasks = set()                   # keep references so tasks are not garbage collected


async def _prepare_368(job_id: str, text: Optional[str]):
    t0 = time.time()
    try:
        from app.services.image_hex_6color import (
            generate_6color_demo_hex,
            generate_6color_text_hex,
        )

        if text and text.strip():
            raw = await run_in_threadpool(generate_6color_text_hex, text.strip())
        else:
            raw = await run_in_threadpool(generate_6color_demo_hex, "DEMO")

        payload = raw.encode("latin-1", errors="ignore") if isinstance(raw, str) else bytes(raw)
        await run_in_threadpool(
            attach_job_hex,
            job_id,
            _to_hex_string(payload),
            "3.68",
            f"Queued ({len(payload)} bytes)",
        )
        print(f"[BLE] 3.68 image ready job={job_id} bytes={len(payload)} in {time.time()-t0:.1f}s", flush=True)
    except Exception as e:
        await run_in_threadpool(set_job_prep_error, job_id, str(e))
        print(f"[BLE] 3.68 generate failed job={job_id}: {e}", flush=True)
        job = await run_in_threadpool(get_job, job_id) or {}
        update_job(job_id, stage="failed", percent=100, message=f"Image build failed: {e}", success=False)
        update_send_status(status="failed", product_id=job.get("product_id"), token_id=job.get("token_id"))


def _wait_until_prepared(job_id: str, seconds=PREPARE_WAIT_SECONDS):
    end = time.time() + seconds
    while time.time() < end:
        job = get_job(job_id)
        if not job:
            return None
        if job.get("prep_error") or not job.get("preparing"):
            return job
        time.sleep(0.2)
    return None


@router.post("/send-hex")
async def send_hex(req: SendHexRequest):
    if not req.token_id or not str(req.token_id).strip():
        return {"success": False, "error": "token_id required"}

    token_id = req.token_id.strip()
    display_size = (req.display_size or "3.52").strip()

    # ---- 3.68 without hex_data: create the job FIRST, build the image in the background ----
    # (when the browser sends hex_data for 3.68 it goes through the normal path below)
    if display_size == "3.68" and not (req.hex_data and str(req.hex_data).strip()):
        job_id = create_job(
            token_id=token_id,
            hex_data="",
            product_id=req.product_id,
            display_size=display_size,
            preparing=True,
        )
        update_job(job_id, stage="pending_scan", percent=5, message="Preparing image...")
        update_send_status(status="pending", product_id=req.product_id, token_id=token_id)

        task = asyncio.create_task(_prepare_368(job_id, req.text))
        _bg_tasks.add(task)
        task.add_done_callback(_bg_tasks.discard)

        print(f"[BLE] Job created (3.68, image building in background) → {job_id} | token={token_id}", flush=True)
        return {
            "success": True,
            "job_id": job_id,
            "token_id": token_id,
            "display_size": display_size,
            "bytes": PAYLOAD_368_BYTES,
            "message": "Job created. Preparing image, waiting for ESP...",
            "send_status": "pending",
        }

    # ---- other sizes: payload comes from the request ----
    if not req.hex_data or not str(req.hex_data).strip():
        return {"success": False, "error": "hex_data required for this display size"}
    try:
        payload = _payload_to_bytes(req.hex_data)
    except ValueError as e:
        return {"success": False, "error": str(e)}
    if not payload:
        return {"success": False, "error": "empty payload"}
    if display_size == "3.68":
        bad = _check_368(payload)
        if bad:
            return {"success": False, "error": bad}

    hex_str = _to_hex_string(payload)  # only used for the log line below

    job_id = create_job(
        token_id=token_id,
        product_id=req.product_id,
        display_size=display_size,
        payload=payload,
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


def _check_368(payload: bytes) -> Optional[str]:
    """Return an error text if a 3.68 payload is not exactly what the firmware expects."""
    if len(payload) != PAYLOAD_368_BYTES:
        return f"3.68 payload must be {PAYLOAD_368_BYTES} bytes, got {len(payload)}"
    if not payload.startswith(b"start#") or not payload.endswith(b"#end"):
        return "3.68 payload must start with 'start#' and end with '#end'"
    return None


@router.post("/send-bin")
async def send_bin(
    request: Request,
    token_id: str,
    display_size: str = "3.68",
    product_id: Optional[int] = None,
):
    """Browser uploads the REAL image bytes (application/octet-stream): no hex, half the upload."""
    token_id = (token_id or "").strip()
    if not token_id:
        return {"success": False, "error": "token_id required"}
    display_size = (display_size or "3.68").strip()

    payload = await request.body()
    if not payload:
        return {"success": False, "error": "empty payload"}
    if display_size == "3.68":
        bad = _check_368(payload)
        if bad:
            return {"success": False, "error": bad}

    job_id = await run_in_threadpool(
        create_job,
        token_id=token_id,
        product_id=product_id,
        display_size=display_size,
        payload=payload,
    )
    update_job(job_id, stage="pending_scan", percent=5, message=f"Queued ({len(payload)} bytes)")
    update_send_status(status="pending", product_id=product_id, token_id=token_id)
    print(f"[BLE] Job created (bin) → {job_id} | token={token_id} | size={display_size} | payload={len(payload)}", flush=True)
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
    data["hex_len"] = int(data.get("payload_bytes") or 0) * 2
    data["hex_data"] = None
    return {"success": True, "data": data}


# ====================== ESP ======================

@router.get("/next-job")
def next_job(size: Optional[str] = None):
    # ?size=3.68 or ?size=3.52,2.9 lets one gateway take only the jobs its firmware can handle.
    sizes = [s.strip() for s in size.split(",") if s.strip()] if size else BLE_UNTAGGED_POLL_SIZES
    job = get_next_job(sizes or None)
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
        return Response(
            content=json.dumps({"success": False, "error": "Job not found"}),
            media_type="application/json",
            status_code=404,
        )

    print(
        f"[BLE] connect-status in job={req.job_id} status={req.status} "
        f"format={req.format} stage={job.get('stage')} msg={req.message}",
        flush=True,
    )

    if req.status == "connected" and job.get("stage") in ("failed", "done"):
        # The 3.52 firmware retries a failed job later with the same job_id. Allow a few re-opens,
        # but never for a job that already succeeded.
        n = _REOPEN_COUNT.get(req.job_id, 0)
        if job.get("stage") == "done" or n >= BLE_MAX_REOPEN:
            return Response(
                content=json.dumps({"success": False, "action": "none", "error": "Job already finished"}),
                media_type="application/json",
                status_code=409,
            )
        _REOPEN_COUNT[req.job_id] = n + 1
        print(f"[BLE] re-opening failed job={req.job_id} (retry {n + 1}/{BLE_MAX_REOPEN})", flush=True)

    if req.status == "connected":
        update_job(
            req.job_id,
            stage="connected",
            percent=50,
            message="Connected by ESP",
        )

        # 3.68: the image may still be building. Hold the reply until it is ready.
        # (The ESP firmware has a 35 s read timeout and does not retry.)
        if job.get("preparing"):
            update_job(req.job_id, stage="connected", percent=50, message="Connected, waiting for image...")
            fresh = await run_in_threadpool(_wait_until_prepared, req.job_id)
            ok = bool(fresh) and not fresh.get("prep_error") and not fresh.get("preparing")
            if not ok:
                msg = (fresh or {}).get("prep_error") or "image not ready in time"
                update_job(req.job_id, stage="failed", percent=100, message=f"Image build failed: {msg}", success=False)
                update_send_status(status="failed", product_id=job.get("product_id"), token_id=job.get("token_id"))
                # non-200 makes the ESP stop immediately and report failure
                return Response(
                    content=json.dumps({"success": False, "action": "none", "error": msg}),
                    media_type="application/json",
                    status_code=503,
                )
            update_job(req.job_id, stage="connected", percent=50, message="Connected by ESP")
            job = fresh
        elif job.get("prep_error"):
            return Response(
                content=json.dumps({"success": False, "action": "none", "error": job["prep_error"]}),
                media_type="application/json",
                status_code=503,
            )

        payload_bytes = await run_in_threadpool(load_job_payload, req.job_id) or b""

        # Never let the ESP "succeed" with a missing/short image (this caused the 2-second fake success).
        problem = None
        if not payload_bytes:
            problem = "image file missing on server"
        elif job.get("display_size") == "3.68":
            problem = _check_368(payload_bytes)
        if problem:
            print(f"[BLE] connect-status REFUSED job={req.job_id}: {problem}", flush=True)
            update_job(req.job_id, stage="failed", percent=100, message=f"Server image error: {problem}", success=False)
            update_send_status(status="failed", product_id=job.get("product_id"), token_id=job.get("token_id"))
            return Response(
                content=json.dumps({"success": False, "action": "none", "error": problem}),
                media_type="application/json",
                status_code=503,
            )

        fmt = (req.format or ("raw" if job.get("display_size") == "3.68" else "hex")).lower()
        # 3.52 / 2.9: payload is the ASCII text "start#...#end"; send it as-is when the firmware expects text.
        text_352 = (
            not req.format
            and BLE_352_REPLY == "text"
            and job.get("display_size") != "3.68"
            and payload_bytes.startswith(b"start#")
            and payload_bytes.endswith(b"#end")
            and payload_bytes.isascii()
        )
        skip_hex = (req.format or "").lower() == "chunked" or text_352 or (fmt == "raw" and BLE_REPLY_MODE == "compact")
        hex_data = "" if skip_hex else payload_bytes.hex()
        print(
            f"[BLE] connect-status connected job={req.job_id} bytes={len(payload_bytes)} fmt={fmt} mode={BLE_REPLY_MODE}",
            flush=True,
        )
        body = {
            "success": True,
            "action": "send_data",
            "job_id": req.job_id,
            "token_id": job.get("token_id"),
        }
        if (req.format or "").lower() == "chunked":
            await run_in_threadpool(mark_job_chunked, req.job_id)
            total = len(payload_bytes)
            body["hex_data"] = ""
            body["chunked"] = True
            body["total_bytes"] = total
            body["chunk_size"] = CHUNK_BYTES
            body["total_chunks"] = (total + CHUNK_BYTES - 1) // CHUNK_BYTES
        elif text_352:
            body["hex_data"] = payload_bytes.decode("ascii")  # plain text, no quotes/backslashes inside
        elif fmt == "raw" and BLE_REPLY_MODE == "compact":
            # Real bytes; only " and \ are written as \u0022 / \u005c (the 3.98 firmware decodes \uXXXX).
            # ~1x the image size instead of ~3.9x with \u00XX for every control byte.
            # Why not \" and \\ ?  The 3.52 firmware (46 KB buffer) stops at the first quote character, so a
            # \" inside the image made it "succeed" with a truncated image. With \u0022 it reads on, hits its
            # 46 KB limit and FAILS honestly if such a gateway ever picks up a 3.68 job.
            head = json.dumps(body, ensure_ascii=True, separators=(",", ":"))[:-1] + ',"hex_data":"'
            esc = payload_bytes.replace(b"\\", b"\\u005c").replace(b'"', b"\\u0022")
            print(f"[BLE] connect-status compact reply job={req.job_id} bytes={len(payload_bytes)} reply={len(head)+len(esc)+2}", flush=True)
            return Response(
                content=head.encode("ascii") + esc + b'"}',
                media_type="application/json",
            )
        elif fmt == "raw" and hex_data:
            # ESP (3.98"/3.68") decodes a JSON string with \uXXXX escapes into raw bytes
            body["hex_data"] = bytes.fromhex(hex_data).decode("latin-1")
        else:
            body["hex_data"] = hex_data  # ASCII hex digits (2 chars per byte)
        # compact + ASCII-only JSON so every byte arrives as a plain char or \u00XX
        return Response(
            content=json.dumps(body, ensure_ascii=True, separators=(",", ":")),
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

    if req.status == "success" and job.get("chunked"):
        total_chunks = (int(job.get("payload_bytes") or 0) + CHUNK_BYTES - 1) // CHUNK_BYTES
        served = int(job.get("served_chunks") or 0)
        if served < total_chunks:
            msg = f"ESP reported success but downloaded only {served}/{total_chunks} chunks"
            print(f"[BLE] send-result REJECTED job={req.job_id}: {msg}", flush=True)
            update_job(req.job_id, stage="failed", percent=100, message=msg, success=False)
            update_send_status(
                status="failed",
                product_id=job.get("product_id"),
                token_id=job.get("token_id"),
            )
            return {"success": False, "error": msg}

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

    if job.get("preparing"):
        job = _wait_until_prepared(job_id) or job
    payload = load_job_payload(job_id)
    if not payload:
        raise HTTPException(status_code=404, detail="No payload")
    mark_chunks_served(job_id, (len(payload) + CHUNK_BYTES - 1) // CHUNK_BYTES)

    return Response(
        content=payload,
        media_type="application/octet-stream",
        headers={
            "Content-Length": str(len(payload)),
            "X-Job-Id": job_id,
            "X-Token-Id": str(job.get("token_id") or ""),
        },
    )


# ====================== TWO-STEP FLOW (start -> attach-hex -> job-hex) ======================

def _build_payload(display_size: str, hex_data: Optional[str], text: Optional[str]):
    """Return (payload_bytes, error_message)."""
    if display_size == "3.68" and not (hex_data and str(hex_data).strip()):
        from app.services.image_hex_6color import (
            generate_6color_demo_hex,
            generate_6color_text_hex,
        )
        raw = (
            generate_6color_text_hex(text.strip())
            if text and text.strip()
            else generate_6color_demo_hex("DEMO")
        )
        return (raw.encode("latin-1", errors="ignore") if isinstance(raw, str) else bytes(raw)), None
    if not hex_data or not str(hex_data).strip():
        return None, "hex_data required for this display size"
    payload = _payload_to_bytes(hex_data)
    return (payload, None) if payload else (None, "empty payload")


@router.post("/start")
async def start_job(req: StartRequest):
    """Frontend starts a job with only the device name. Hex is attached later."""
    token_id = (req.token_id or req.device_name or "").strip()
    if not token_id:
        return {"success": False, "error": "token_id (device name) required"}

    job_id = create_job(
        token_id=token_id,
        hex_data="",
        product_id=req.product_id,
        display_size=(req.display_size or "3.52").strip(),
    )
    update_job(job_id, stage="pending_scan", percent=5, message="Waiting for ESP to scan")
    update_send_status(status="pending", product_id=req.product_id, token_id=token_id)
    print(f"[BLE] start job={job_id} token={token_id}", flush=True)
    return {
        "success": True,
        "job_id": job_id,
        "token_id": token_id,
        "message": "Job created. Waiting for ESP...",
    }


@router.post("/attach-hex")
async def attach_hex(req: AttachHexRequest):
    """Frontend attaches the image data (usually after the ESP reported connected)."""
    job = get_job(req.job_id)
    if not job:
        return {"success": False, "error": "Job not found"}

    display_size = (req.display_size or job.get("display_size") or "3.52").strip()
    try:
        payload, err = await run_in_threadpool(_build_payload, display_size, req.hex_data, req.text)
    except Exception as e:
        return {"success": False, "error": f"payload build failed: {e}"}
    if err:
        return {"success": False, "error": err}

    await run_in_threadpool(
        attach_job_hex,
        req.job_id,
        _to_hex_string(payload),
        display_size,
        f"Hex ready ({len(payload)} bytes)",
    )
    job = await run_in_threadpool(get_job, req.job_id)
    print(f"[BLE] attach-hex job={req.job_id} bytes={len(payload)}", flush=True)
    return {
        "success": True,
        "job_id": req.job_id,
        "bytes": len(payload),
        "hex_chars": int(job.get("payload_bytes") or 0) * 2,
        "message": "Hex attached",
    }


@router.get("/job-chunk/{job_id}")
def job_chunk(job_id: str, index: int = 0, size: int = CHUNK_BYTES):
    size = max(512, min(int(size), 30000))
    index = max(0, int(index))
    job = get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.get("prep_error"):
        return {"success": False, "ready": False, "error": job["prep_error"]}
    total_bytes = int(job.get("payload_bytes") or 0)
    if job.get("preparing") or total_bytes == 0:
        return {"success": True, "ready": False}
    total_chunks = (total_bytes + size - 1) // size
    piece = read_job_payload_slice(job_id, index * size, size) or b""
    if piece:
        mark_chunks_served(job_id, index + 1)
    return {
        "success": True,
        "ready": True,
        "job_id": job_id,
        "index": index,
        "chunk_size": size,
        "total_bytes": total_bytes,
        "total_chunks": total_chunks,
        "bytes": len(piece),
        "last": index >= total_chunks - 1,
        "hex_data": piece.hex(),
    }


@router.get("/job-hex/{job_id}")
def job_hex(job_id: str):
    """ESP fetches the hex. ready=false means the frontend has not attached it yet: poll again."""
    job = get_job(job_id)
    if not job:
        return {"success": False, "ready": False, "error": "Job not found"}

    payload = load_job_payload(job_id)
    if not payload:
        return {"success": True, "ready": False, "job_id": job_id, "hex_data": ""}
    hex_data = payload.hex()

    return {
        "success": True,
        "ready": True,
        "job_id": job_id,
        "token_id": job.get("token_id"),
        "hex_data": hex_data,
        "hex_len": len(hex_data),
    }