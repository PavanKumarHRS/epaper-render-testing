# from __future__ import annotations

# import asyncio
# import uuid
# import traceback
# from typing import Dict, Optional

# jobs: Dict[str, dict] = {}
# _ble_lock = asyncio.Lock()

# try:
#     from bleak import BleakScanner, BleakClient

#     BLEAK_OK = True
#     BLEAK_IMPORT_ERROR = ""
# except Exception as e:
#     BLEAK_OK = False
#     BLEAK_IMPORT_ERROR = str(e)

# UART_WRITE_UUID = "6e400002-b5a3-f393-e0a9-e50e24dcca9e"

# ALLOWED_SUFFIXES = ("D", "L", "N", "H")

# # === Faster / more aggressive settings ===
# SCAN_WINDOW = 2.2
# SCAN_ATTEMPTS = 2
# CHUNK_SIZE = 180
# PAUSE_AFTER_CONNECT = 0.45
# STABLE_WINDOW_BEFORE_SEND = 0.40
# PAUSE_BETWEEN_WRITES = 0.0015
# CONNECT_TIMEOUT = 9                 # was 15 → fail faster
# MAX_CONNECT_RETRIES = 3
# REFRESH_PAYLOAD = b"REFRESH"
# REFRESH_RETRIES = 3
# REFRESH_RETRY_DELAY = 0.25
# POST_REFRESH_WAIT = 0.8
# POST_DISCONNECT_COOLDOWN = 0.9
# MAX_WRITE_RETRIES = 4
# RETRY_DELAY_BASE = 0.06


# def create_job(token_id: str) -> str:
#     job_id = str(uuid.uuid4())[:8]
#     jobs[job_id] = {
#         "job_id": job_id,
#         "token_id": token_id,
#         "stage": "queued",
#         "percent": 0,
#         "message": "Queued",
#         "success": None,
#     }
#     return job_id


# def update_job(
#     job_id: str,
#     stage: str,
#     percent: int,
#     message: str,
#     success: Optional[bool] = None,
# ):
#     if job_id not in jobs:
#         return
#     jobs[job_id].update(
#         {
#             "stage": stage,
#             "percent": percent,
#             "message": message,
#             "success": success,
#         }
#     )
#     if stage in ("done", "failed"):
#         print(
#             f"[BLE] {stage} token={jobs[job_id].get('token_id')} — {message}",
#             flush=True,
#         )


# def get_job(job_id: str):
#     return jobs.get(job_id)


# def _norm(s: Optional[str]) -> str:
#     return (s or "").strip().upper()


# def _allowed_names(display_id: str) -> set:
#     base = _norm(display_id)
#     names = {base}
#     for sfx in ALLOWED_SUFFIXES:
#         names.add(f"{base}{sfx}")
#     return names


# def _name_matches(device_name: Optional[str], display_id: str) -> bool:
#     if not device_name or not display_id:
#         return False
#     return _norm(device_name) in _allowed_names(display_id)


# def _pick_device(devices, display_id: str):
#     base = _norm(display_id)
#     exact = None
#     suffix_hit = None
#     allowed = _allowed_names(display_id)

#     for d in devices:
#         name = getattr(d, "name", None)
#         if not name:
#             continue
#         n = _norm(name)
#         if n == base:
#             exact = d
#             break
#         if n in allowed and suffix_hit is None:
#             suffix_hit = d

#     return exact or suffix_hit


# async def ble_wait_for_device(display_id: str, job_id: Optional[str] = None):
#     """Scan for device. Returns BLEDevice or None."""
#     print(f"[BLE] Scanning {display_id}…", flush=True)
#     if job_id:
#         update_job(job_id, "scanning", 10, f"Scanning for {display_id}")

#     for attempt in range(1, SCAN_ATTEMPTS + 1):
#         if job_id:
#             update_job(
#                 job_id,
#                 "scanning",
#                 5 + attempt * 10,
#                 f"Scan {attempt}/{SCAN_ATTEMPTS}…",
#             )

#         try:
#             devices = await BleakScanner.discover(timeout=SCAN_WINDOW)
#         except Exception as e:
#             print(f"[BLE] scan error: {e}", flush=True)
#             devices = []

#         found = _pick_device(devices, display_id)
#         if found is not None and _name_matches(
#             getattr(found, "name", None), display_id
#         ):
#             print(f"[BLE] Found {found.name} ({found.address})", flush=True)
#             if job_id:
#                 update_job(job_id, "scanning", 30, f"Found {found.name}")
#             return found

#         if attempt < SCAN_ATTEMPTS:
#             await asyncio.sleep(0.2)

#     print(f"[BLE] Not found: {display_id}", flush=True)
#     return None


# async def _write_with_retries(
#     client: "BleakClient", payload: bytes, response: bool = False
# ):
#     last_err = None
#     for attempt in range(1, MAX_WRITE_RETRIES + 1):
#         if not client.is_connected:
#             raise ConnectionError("Not connected during write")
#         try:
#             await client.write_gatt_char(
#                 UART_WRITE_UUID, payload, response=response
#             )
#             return
#         except Exception as e:
#             last_err = e
#             if not client.is_connected:
#                 raise ConnectionError(f"Disconnected during write ({e})")
#             if attempt < MAX_WRITE_RETRIES:
#                 await asyncio.sleep(RETRY_DELAY_BASE * (2 ** (attempt - 1)))
#                 continue
#             print(f"[BLE] write failed after {attempt} tries: {e}", flush=True)
#             raise
#     if last_err:
#         raise last_err


# async def write_chunks(
#     client: "BleakClient", data: bytes, job_id: Optional[str] = None
# ):
#     total = len(data)
#     if total == 0:
#         return

#     chunks = [data[i : i + CHUNK_SIZE] for i in range(0, total, CHUNK_SIZE)]
#     n = len(chunks)
#     print(f"[BLE] Sending {total} bytes ({n} chunks)", flush=True)

#     sent = 0
#     if job_id:
#         update_job(job_id, "sending", 70, f"Sending 0/{total} bytes...")

#     for i, chunk in enumerate(chunks):
#         if not client.is_connected:
#             raise ConnectionError(f"Disconnected at chunk {i + 1}/{n}")
#         await _write_with_retries(client, chunk, response=False)
#         sent += len(chunk)
#         if job_id and ((i + 1) % 25 == 0 or (i + 1) == n):
#             pct = 70 + int((sent / total) * 20)
#             update_job(
#                 job_id,
#                 "sending",
#                 min(pct, 90),
#                 f"Sending {sent}/{total} bytes...",
#             )
#         await asyncio.sleep(PAUSE_BETWEEN_WRITES)

#     await asyncio.sleep(0.10)
#     print("[BLE] Transfer complete", flush=True)

#     for r in range(1, REFRESH_RETRIES + 1):
#         try:
#             await _write_with_retries(client, REFRESH_PAYLOAD, response=True)
#             print("[BLE] REFRESH sent", flush=True)
#             break
#         except Exception as e:
#             if r == REFRESH_RETRIES:
#                 try:
#                     await _write_with_retries(
#                         client, REFRESH_PAYLOAD, response=False
#                     )
#                     print("[BLE] REFRESH sent (no-response)", flush=True)
#                     break
#                 except Exception:
#                     print(f"[BLE] REFRESH failed: {e}", flush=True)
#                     raise
#             await asyncio.sleep(REFRESH_RETRY_DELAY)

#     await asyncio.sleep(POST_REFRESH_WAIT)


# async def send_hex_to_device(
#     job_id: Optional[str],
#     token_id: str,
#     hex_bytes: bytes,
# ) -> dict:
#     async with _ble_lock:
#         return await _send_hex_unlocked(job_id, token_id, hex_bytes)


# async def _send_hex_unlocked(
#     job_id: Optional[str],
#     token_id: str,
#     hex_bytes: bytes,
# ) -> dict:
#     client: Optional[BleakClient] = None
#     result = {
#         "success": False,
#         "message": "Unknown error",
#         "token_id": token_id,
#         "mac": None,
#         "bytes": len(hex_bytes) if hex_bytes else 0,
#     }

#     try:
#         if job_id:
#             update_job(job_id, "scanning", 5, f"Starting for {token_id}...")

#         if not BLEAK_OK:
#             msg = f"Bleak not available: {BLEAK_IMPORT_ERROR}"
#             if job_id:
#                 update_job(job_id, "failed", 100, msg, False)
#             result["message"] = msg
#             return result

#         if not hex_bytes:
#             msg = "Empty payload"
#             if job_id:
#                 update_job(job_id, "failed", 100, msg, False)
#             result["message"] = msg
#             return result

#         device = await ble_wait_for_device(token_id, job_id)
#         if device is None:
#             msg = f"Device {token_id} not found"
#             if job_id:
#                 update_job(job_id, "failed", 100, msg, False)
#             result["message"] = msg
#             return result

#         if not _name_matches(getattr(device, "name", None), token_id):
#             msg = f"Wrong device identity: {getattr(device, 'name', None)}"
#             if job_id:
#                 update_job(job_id, "failed", 100, msg, False)
#             result["message"] = msg
#             return result

#         result["mac"] = device.address
#         last_err = None

#         for attempt in range(1, MAX_CONNECT_RETRIES + 1):
#             try:
#                 if job_id:
#                     update_job(
#                         job_id,
#                         "connecting",
#                         40 + attempt * 7,
#                         f"Connect attempt {attempt}/{MAX_CONNECT_RETRIES}",
#                     )
#                 print(
#                     f"[BLE] Connecting {token_id} (try {attempt})…",
#                     flush=True,
#                 )

#                 # Rescan only on later attempts
#                 if attempt > 1:
#                     await asyncio.sleep(0.5)
#                     device = await ble_wait_for_device(token_id, job_id)
#                     if device is None:
#                         last_err = RuntimeError("not found on retry scan")
#                         print(
#                             f"[BLE] Connect failed try {attempt}: "
#                             "not found on rescan",
#                             flush=True,
#                         )
#                         continue
#                     result["mac"] = device.address

#                 client = BleakClient(device.address, timeout=CONNECT_TIMEOUT)

#                 await asyncio.wait_for(
#                     client.connect(), timeout=CONNECT_TIMEOUT
#                 )

#                 if not client.is_connected:
#                     raise RuntimeError("connect returned but not connected")

#                 # Fast service discovery check (max ~1.2 seconds)
#                 services_ready = False
#                 for _ in range(12):
#                     try:
#                         if client.services is not None and len(list(client.services)) > 0:
#                             services_ready = True
#                             break
#                     except Exception:
#                         pass
#                     await asyncio.sleep(0.1)

#                 if not services_ready:
#                     try:
#                         await asyncio.wait_for(client.get_services(), timeout=1.5)
#                     except Exception:
#                         pass

#                 if client.is_connected:
#                     print("[BLE] Connected", flush=True)
#                     last_err = None
#                     break

#                 client = None

#             except Exception as e:
#                 last_err = e
#                 err_s = str(e).strip() or type(e).__name__
#                 print(
#                     f"[BLE] Connect failed try {attempt}: {err_s}",
#                     flush=True,
#                 )
#                 if client is not None:
#                     try:
#                         if client.is_connected:
#                             await client.disconnect()
#                     except Exception:
#                         pass
#                 client = None
#                 if attempt < MAX_CONNECT_RETRIES:
#                     await asyncio.sleep(0.7)

#         if client is None or not client.is_connected:
#             msg = f"Connect failed for {token_id}"
#             if last_err is not None:
#                 msg += f" ({last_err})"
#             if job_id:
#                 update_job(job_id, "failed", 100, msg, False)
#             result["message"] = msg
#             return result

#         if job_id:
#             update_job(job_id, "connected", 55, f"Connected to {token_id}")

#         await asyncio.sleep(PAUSE_AFTER_CONNECT)
#         await asyncio.sleep(STABLE_WINDOW_BEFORE_SEND)

#         if job_id:
#             update_job(
#                 job_id,
#                 "sending",
#                 65,
#                 f"Preparing write ({len(hex_bytes)} bytes)...",
#             )

#         await write_chunks(client, hex_bytes, job_id)

#         msg = f"Sent successfully to {token_id}"
#         if job_id:
#             update_job(job_id, "done", 100, msg, True)

#         result["success"] = True
#         result["message"] = msg
#         return result

#     except Exception as e:
#         traceback.print_exc()
#         err = str(e).strip() or type(e).__name__
#         msg = f"BLE error: {err}"
#         if job_id:
#             update_job(job_id, "failed", 100, msg, False)
#         result["message"] = msg
#         return result

#     finally:
#         if client is not None:
#             try:
#                 if client.is_connected:
#                     await client.disconnect()
#                     print("[BLE] Disconnected", flush=True)
#             except Exception:
#                 pass
#             await asyncio.sleep(POST_DISCONNECT_COOLDOWN)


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

from __future__ import annotations

import uuid
from typing import Dict, Optional, List
from datetime import datetime

jobs: Dict[str, dict] = {}


def create_job(token_id: str, product_id: Optional[int] = None) -> str:
    job_id = str(uuid.uuid4())[:8]
    jobs[job_id] = {
        "job_id": job_id,
        "token_id": token_id,
        "product_id": product_id,
        "hex_data": None,                    # will be added later
        "stage": "pending_scan",             # pending_scan → connecting → connected → waiting_hex → sending → done/failed
        "percent": 0,
        "message": "Waiting for Pi to scan",
        "success": None,
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat(),
    }
    return job_id


def update_job(
    job_id: str,
    stage: str = None,
    percent: int = None,
    message: str = None,
    success: Optional[bool] = None,
    hex_data: str = None,
):
    if job_id not in jobs:
        return

    job = jobs[job_id]
    job["updated_at"] = datetime.utcnow().isoformat()

    if stage is not None:
        job["stage"] = stage
    if percent is not None:
        job["percent"] = percent
    if message is not None:
        job["message"] = message
    if success is not None:
        job["success"] = success
    if hex_data is not None:
        job["hex_data"] = hex_data

    if stage in ("done", "failed"):
        print(f"[BLE] {stage} token={job.get('token_id')} — {job.get('message')}", flush=True)


def get_job(job_id: str) -> Optional[dict]:
    return jobs.get(job_id)


def get_next_job() -> Optional[dict]:
    """Pi calls this to get next device to scan"""
    for j in jobs.values():
        if j["stage"] == "pending_scan":
            # mark as connecting so other Pis don't take it
            j["stage"] = "connecting"
            j["message"] = "Pi is scanning..."
            j["updated_at"] = datetime.utcnow().isoformat()
            return {
                "job_id": j["job_id"],
                "token_id": j["token_id"],
                "action": "scan_connect",
            }
    return None


def get_pending_jobs() -> List[dict]:
    return [
        {
            "job_id": j["job_id"],
            "token_id": j["token_id"],
            "stage": j["stage"],
        }
        for j in jobs.values()
        if j["stage"] in ("pending_scan", "connecting", "connected", "waiting_hex")
    ]