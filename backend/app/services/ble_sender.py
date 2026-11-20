# from __future__ import annotations
#
# import uuid
# from typing import Dict, Optional, List
# from datetime import datetime
#
# jobs: Dict[str, dict] = {}
#
#
# def create_job(token_id: str, hex_data: str = "", product_id: Optional[int] = None) -> str:
#     job_id = str(uuid.uuid4())[:8]
#     jobs[job_id] = {
#         "job_id": job_id,
#         "token_id": token_id,
#         "hex_data": hex_data,
#         "product_id": product_id,
#         "stage": "pending_scan",      # pending_scan → connecting → connected → sending → done / failed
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
#         print(f"[BLE] {stage} token={job.get('token_id')} — {job.get('message')}", flush=True)
#
#
# def get_job(job_id: str) -> Optional[dict]:
#     return jobs.get(job_id)
#
#
# def get_pending_jobs() -> List[dict]:
#     """ESP calls this to get jobs that need scanning"""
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
#     """Get one next job for ESP"""
#     for j in jobs.values():
#         if j["stage"] == "pending_scan":
#             return {
#                 "job_id": j["job_id"],
#                 "token_id": j["token_id"],
#                 "action": "scan_connect",
#             }
#     return None


#last old
from __future__ import annotations

import uuid
from typing import Dict, Optional, List
from datetime import datetime

jobs: Dict[str, dict] = {}


def create_job(
    token_id: str,
    hex_data: str = "",
    product_id: Optional[int] = None,
    esp_id: str = "",
) -> str:
    job_id = str(uuid.uuid4())[:8]
    jobs[job_id] = {
        "job_id": job_id,
        "token_id": token_id,
        "esp_id": (esp_id or "").strip(),
        "hex_data": hex_data,
        "product_id": product_id,
        "stage": "pending_scan",  # pending_scan → connecting → connected → sending → done / failed
        "percent": 0,
        "message": "Waiting for ESP to scan",
        "success": None,
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat(),
    }
    return job_id


def update_job(
    job_id: str,
    stage: str,
    percent: int = None,
    message: str = None,
    success: Optional[bool] = None,
):
    if job_id not in jobs:
        return

    job = jobs[job_id]
    job["stage"] = stage
    job["updated_at"] = datetime.utcnow().isoformat()

    if percent is not None:
        job["percent"] = percent
    if message is not None:
        job["message"] = message
    if success is not None:
        job["success"] = success

    if stage in ("done", "failed"):
        print(
            f"[BLE] {stage} token={job.get('token_id')} esp={job.get('esp_id')} — {job.get('message')}",
            flush=True,
        )


def get_job(job_id: str) -> Optional[dict]:
    return jobs.get(job_id)


def get_pending_jobs(esp_id: Optional[str] = None) -> List[dict]:
    """ESP calls this to get jobs that need scanning (optionally filtered by esp_id)"""
    esp_id = (esp_id or "").strip()
    out: List[dict] = []

    for j in jobs.values():
        if j["stage"] not in ("pending_scan", "connecting"):
            continue
        if esp_id and (j.get("esp_id") or "").strip() != esp_id:
            continue

        out.append(
            {
                "job_id": j["job_id"],
                "token_id": j["token_id"],
                "esp_id": j.get("esp_id") or "",
                "stage": j["stage"],
            }
        )

    return out


def get_next_job(esp_id: Optional[str] = None) -> Optional[dict]:
    """
    Get one next job for ESP.
    If esp_id is provided, only return a job for that ESP.
    """
    esp_id = (esp_id or "").strip()

    for j in jobs.values():
        if j["stage"] != "pending_scan":
            continue
        if esp_id and (j.get("esp_id") or "").strip() != esp_id:
            continue

        # mark assigned so other ESPs don't take the same job
        j["stage"] = "connecting"
        j["percent"] = 10
        j["message"] = "Assigned to ESP"
        j["updated_at"] = datetime.utcnow().isoformat()

        return {
            "job_id": j["job_id"],
            "token_id": j["token_id"],
            "esp_id": j.get("esp_id") or "",
            "action": "scan_connect",
        }

    return None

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
#     esp_id: str = "",
# ) -> str:
#     job_id = str(uuid.uuid4())[:8]
#     jobs[job_id] = {
#         "job_id": job_id,
#         "token_id": token_id,
#         "esp_id": (esp_id or "").strip(),
#         "hex_data": hex_data,
#         "product_id": product_id,
#         "stage": "pending_scan",  # pending_scan → connecting → connected → sending → done / failed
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
#             f"[BLE] {stage} token={job.get('token_id')} esp={job.get('esp_id')} — {job.get('message')}",
#             flush=True,
#         )
#
#
# def get_job(job_id: str) -> Optional[dict]:
#     return jobs.get(job_id)
#
#
# def get_pending_jobs(esp_id: Optional[str] = None) -> List[dict]:
#     """Return jobs that need scanning (optionally filtered by esp_id)."""
#     esp_id = (esp_id or "").strip()
#     out: List[dict] = []
#
#     for j in jobs.values():
#         if j["stage"] not in ("pending_scan", "connecting"):
#             continue
#         if esp_id and (j.get("esp_id") or "").strip() != esp_id:
#             continue
#
#         out.append(
#             {
#                 "job_id": j["job_id"],
#                 "token_id": j["token_id"],
#                 "esp_id": j.get("esp_id") or "",
#                 "stage": j["stage"],
#             }
#         )
#
#     return out
#
#
# def get_next_job(esp_id: Optional[str] = None) -> Optional[dict]:
#     """
#     Get one next job for ESP.
#     If esp_id is provided, only return a job for that ESP.
#     Marks job as connecting so other ESPs don't take it.
#     """
#     esp_id = (esp_id or "").strip()
#
#     for j in jobs.values():
#         if j["stage"] != "pending_scan":
#             continue
#         if esp_id and (j.get("esp_id") or "").strip() != esp_id:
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
#             "esp_id": j.get("esp_id") or "",
#             "action": "scan_connect",
#         }
#
#     return None