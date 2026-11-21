# # # # from __future__ import annotations
# # # #
# # # # import uuid
# # # # from typing import Dict, Optional, List
# # # # from datetime import datetime
# # # #
# # # # jobs: Dict[str, dict] = {}
# # # #
# # # #
# # # # def create_job(token_id: str, hex_data: str = "", product_id: Optional[int] = None) -> str:
# # # #     job_id = str(uuid.uuid4())[:8]
# # # #     jobs[job_id] = {
# # # #         "job_id": job_id,
# # # #         "token_id": token_id,
# # # #         "hex_data": hex_data,
# # # #         "product_id": product_id,
# # # #         "stage": "pending_scan",      # pending_scan → connecting → connected → sending → done / failed
# # # #         "percent": 0,
# # # #         "message": "Waiting for ESP to scan",
# # # #         "success": None,
# # # #         "created_at": datetime.utcnow().isoformat(),
# # # #         "updated_at": datetime.utcnow().isoformat(),
# # # #     }
# # # #     return job_id
# # # #
# # # #
# # # # def update_job(
# # # #     job_id: str,
# # # #     stage: str,
# # # #     percent: int = None,
# # # #     message: str = None,
# # # #     success: Optional[bool] = None,
# # # # ):
# # # #     if job_id not in jobs:
# # # #         return
# # # #
# # # #     job = jobs[job_id]
# # # #     job["stage"] = stage
# # # #     job["updated_at"] = datetime.utcnow().isoformat()
# # # #
# # # #     if percent is not None:
# # # #         job["percent"] = percent
# # # #     if message is not None:
# # # #         job["message"] = message
# # # #     if success is not None:
# # # #         job["success"] = success
# # # #
# # # #     if stage in ("done", "failed"):
# # # #         print(f"[BLE] {stage} token={job.get('token_id')} — {job.get('message')}", flush=True)
# # # #
# # # #
# # # # def get_job(job_id: str) -> Optional[dict]:
# # # #     return jobs.get(job_id)
# # # #
# # # #
# # # # def get_pending_jobs() -> List[dict]:
# # # #     """ESP calls this to get jobs that need scanning"""
# # # #     return [
# # # #         {
# # # #             "job_id": j["job_id"],
# # # #             "token_id": j["token_id"],
# # # #             "stage": j["stage"],
# # # #         }
# # # #         for j in jobs.values()
# # # #         if j["stage"] in ("pending_scan", "connecting")
# # # #     ]
# # # #
# # # #
# # # # # def get_next_job() -> Optional[dict]:
# # # # #     """Get one next job for ESP"""
# # # # #     for j in jobs.values():
# # # # #         if j["stage"] == "pending_scan":
# # # # #             return {
# # # # #                 "job_id": j["job_id"],
# # # # #                 "token_id": j["token_id"],
# # # # #                 "action": "scan_connect",
# # # # #             }
# # # # #     return None
# # # #
# # # #
# # # # def get_next_job() -> Optional[dict]:
# # # #     """Get one next job for ESP and mark it assigned."""
# # # #     for j in jobs.values():
# # # #         if j["stage"] != "pending_scan":
# # # #             continue
# # # #
# # # #         j["stage"] = "connecting"
# # # #         j["percent"] = 10
# # # #         j["message"] = "Assigned to ESP"
# # # #         j["updated_at"] = datetime.utcnow().isoformat()
# # # #
# # # #         return {
# # # #             "job_id": j["job_id"],
# # # #             "token_id": j["token_id"],
# # # #             "action": "scan_connect",
# # # #         }
# # # #     return None
# # # #
# # # # # from __future__ import annotations
# # # # #
# # # # # import uuid
# # # # # from typing import Dict, Optional, List
# # # # # from datetime import datetime
# # # # #
# # # # # jobs: Dict[str, dict] = {}
# # # # #
# # # # #
# # # # # def create_job(
# # # # #     token_id: str,
# # # # #     hex_data: str = "",
# # # # #     product_id: Optional[int] = None,
# # # # #     esp_id: str = "",
# # # # # ) -> str:
# # # # #     job_id = str(uuid.uuid4())[:8]
# # # # #     jobs[job_id] = {
# # # # #         "job_id": job_id,
# # # # #         "token_id": token_id,
# # # # #         "esp_id": (esp_id or "").strip(),
# # # # #         "hex_data": hex_data,
# # # # #         "product_id": product_id,
# # # # #         "stage": "pending_scan",  # pending_scan → connecting → connected → sending → done / failed
# # # # #         "percent": 0,
# # # # #         "message": "Waiting for ESP to scan",
# # # # #         "success": None,
# # # # #         "created_at": datetime.utcnow().isoformat(),
# # # # #         "updated_at": datetime.utcnow().isoformat(),
# # # # #     }
# # # # #     return job_id
# # # # #
# # # # #
# # # # # def update_job(
# # # # #     job_id: str,
# # # # #     stage: str,
# # # # #     percent: int = None,
# # # # #     message: str = None,
# # # # #     success: Optional[bool] = None,
# # # # # ):
# # # # #     if job_id not in jobs:
# # # # #         return
# # # # #
# # # # #     job = jobs[job_id]
# # # # #     job["stage"] = stage
# # # # #     job["updated_at"] = datetime.utcnow().isoformat()
# # # # #
# # # # #     if percent is not None:
# # # # #         job["percent"] = percent
# # # # #     if message is not None:
# # # # #         job["message"] = message
# # # # #     if success is not None:
# # # # #         job["success"] = success
# # # # #
# # # # #     if stage in ("done", "failed"):
# # # # #         print(
# # # # #             f"[BLE] {stage} token={job.get('token_id')} esp={job.get('esp_id')} — {job.get('message')}",
# # # # #             flush=True,
# # # # #         )
# # # # #
# # # # #
# # # # # def get_job(job_id: str) -> Optional[dict]:
# # # # #     return jobs.get(job_id)
# # # # #
# # # # #
# # # # # def get_pending_jobs(esp_id: Optional[str] = None) -> List[dict]:
# # # # #     """ESP calls this to get jobs that need scanning (optionally filtered by esp_id)"""
# # # # #     esp_id = (esp_id or "").strip()
# # # # #     out: List[dict] = []
# # # # #
# # # # #     for j in jobs.values():
# # # # #         if j["stage"] not in ("pending_scan", "connecting"):
# # # # #             continue
# # # # #         if esp_id and (j.get("esp_id") or "").strip() != esp_id:
# # # # #             continue
# # # # #
# # # # #         out.append(
# # # # #             {
# # # # #                 "job_id": j["job_id"],
# # # # #                 "token_id": j["token_id"],
# # # # #                 "esp_id": j.get("esp_id") or "",
# # # # #                 "stage": j["stage"],
# # # # #             }
# # # # #         )
# # # # #
# # # # #     return out
# # # # #
# # # # #
# # # # # def get_next_job(esp_id: Optional[str] = None) -> Optional[dict]:
# # # # #     """
# # # # #     Get one next job for ESP.
# # # # #     If esp_id is provided, only return a job for that ESP.
# # # # #     """
# # # # #     esp_id = (esp_id or "").strip()
# # # # #
# # # # #     for j in jobs.values():
# # # # #         if j["stage"] != "pending_scan":
# # # # #             continue
# # # # #         if esp_id and (j.get("esp_id") or "").strip() != esp_id:
# # # # #             continue
# # # # #
# # # # #         # mark assigned so other ESPs don't take the same job
# # # # #         j["stage"] = "connecting"
# # # # #         j["percent"] = 10
# # # # #         j["message"] = "Assigned to ESP"
# # # # #         j["updated_at"] = datetime.utcnow().isoformat()
# # # # #
# # # # #         return {
# # # # #             "job_id": j["job_id"],
# # # # #             "token_id": j["token_id"],
# # # # #             "esp_id": j.get("esp_id") or "",
# # # # #             "action": "scan_connect",
# # # # #         }
# # # # #
# # # # #     return None
# # #
# # #
# # # from __future__ import annotations
# # #
# # # import uuid
# # # from typing import Dict, Optional, List
# # # from datetime import datetime
# # #
# # # jobs: Dict[str, dict] = {}
# # #
# # #
# # # def create_job(
# # #     token_id: str,
# # #     hex_data: str = "",
# # #     product_id: Optional[int] = None,
# # # ) -> str:
# # #     job_id = str(uuid.uuid4())[:8]
# # #     jobs[job_id] = {
# # #         "job_id": job_id,
# # #         "token_id": token_id,
# # #         "hex_data": hex_data,
# # #         "product_id": product_id,
# # #         "stage": "pending_scan",
# # #         "percent": 0,
# # #         "message": "Waiting for ESP to scan",
# # #         "success": None,
# # #         "created_at": datetime.utcnow().isoformat(),
# # #         "updated_at": datetime.utcnow().isoformat(),
# # #     }
# # #     return job_id
# # #
# # #
# # # def update_job(
# # #     job_id: str,
# # #     stage: str,
# # #     percent: int = None,
# # #     message: str = None,
# # #     success: Optional[bool] = None,
# # # ):
# # #     if job_id not in jobs:
# # #         return
# # #
# # #     job = jobs[job_id]
# # #     job["stage"] = stage
# # #     job["updated_at"] = datetime.utcnow().isoformat()
# # #
# # #     if percent is not None:
# # #         job["percent"] = percent
# # #     if message is not None:
# # #         job["message"] = message
# # #     if success is not None:
# # #         job["success"] = success
# # #
# # #     if stage in ("done", "failed"):
# # #         print(
# # #             f"[BLE] {stage} token={job.get('token_id')} — {job.get('message')}",
# # #             flush=True,
# # #         )
# # #
# # #
# # # def get_job(job_id: str) -> Optional[dict]:
# # #     return jobs.get(job_id)
# # #
# # #
# # # def get_pending_jobs() -> List[dict]:
# # #     return [
# # #         {
# # #             "job_id": j["job_id"],
# # #             "token_id": j["token_id"],
# # #             "stage": j["stage"],
# # #         }
# # #         for j in jobs.values()
# # #         if j["stage"] in ("pending_scan", "connecting")
# # #     ]
# # #
# # #
# # # def get_next_job() -> Optional[dict]:
# # #     for j in jobs.values():
# # #         if j["stage"] != "pending_scan":
# # #             continue
# # #
# # #         j["stage"] = "connecting"
# # #         j["percent"] = 10
# # #         j["message"] = "Assigned to ESP"
# # #         j["updated_at"] = datetime.utcnow().isoformat()
# # #
# # #         return {
# # #             "job_id": j["job_id"],
# # #             "token_id": j["token_id"],
# # #             "action": "scan_connect",
# # #         }
# # #     return None
# #
# #
# # from __future__ import annotations
# #
# # import uuid
# # from typing import Dict, Optional, List, Any
# #
# # # In-memory job store (process lifetime)
# # jobs: Dict[str, dict] = {}
# #
# #
# # def create_job(
# #     token_id: str,
# #     hex_data: str = "",
# #     product_id: Optional[int] = None,
# # ) -> str:
# #     """
# #     Create a new BLE job for ESP/Pi worker.
# #     hex_data should be ASCII hex digits for ESP stream decoder
# #     (or empty until attach, depending on flow).
# #     """
# #     job_id = str(uuid.uuid4())[:8]
# #     jobs[job_id] = {
# #         "job_id": job_id,
# #         "token_id": (token_id or "").strip(),
# #         "hex_data": hex_data or "",
# #         "product_id": product_id,
# #         "stage": "pending_scan",
# #         "percent": 0,
# #         "message": "Queued",
# #         "success": None,
# #     }
# #     return job_id
# #
# #
# # def get_job(job_id: str) -> Optional[dict]:
# #     if not job_id:
# #         return None
# #     return jobs.get(job_id)
# #
# #
# # def update_job(
# #     job_id: str,
# #     stage: str,
# #     percent: int,
# #     message: str,
# #     success: Optional[bool] = None,
# # ) -> None:
# #     job = jobs.get(job_id)
# #     if not job:
# #         return
# #
# #     job["stage"] = stage
# #     job["percent"] = int(percent)
# #     job["message"] = message or ""
# #
# #     if success is not None:
# #         job["success"] = bool(success)
# #
# #
# # def set_job_hex(job_id: str, hex_data: str) -> bool:
# #     """Optional helper if hex is attached later."""
# #     job = jobs.get(job_id)
# #     if not job:
# #         return False
# #     job["hex_data"] = hex_data or ""
# #     if job.get("stage") in ("pending_scan", "connected", "waiting_hex"):
# #         job["stage"] = "pending_scan"
# #         job["message"] = "Hex ready"
# #     return True
# #
# #
# # def get_pending_jobs() -> List[dict]:
# #     """
# #     Jobs waiting for ESP to pick up.
# #     Returns small dicts (no huge hex dump in list).
# #     """
# #     out: List[dict] = []
# #     for job in jobs.values():
# #         stage = job.get("stage")
# #         if stage in ("pending_scan", "queued", "connecting"):
# #             out.append(
# #                 {
# #                     "job_id": job.get("job_id"),
# #                     "token_id": job.get("token_id"),
# #                     "product_id": job.get("product_id"),
# #                     "stage": stage,
# #                     "percent": job.get("percent", 0),
# #                     "message": job.get("message", ""),
# #                     "hex_len": len(job.get("hex_data") or ""),
# #                 }
# #             )
# #     return out
# #
# #
# # # def get_next_job() -> Optional[dict]:
# # #     """
# # #     Return next job for ESP:
# # #     - stage pending_scan / queued
# # #     - has token_id
# # #     Marks job as connecting so another ESP doesn't grab the same one forever.
# # #     """
# # #     for job_id, job in list(jobs.items()):
# # #         stage = job.get("stage")
# # #         token_id = (job.get("token_id") or "").strip()
# # #         if not token_id:
# # #             continue
# # #
# # #         if stage in ("pending_scan", "queued"):
# # #             # claim it
# # #             job["stage"] = "connecting"
# # #             job["percent"] = 20
# # #             job["message"] = f"Scanning {token_id}"
# # #
# # #             return {
# # #                 "job_id": job.get("job_id"),
# # #                 "token_id": token_id,
# # #                 "product_id": job.get("product_id"),
# # #                 "action": "scan_connect",
# # #                 "stage": job.get("stage"),
# # #                 "message": job.get("message"),
# # #             }
# # #
# # #     return None
# #
# #
# # def get_next_job() -> Optional[dict]:
# #     """
# #     Return the next pending job.
# #     Do not change its stage during polling.
# #     """
# #     for job_id, job in list(jobs.items()):
# #         stage = job.get("stage")
# #         token_id = (job.get("token_id") or "").strip()
# #
# #         if not token_id:
# #             continue
# #
# #         if stage in ("pending_scan", "queued"):
# #             return {
# #                 "job_id": job_id,
# #                 "token_id": token_id,
# #                 "product_id": job.get("product_id"),
# #                 "action": "scan_connect",
# #                 "stage": stage,
# #                 "message": job.get("message", "Queued"),
# #             }
# #
# #     return None
# #
# #
# # def clear_old_jobs(keep_last: int = 200) -> None:
# #     """Optional cleanup to avoid unbounded memory growth."""
# #     if len(jobs) <= keep_last:
# #         return
# #
# #     # keep newest by insertion order (dict preserves order in Py3.7+)
# #     ids = list(jobs.keys())
# #     drop = ids[:-keep_last]
# #     for jid in drop:
# #         stage = jobs[jid].get("stage")
# #         if stage in ("done", "failed"):
# #             jobs.pop(jid, None)
# #
# #
# # def dump_jobs_summary() -> List[Dict[str, Any]]:
# #     """Debug helper."""
# #     rows = []
# #     for job in jobs.values():
# #         rows.append(
# #             {
# #                 "job_id": job.get("job_id"),
# #                 "token_id": job.get("token_id"),
# #                 "stage": job.get("stage"),
# #                 "percent": job.get("percent"),
# #                 "success": job.get("success"),
# #                 "hex_len": len(job.get("hex_data") or ""),
# #                 "message": job.get("message"),
# #             }
# #         )
# #     return rows
#
#
# """
# MySQL-backed BLE job queue.
#
# Replaces the old in-memory dict, which lost jobs on restart and was invisible
# between uvicorn/gunicorn workers (POST /send-hex in worker A, GET /next-job in
# worker B -> ESP always saw "no job").
# """
# from __future__ import annotations
#
# import uuid
# from typing import Any, Dict, List, Optional
#
# from app.services.database import get_connection
#
# # Jobs stuck in these stages longer than this are offered to the ESP again.
# STALE_AFTER_SECONDS = 90
# _STALE_STAGES = ("connecting", "connected")
#
# _table_ready = False
#
#
# def _ensure_table() -> None:
#     global _table_ready
#     if _table_ready:
#         return
#     conn = get_connection()
#     try:
#         cur = conn.cursor()
#         cur.execute(
#             """
#             CREATE TABLE IF NOT EXISTS ble_jobs (
#                 job_id      VARCHAR(16)  NOT NULL PRIMARY KEY,
#                 token_id    VARCHAR(64)  NOT NULL,
#                 product_id  INT          NULL,
#                 hex_data    LONGTEXT     NULL,
#                 stage       VARCHAR(32)  NOT NULL DEFAULT 'pending_scan',
#                 percent     INT          NOT NULL DEFAULT 0,
#                 message     VARCHAR(255) NOT NULL DEFAULT '',
#                 success     TINYINT(1)   NULL,
#                 created_at  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
#                 updated_at  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
#                                          ON UPDATE CURRENT_TIMESTAMP,
#                 KEY idx_stage (stage, created_at)
#             )
#             """
#         )
#         conn.commit()
#         cur.close()
#         _table_ready = True
#     finally:
#         conn.close()
#
#
# def _row_to_job(cur, row) -> dict:
#     job = dict(zip([c[0] for c in cur.description], row))
#     if job.get("success") is not None:
#         job["success"] = bool(job["success"])
#     return job
#
#
# def create_job(
#     token_id: str,
#     hex_data: str = "",
#     product_id: Optional[int] = None,
# ) -> str:
#     _ensure_table()
#     job_id = str(uuid.uuid4())[:8]
#     conn = get_connection()
#     try:
#         cur = conn.cursor()
#         cur.execute(
#             "INSERT INTO ble_jobs (job_id, token_id, product_id, hex_data, stage, percent, message) "
#             "VALUES (%s,%s,%s,%s,'pending_scan',0,'Queued')",
#             ((job_id), (token_id or "").strip(), product_id, hex_data or ""),
#         )
#         conn.commit()
#         cur.close()
#     finally:
#         conn.close()
#     return job_id
#
#
# def get_job(job_id: str) -> Optional[dict]:
#     if not job_id:
#         return None
#     _ensure_table()
#     conn = get_connection()
#     try:
#         cur = conn.cursor()
#         cur.execute("SELECT * FROM ble_jobs WHERE job_id=%s", (job_id,))
#         row = cur.fetchone()
#         job = _row_to_job(cur, row) if row else None
#         cur.close()
#         return job
#     finally:
#         conn.close()
#
#
# def update_job(
#     job_id: str,
#     stage: str,
#     percent: int,
#     message: str,
#     success: Optional[bool] = None,
# ) -> None:
#     _ensure_table()
#     conn = get_connection()
#     try:
#         cur = conn.cursor()
#         if success is None:
#             cur.execute(
#                 "UPDATE ble_jobs SET stage=%s, percent=%s, message=%s WHERE job_id=%s",
#                 (stage, int(percent), (message or "")[:255], job_id),
#             )
#         else:
#             cur.execute(
#                 "UPDATE ble_jobs SET stage=%s, percent=%s, message=%s, success=%s WHERE job_id=%s",
#                 (stage, int(percent), (message or "")[:255], 1 if success else 0, job_id),
#             )
#         conn.commit()
#         cur.close()
#     finally:
#         conn.close()
#
#
# def set_job_hex(job_id: str, hex_data: str) -> bool:
#     _ensure_table()
#     conn = get_connection()
#     try:
#         cur = conn.cursor()
#         cur.execute(
#             "UPDATE ble_jobs SET hex_data=%s, "
#             "stage=IF(stage IN ('pending_scan','connected','waiting_hex'),'pending_scan',stage), "
#             "message=IF(stage IN ('pending_scan','connected','waiting_hex'),'Hex ready',message) "
#             "WHERE job_id=%s",
#             (hex_data or "", job_id),
#         )
#         conn.commit()
#         ok = cur.rowcount > 0
#         cur.close()
#         return ok
#     finally:
#         conn.close()
#
#
# def get_pending_jobs() -> List[dict]:
#     _ensure_table()
#     conn = get_connection()
#     try:
#         cur = conn.cursor()
#         cur.execute(
#             "SELECT job_id, token_id, product_id, stage, percent, message, "
#             "CHAR_LENGTH(hex_data) AS hex_len "
#             "FROM ble_jobs WHERE stage IN ('pending_scan','queued','connecting') "
#             "ORDER BY created_at"
#         )
#         out = [_row_to_job(cur, r) for r in cur.fetchall()]
#         cur.close()
#         return out
#     finally:
#         conn.close()
#
#
# def get_next_job() -> Optional[dict]:
#     """
#     Atomically claim the oldest waiting job. Safe with multiple workers/ESPs:
#     the UPDATE only succeeds for one caller (rowcount == 1).
#     Jobs stuck in connecting/connected for > STALE_AFTER_SECONDS are re-queued.
#     """
#     _ensure_table()
#     conn = get_connection()
#     try:
#         cur = conn.cursor()
#
#         # Re-queue jobs the ESP claimed but never finished (crash, lost report).
#         cur.execute(
#             "UPDATE ble_jobs SET stage='pending_scan', message='Re-queued (stale)' "
#             "WHERE stage IN (%s,%s) AND updated_at < (NOW() - INTERVAL %s SECOND)",
#             (*_STALE_STAGES, STALE_AFTER_SECONDS),
#         )
#         conn.commit()
#
#         for _ in range(5):
#             cur.execute(
#                 "SELECT job_id, token_id, product_id FROM ble_jobs "
#                 "WHERE stage IN ('pending_scan','queued') AND token_id <> '' "
#                 "ORDER BY created_at LIMIT 1"
#             )
#             row = cur.fetchone()
#             if not row:
#                 return None
#             job_id, token_id, product_id = row
#
#             cur.execute(
#                 "UPDATE ble_jobs SET stage='connecting', percent=20, message=%s "
#                 "WHERE job_id=%s AND stage IN ('pending_scan','queued')",
#                 (f"Scanning {token_id}", job_id),
#             )
#             conn.commit()
#             if cur.rowcount == 1:
#                 return {
#                     "job_id": job_id,
#                     "token_id": token_id,
#                     "product_id": product_id,
#                     "action": "scan_connect",
#                     "stage": "connecting",
#                     "message": f"Scanning {token_id}",
#                 }
#             # someone else claimed it first -> try the next one
#         return None
#     finally:
#         conn.close()
#
#
# def clear_old_jobs(keep_last: int = 200) -> None:
#     _ensure_table()
#     conn = get_connection()
#     try:
#         cur = conn.cursor()
#         cur.execute(
#             "DELETE FROM ble_jobs WHERE stage IN ('done','failed') AND job_id NOT IN ("
#             " SELECT job_id FROM (SELECT job_id FROM ble_jobs WHERE stage IN ('done','failed') "
#             " ORDER BY created_at DESC LIMIT %s) t)",
#             (int(keep_last),),
#         )
#         conn.commit()
#         cur.close()
#     finally:
#         conn.close()
#
#
# def dump_jobs_summary() -> List[Dict[str, Any]]:
#     _ensure_table()
#     conn = get_connection()
#     try:
#         cur = conn.cursor()
#         cur.execute(
#             "SELECT job_id, token_id, stage, percent, message, success, "
#             "CHAR_LENGTH(hex_data) AS hex_len FROM ble_jobs ORDER BY created_at DESC LIMIT 100"
#         )
#         out = [_row_to_job(cur, r) for r in cur.fetchall()]
#         cur.close()
#         return out
#     finally:
#         conn.close()


"""
MySQL-backed BLE job queue.

Replaces the old in-memory dict, which lost jobs on restart and was invisible
between uvicorn/gunicorn workers (POST /send-hex in worker A, GET /next-job in
worker B -> ESP always saw "no job").
"""
from __future__ import annotations

import uuid
from typing import Any, Dict, List, Optional

from app.services.database import get_connection

# Jobs stuck in these stages longer than this are offered to the ESP again.
STALE_AFTER_SECONDS = 300  # a full 3.68" BLE transfer takes ~2 min
_STALE_STAGES = ("connecting", "connected")

_table_ready = False


def _ensure_table() -> None:
    global _table_ready
    if _table_ready:
        return
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS ble_jobs (
                job_id      VARCHAR(16)  NOT NULL PRIMARY KEY,
                token_id    VARCHAR(64)  NOT NULL,
                product_id  INT          NULL,
                hex_data    LONGTEXT     NULL,
                stage       VARCHAR(32)  NOT NULL DEFAULT 'pending_scan',
                percent     INT          NOT NULL DEFAULT 0,
                message     VARCHAR(255) NOT NULL DEFAULT '',
                success     TINYINT(1)   NULL,
                created_at  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
                                         ON UPDATE CURRENT_TIMESTAMP,
                KEY idx_stage (stage, created_at)
            )
            """
        )
        conn.commit()
        cur.close()
        _table_ready = True
    finally:
        conn.close()


def _row_to_job(cur, row) -> dict:
    job = dict(zip([c[0] for c in cur.description], row))
    if job.get("success") is not None:
        job["success"] = bool(job["success"])
    return job


def create_job(
    token_id: str,
    hex_data: str = "",
    product_id: Optional[int] = None,
) -> str:
    _ensure_table()
    job_id = str(uuid.uuid4())[:8]
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO ble_jobs (job_id, token_id, product_id, hex_data, stage, percent, message) "
            "VALUES (%s,%s,%s,%s,'pending_scan',0,'Queued')",
            ((job_id), (token_id or "").strip(), product_id, hex_data or ""),
        )
        conn.commit()
        cur.close()
    finally:
        conn.close()
    return job_id


def get_job(job_id: str) -> Optional[dict]:
    if not job_id:
        return None
    _ensure_table()
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM ble_jobs WHERE job_id=%s", (job_id,))
        row = cur.fetchone()
        job = _row_to_job(cur, row) if row else None
        cur.close()
        return job
    finally:
        conn.close()


def update_job(
    job_id: str,
    stage: str,
    percent: int,
    message: str,
    success: Optional[bool] = None,
) -> None:
    _ensure_table()
    conn = get_connection()
    try:
        cur = conn.cursor()
        if success is None:
            cur.execute(
                "UPDATE ble_jobs SET stage=%s, percent=%s, message=%s WHERE job_id=%s",
                (stage, int(percent), (message or "")[:255], job_id),
            )
        else:
            cur.execute(
                "UPDATE ble_jobs SET stage=%s, percent=%s, message=%s, success=%s WHERE job_id=%s",
                (stage, int(percent), (message or "")[:255], 1 if success else 0, job_id),
            )
        conn.commit()
        cur.close()
    finally:
        conn.close()


def set_job_hex(job_id: str, hex_data: str) -> bool:
    _ensure_table()
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "UPDATE ble_jobs SET hex_data=%s, "
            "stage=IF(stage IN ('pending_scan','connected','waiting_hex'),'pending_scan',stage), "
            "message=IF(stage IN ('pending_scan','connected','waiting_hex'),'Hex ready',message) "
            "WHERE job_id=%s",
            (hex_data or "", job_id),
        )
        conn.commit()
        ok = cur.rowcount > 0
        cur.close()
        return ok
    finally:
        conn.close()


def get_pending_jobs() -> List[dict]:
    _ensure_table()
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT job_id, token_id, product_id, stage, percent, message, "
            "CHAR_LENGTH(hex_data) AS hex_len "
            "FROM ble_jobs WHERE stage IN ('pending_scan','queued','connecting') "
            "ORDER BY created_at"
        )
        out = [_row_to_job(cur, r) for r in cur.fetchall()]
        cur.close()
        return out
    finally:
        conn.close()


def get_next_job() -> Optional[dict]:
    """
    Atomically claim the oldest waiting job. Safe with multiple workers/ESPs:
    the UPDATE only succeeds for one caller (rowcount == 1).
    Jobs stuck in connecting/connected for > STALE_AFTER_SECONDS are re-queued.
    """
    _ensure_table()
    conn = get_connection()
    try:
        cur = conn.cursor()

        # Re-queue jobs the ESP claimed but never finished (crash, lost report).
        cur.execute(
            "UPDATE ble_jobs SET stage='pending_scan', message='Re-queued (stale)' "
            "WHERE stage IN (%s,%s) AND updated_at < (NOW() - INTERVAL %s SECOND)",
            (*_STALE_STAGES, STALE_AFTER_SECONDS),
        )
        conn.commit()

        for _ in range(5):
            cur.execute(
                "SELECT job_id, token_id, product_id FROM ble_jobs "
                "WHERE stage IN ('pending_scan','queued') AND token_id <> '' "
                "ORDER BY created_at LIMIT 1"
            )
            row = cur.fetchone()
            if not row:
                return None
            job_id, token_id, product_id = row

            cur.execute(
                "UPDATE ble_jobs SET stage='connecting', percent=20, message=%s "
                "WHERE job_id=%s AND stage IN ('pending_scan','queued')",
                (f"Scanning {token_id}", job_id),
            )
            conn.commit()
            if cur.rowcount == 1:
                return {
                    "job_id": job_id,
                    "token_id": token_id,
                    "product_id": product_id,
                    "action": "scan_connect",
                    "stage": "connecting",
                    "message": f"Scanning {token_id}",
                }
            # someone else claimed it first -> try the next one
        return None
    finally:
        conn.close()


def clear_old_jobs(keep_last: int = 200) -> None:
    _ensure_table()
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "DELETE FROM ble_jobs WHERE stage IN ('done','failed') AND job_id NOT IN ("
            " SELECT job_id FROM (SELECT job_id FROM ble_jobs WHERE stage IN ('done','failed') "
            " ORDER BY created_at DESC LIMIT %s) t)",
            (int(keep_last),),
        )
        conn.commit()
        cur.close()
    finally:
        conn.close()


def dump_jobs_summary() -> List[Dict[str, Any]]:
    _ensure_table()
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT job_id, token_id, stage, percent, message, success, "
            "CHAR_LENGTH(hex_data) AS hex_len FROM ble_jobs ORDER BY created_at DESC LIMIT 100"
        )
        out = [_row_to_job(cur, r) for r in cur.fetchall()]
        cur.close()
        return out
    finally:
        conn.close()