# # from __future__ import annotations
# #
# # import uuid
# # from typing import Dict, Optional, List
# # from datetime import datetime
# #
# # jobs: Dict[str, dict] = {}
# #
# #
# # def create_job(token_id: str, hex_data: str = "", product_id: Optional[int] = None) -> str:
# #     job_id = str(uuid.uuid4())[:8]
# #     jobs[job_id] = {
# #         "job_id": job_id,
# #         "token_id": token_id,
# #         "hex_data": hex_data,
# #         "product_id": product_id,
# #         "stage": "pending_scan",      # pending_scan → connecting → connected → sending → done / failed
# #         "percent": 0,
# #         "message": "Waiting for ESP to scan",
# #         "success": None,
# #         "created_at": datetime.utcnow().isoformat(),
# #         "updated_at": datetime.utcnow().isoformat(),
# #     }
# #     return job_id
# #
# #
# # def update_job(
# #     job_id: str,
# #     stage: str,
# #     percent: int = None,
# #     message: str = None,
# #     success: Optional[bool] = None,
# # ):
# #     if job_id not in jobs:
# #         return
# #
# #     job = jobs[job_id]
# #     job["stage"] = stage
# #     job["updated_at"] = datetime.utcnow().isoformat()
# #
# #     if percent is not None:
# #         job["percent"] = percent
# #     if message is not None:
# #         job["message"] = message
# #     if success is not None:
# #         job["success"] = success
# #
# #     if stage in ("done", "failed"):
# #         print(f"[BLE] {stage} token={job.get('token_id')} — {job.get('message')}", flush=True)
# #
# #
# # def get_job(job_id: str) -> Optional[dict]:
# #     return jobs.get(job_id)
# #
# #
# # def get_pending_jobs() -> List[dict]:
# #     """ESP calls this to get jobs that need scanning"""
# #     return [
# #         {
# #             "job_id": j["job_id"],
# #             "token_id": j["token_id"],
# #             "stage": j["stage"],
# #         }
# #         for j in jobs.values()
# #         if j["stage"] in ("pending_scan", "connecting")
# #     ]
# #
# #
# # # def get_next_job() -> Optional[dict]:
# # #     """Get one next job for ESP"""
# # #     for j in jobs.values():
# # #         if j["stage"] == "pending_scan":
# # #             return {
# # #                 "job_id": j["job_id"],
# # #                 "token_id": j["token_id"],
# # #                 "action": "scan_connect",
# # #             }
# # #     return None
# #
# #
# # def get_next_job() -> Optional[dict]:
# #     """Get one next job for ESP and mark it assigned."""
# #     for j in jobs.values():
# #         if j["stage"] != "pending_scan":
# #             continue
# #
# #         j["stage"] = "connecting"
# #         j["percent"] = 10
# #         j["message"] = "Assigned to ESP"
# #         j["updated_at"] = datetime.utcnow().isoformat()
# #
# #         return {
# #             "job_id": j["job_id"],
# #             "token_id": j["token_id"],
# #             "action": "scan_connect",
# #         }
# #     return None
# #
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
# # #     esp_id: str = "",
# # # ) -> str:
# # #     job_id = str(uuid.uuid4())[:8]
# # #     jobs[job_id] = {
# # #         "job_id": job_id,
# # #         "token_id": token_id,
# # #         "esp_id": (esp_id or "").strip(),
# # #         "hex_data": hex_data,
# # #         "product_id": product_id,
# # #         "stage": "pending_scan",  # pending_scan → connecting → connected → sending → done / failed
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
# # #             f"[BLE] {stage} token={job.get('token_id')} esp={job.get('esp_id')} — {job.get('message')}",
# # #             flush=True,
# # #         )
# # #
# # #
# # # def get_job(job_id: str) -> Optional[dict]:
# # #     return jobs.get(job_id)
# # #
# # #
# # # def get_pending_jobs(esp_id: Optional[str] = None) -> List[dict]:
# # #     """ESP calls this to get jobs that need scanning (optionally filtered by esp_id)"""
# # #     esp_id = (esp_id or "").strip()
# # #     out: List[dict] = []
# # #
# # #     for j in jobs.values():
# # #         if j["stage"] not in ("pending_scan", "connecting"):
# # #             continue
# # #         if esp_id and (j.get("esp_id") or "").strip() != esp_id:
# # #             continue
# # #
# # #         out.append(
# # #             {
# # #                 "job_id": j["job_id"],
# # #                 "token_id": j["token_id"],
# # #                 "esp_id": j.get("esp_id") or "",
# # #                 "stage": j["stage"],
# # #             }
# # #         )
# # #
# # #     return out
# # #
# # #
# # # def get_next_job(esp_id: Optional[str] = None) -> Optional[dict]:
# # #     """
# # #     Get one next job for ESP.
# # #     If esp_id is provided, only return a job for that ESP.
# # #     """
# # #     esp_id = (esp_id or "").strip()
# # #
# # #     for j in jobs.values():
# # #         if j["stage"] != "pending_scan":
# # #             continue
# # #         if esp_id and (j.get("esp_id") or "").strip() != esp_id:
# # #             continue
# # #
# # #         # mark assigned so other ESPs don't take the same job
# # #         j["stage"] = "connecting"
# # #         j["percent"] = 10
# # #         j["message"] = "Assigned to ESP"
# # #         j["updated_at"] = datetime.utcnow().isoformat()
# # #
# # #         return {
# # #             "job_id": j["job_id"],
# # #             "token_id": j["token_id"],
# # #             "esp_id": j.get("esp_id") or "",
# # #             "action": "scan_connect",
# # #         }
# # #
# # #     return None
#
#
# from __future__ import annotations
#
# import uuid
# from typing import Dict, Optional, List
# from datetime import datetime
#
# jobs: Dict[str, dict] = {}
#
#
# def create_job(
#     token_id: str,
#     hex_data: str = "",
#     product_id: Optional[int] = None,
# ) -> str:
#     job_id = str(uuid.uuid4())[:8]
#     jobs[job_id] = {
#         "job_id": job_id,
#         "token_id": token_id,
#         "hex_data": hex_data,
#         "product_id": product_id,
#         "stage": "pending_scan",
#         "percent": 0,
#         "message": "Waiting for ESP to scan",
#         "success": None,
#         "created_at": datetime.utcnow().isoformat(),
#         "updated_at": datetime.utcnow().isoformat(),
#     }
#     return job_id
#
#
# def update_job(
#     job_id: str,
#     stage: str,
#     percent: int = None,
#     message: str = None,
#     success: Optional[bool] = None,
# ):
#     if job_id not in jobs:
#         return
#
#     job = jobs[job_id]
#     job["stage"] = stage
#     job["updated_at"] = datetime.utcnow().isoformat()
#
#     if percent is not None:
#         job["percent"] = percent
#     if message is not None:
#         job["message"] = message
#     if success is not None:
#         job["success"] = success
#
#     if stage in ("done", "failed"):
#         print(
#             f"[BLE] {stage} token={job.get('token_id')} — {job.get('message')}",
#             flush=True,
#         )
#
#
# def get_job(job_id: str) -> Optional[dict]:
#     return jobs.get(job_id)
#
#
# def get_pending_jobs() -> List[dict]:
#     return [
#         {
#             "job_id": j["job_id"],
#             "token_id": j["token_id"],
#             "stage": j["stage"],
#         }
#         for j in jobs.values()
#         if j["stage"] in ("pending_scan", "connecting")
#     ]
#
#
# def get_next_job() -> Optional[dict]:
#     for j in jobs.values():
#         if j["stage"] != "pending_scan":
#             continue
#
#         j["stage"] = "connecting"
#         j["percent"] = 10
#         j["message"] = "Assigned to ESP"
#         j["updated_at"] = datetime.utcnow().isoformat()
#
#         return {
#             "job_id": j["job_id"],
#             "token_id": j["token_id"],
#             "action": "scan_connect",
#         }
#     return None


from __future__ import annotations

import uuid
from typing import Dict, Optional, List, Any

# In-memory job store (process lifetime)
jobs: Dict[str, dict] = {}


def create_job(
    token_id: str,
    hex_data: str = "",
    product_id: Optional[int] = None,
) -> str:
    """
    Create a new BLE job for ESP/Pi worker.
    hex_data should be ASCII hex digits for ESP stream decoder
    (or empty until attach, depending on flow).
    """
    job_id = str(uuid.uuid4())[:8]
    jobs[job_id] = {
        "job_id": job_id,
        "token_id": (token_id or "").strip(),
        "hex_data": hex_data or "",
        "product_id": product_id,
        "stage": "pending_scan",
        "percent": 0,
        "message": "Queued",
        "success": None,
    }
    return job_id


def get_job(job_id: str) -> Optional[dict]:
    if not job_id:
        return None
    return jobs.get(job_id)


def update_job(
    job_id: str,
    stage: str,
    percent: int,
    message: str,
    success: Optional[bool] = None,
) -> None:
    job = jobs.get(job_id)
    if not job:
        return

    job["stage"] = stage
    job["percent"] = int(percent)
    job["message"] = message or ""

    if success is not None:
        job["success"] = bool(success)


def set_job_hex(job_id: str, hex_data: str) -> bool:
    """Optional helper if hex is attached later."""
    job = jobs.get(job_id)
    if not job:
        return False
    job["hex_data"] = hex_data or ""
    if job.get("stage") in ("pending_scan", "connected", "waiting_hex"):
        job["stage"] = "pending_scan"
        job["message"] = "Hex ready"
    return True


def get_pending_jobs() -> List[dict]:
    """
    Jobs waiting for ESP to pick up.
    Returns small dicts (no huge hex dump in list).
    """
    out: List[dict] = []
    for job in jobs.values():
        stage = job.get("stage")
        if stage in ("pending_scan", "queued", "connecting"):
            out.append(
                {
                    "job_id": job.get("job_id"),
                    "token_id": job.get("token_id"),
                    "product_id": job.get("product_id"),
                    "stage": stage,
                    "percent": job.get("percent", 0),
                    "message": job.get("message", ""),
                    "hex_len": len(job.get("hex_data") or ""),
                }
            )
    return out


# def get_next_job() -> Optional[dict]:
#     """
#     Return next job for ESP:
#     - stage pending_scan / queued
#     - has token_id
#     Marks job as connecting so another ESP doesn't grab the same one forever.
#     """
#     for job_id, job in list(jobs.items()):
#         stage = job.get("stage")
#         token_id = (job.get("token_id") or "").strip()
#         if not token_id:
#             continue
#
#         if stage in ("pending_scan", "queued"):
#             # claim it
#             job["stage"] = "connecting"
#             job["percent"] = 20
#             job["message"] = f"Scanning {token_id}"
#
#             return {
#                 "job_id": job.get("job_id"),
#                 "token_id": token_id,
#                 "product_id": job.get("product_id"),
#                 "action": "scan_connect",
#                 "stage": job.get("stage"),
#                 "message": job.get("message"),
#             }
#
#     return None


def get_next_job() -> Optional[dict]:
    """
    Return the next pending job.
    Do not change its stage during polling.
    """
    for job_id, job in list(jobs.items()):
        stage = job.get("stage")
        token_id = (job.get("token_id") or "").strip()

        if not token_id:
            continue

        if stage in ("pending_scan", "queued"):
            return {
                "job_id": job_id,
                "token_id": token_id,
                "product_id": job.get("product_id"),
                "action": "scan_connect",
                "stage": stage,
                "message": job.get("message", "Queued"),
            }

    return None


def clear_old_jobs(keep_last: int = 200) -> None:
    """Optional cleanup to avoid unbounded memory growth."""
    if len(jobs) <= keep_last:
        return

    # keep newest by insertion order (dict preserves order in Py3.7+)
    ids = list(jobs.keys())
    drop = ids[:-keep_last]
    for jid in drop:
        stage = jobs[jid].get("stage")
        if stage in ("done", "failed"):
            jobs.pop(jid, None)


def dump_jobs_summary() -> List[Dict[str, Any]]:
    """Debug helper."""
    rows = []
    for job in jobs.values():
        rows.append(
            {
                "job_id": job.get("job_id"),
                "token_id": job.get("token_id"),
                "stage": job.get("stage"),
                "percent": job.get("percent"),
                "success": job.get("success"),
                "hex_len": len(job.get("hex_data") or ""),
                "message": job.get("message"),
            }
        )
    return rows