# import asyncio
# import time
# import uuid
# import traceback
# from typing import Dict, Optional, List, Any
#
# jobs: Dict[str, dict] = {}
#
# try:
#     from bleak import BleakScanner, BleakClient
#     BLEAK_OK = True
#     BLEAK_IMPORT_ERROR = ""
# except Exception as e:
#     BLEAK_OK = False
#     BLEAK_IMPORT_ERROR = str(e)
#
# # Nordic UART (same as Flask / Android)
# UART_WRITE_UUID = "6e400002-b5a3-f393-e0a9-e50e24dcca9e"
# UART_NOTIFY_UUID = "6e400003-b5a3-f393-e0a9-e50e24dcca9e"
#
# # --- Flask-aligned scan ---
# BLE_SCAN_TIMEOUT = 20.0
# BLE_SCAN_POLL = 0.2
# ALLOWED_SUFFIXES = ("D", "L", "N", "H")
#
# # --- Flask-aligned send ---
# CHUNK_SIZE = 180
# PAUSE_AFTER_CONNECT = 0.5
# STABLE_WINDOW_BEFORE_SEND = 0.8
# PAUSE_BETWEEN_WRITES = 0.0005
# KEEPALIVE_INTERVAL = 2.0
# KEEPALIVE_PAYLOAD = b"\x00"
# MAX_CONNECT_RETRIES = 3
# CONNECT_TIMEOUT = 25.0
# REFRESH_PAYLOAD = b"REFRESH"
# REFRESH_RETRIES = 4
# REFRESH_RETRY_DELAY = 0.3
# DATA_WRITE_RESPONSE = False  # Flask type "command"
# MAX_TRANSIENT_ATT_RETRIES = 8
# TRANSIENT_BACKOFF_BASE = 0.08
# MAX_WRITE_RETRIES = 5
# RETRY_DELAY_BASE = 0.08
#
#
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
#     print(f"[BLE] job created {job_id} token={token_id}", flush=True)
#     return job_id
#
#
# def update_job(
#     job_id: str,
#     stage: str,
#     percent: int,
#     message: str,
#     success: Optional[bool] = None,
# ):
#     if job_id in jobs:
#         jobs[job_id].update(
#             {
#                 "stage": stage,
#                 "percent": percent,
#                 "message": message,
#                 "success": success,
#             }
#         )
#         print(f"[BLE {job_id}] {stage} {percent}% — {message}", flush=True)
#
#
# def get_job(job_id: str):
#     return jobs.get(job_id)
#
#
# def _norm(s: Optional[str]) -> str:
#     return (s or "").strip().upper()
#
#
# def _allowed_names(display_id: str) -> set:
#     base = _norm(display_id)
#     names = {base}
#     for s in ALLOWED_SUFFIXES:
#         names.add(f"{base}{s}")
#     return names
#
#
# def _name_matches(device_name: Optional[str], display_id: str) -> bool:
#     if not device_name or not display_id:
#         return False
#     return _norm(device_name) in _allowed_names(display_id)
#
#
# def _device_label(device) -> str:
#     return getattr(device, "name", None) or getattr(device, "address", "?")
#
#
# # ---------------------------------------------------------------------------
# # SCAN
# # ---------------------------------------------------------------------------
#
# async def _discover_once(timeout: float = 3.0) -> List[Any]:
#     try:
#         return await BleakScanner.discover(timeout=timeout)
#     except Exception as e:
#         print(f"[BLE] discover error: {e!r}", flush=True)
#         return []
#
#
# def _pick_from_list(devices: List[Any], display_id: str):
#     """Prefer exact name, then suffix (D/L/N/H)."""
#     base = _norm(display_id)
#     exact = None
#     suffix_hit = None
#
#     for d in devices:
#         name = getattr(d, "name", None)
#         if not name:
#             continue
#         n = _norm(name)
#         if n == base:
#             exact = d
#             break
#         if n in _allowed_names(display_id) and suffix_hit is None:
#             suffix_hit = d
#
#     return exact or suffix_hit
#
#
# async def ble_wait_for_device(display_id: str, job_id: str):
#     """
#     Flask-style:
#       1) short discover
#       2) poll up to BLE_SCAN_TIMEOUT
#       3) suffix fallback D/L/N/H
#     """
#     update_job(job_id, "scanning", 10, f"Looking for {display_id}...")
#
#     # STAGE 1 — quick
#     update_job(job_id, "scanning", 12, f"Quick scan for {display_id}...")
#     devices = await _discover_once(timeout=2.5)
#     found = _pick_from_list(devices, display_id)
#     if found is not None and _name_matches(getattr(found, "name", None), display_id):
#         label = _device_label(found)
#         update_job(job_id, "scanning", 30, f"Found (quick): {label}")
#         print(f"[BLE] STAGE1 found {label} ({found.address})", flush=True)
#         return found
#
#     # STAGE 2 — discovery loop
#     update_job(job_id, "scanning", 15, f"Scanning for {display_id}...")
#     end_time = time.time() + BLE_SCAN_TIMEOUT
#     last_log = 0.0
#
#     while time.time() < end_time:
#         devices = await _discover_once(timeout=1.5)
#         found = _pick_from_list(devices, display_id)
#
#         if found is not None and _name_matches(getattr(found, "name", None), display_id):
#             name = getattr(found, "name", None)
#             elapsed = BLE_SCAN_TIMEOUT - (end_time - time.time())
#             update_job(job_id, "scanning", 30, f"Found: {name or found.address}")
#             print(
#                 f"[BLE] STAGE2 found after {elapsed:.1f}s: {name} ({found.address})",
#                 flush=True,
#             )
#             return found
#
#         now = time.time()
#         if now - last_log >= 1.0:
#             left = max(0, end_time - now)
#             pct = 15 + int(min(14, (BLE_SCAN_TIMEOUT - left) / BLE_SCAN_TIMEOUT * 14))
#             update_job(job_id, "scanning", pct, f"Still scanning for {display_id}...")
#             last_log = now
#
#         await asyncio.sleep(BLE_SCAN_POLL)
#
#     # Explicit suffix pass
#     update_job(job_id, "scanning", 28, f"Suffix fallback for {display_id}...")
#     devices = await _discover_once(timeout=3.0)
#     for letter in ALLOWED_SUFFIXES:
#         fallback = f"{display_id}{letter}"
#         for d in devices:
#             name = getattr(d, "name", None)
#             if name and _norm(name) == _norm(fallback):
#                 if _name_matches(name, display_id):
#                     update_job(job_id, "scanning", 30, f"Found fallback: {name}")
#                     print(f"[BLE] fallback {fallback} -> {d.address}", flush=True)
#                     return d
#
#     print(f"[BLE] Device {display_id} not found after scan", flush=True)
#     return None
#
#
# # ---------------------------------------------------------------------------
# # WRITE
# # ---------------------------------------------------------------------------
#
# async def _write_with_retries(client, char, payload: bytes, response: bool = False):
#     attempt = 0
#     last_err = None
#     limit = max(MAX_TRANSIENT_ATT_RETRIES, MAX_WRITE_RETRIES)
#
#     while attempt < limit:
#         attempt += 1
#         if not client.is_connected:
#             raise ConnectionError("Not connected during write")
#         try:
#             await client.write_gatt_char(char, payload, response=response)
#             return
#         except Exception as e:
#             last_err = e
#             msg = str(e).lower()
#             print(f"[BLE] write attempt {attempt} failed: {e}", flush=True)
#
#             if not client.is_connected:
#                 await asyncio.sleep(0.15)
#                 if not client.is_connected:
#                     raise ConnectionError(f"Disconnected during write ({e})")
#
#             transient = (
#                 "unlikely" in msg
#                 or "0x0e" in msg
#                 or "att error" in msg
#                 or "busy" in msg
#                 or "timeout" in msg
#             )
#             if transient:
#                 await asyncio.sleep(TRANSIENT_BACKOFF_BASE * attempt)
#                 continue
#             if attempt < MAX_WRITE_RETRIES:
#                 await asyncio.sleep(RETRY_DELAY_BASE * (2 ** (attempt - 1)))
#                 continue
#             raise
#
#     if last_err:
#         raise last_err
#
#
# async def _keepalive_task(client, write_char, stop_event: asyncio.Event):
#     try:
#         while not stop_event.is_set() and client.is_connected:
#             try:
#                 await client.write_gatt_char(
#                     write_char, KEEPALIVE_PAYLOAD, response=False
#                 )
#             except Exception:
#                 pass
#             try:
#                 await asyncio.wait_for(stop_event.wait(), timeout=KEEPALIVE_INTERVAL)
#             except asyncio.TimeoutError:
#                 pass
#     except asyncio.CancelledError:
#         return
#
#
# async def write_chunks_flask_style(client, data: bytes, job_id: str):
#     total = len(data)
#     if total == 0:
#         return
#
#     chunks = [data[i : i + CHUNK_SIZE] for i in range(0, total, CHUNK_SIZE)]
#     n = len(chunks)
#     print(
#         f"[BLE] {n} chunks x {CHUNK_SIZE}, total={total} bytes "
#         f"(response={DATA_WRITE_RESPONSE})",
#         flush=True,
#     )
#
#     stop_ka = asyncio.Event()
#     ka_task = asyncio.create_task(
#         _keepalive_task(client, UART_WRITE_UUID, stop_ka)
#     )
#
#     try:
#         sent = 0
#         update_job(job_id, "sending", 70, f"Sending 0/{total} bytes...")
#
#         for i, chunk in enumerate(chunks):
#             if not client.is_connected:
#                 raise ConnectionError(f"Disconnected at chunk {i + 1}/{n}")
#
#             await _write_with_retries(
#                 client,
#                 UART_WRITE_UUID,
#                 chunk,
#                 response=DATA_WRITE_RESPONSE,
#             )
#             sent += len(chunk)
#             pct = 70 + int((sent / total) * 20)
#             if (i + 1) % 25 == 0 or (i + 1) == n:
#                 update_job(
#                     job_id,
#                     "sending",
#                     min(pct, 90),
#                     f"Sending {sent}/{total} bytes (chunk {i + 1}/{n})...",
#                 )
#             await asyncio.sleep(PAUSE_BETWEEN_WRITES)
#
#         await asyncio.sleep(0.1)
#         update_job(job_id, "sending", 92, "Sending REFRESH...")
#
#         for r in range(1, REFRESH_RETRIES + 1):
#             try:
#                 await _write_with_retries(
#                     client, UART_WRITE_UUID, REFRESH_PAYLOAD, response=True
#                 )
#                 print(f"[BLE] REFRESH ok attempt {r}", flush=True)
#                 break
#             except Exception as e:
#                 print(f"[BLE] REFRESH fail {r}: {e}", flush=True)
#                 if r == REFRESH_RETRIES:
#                     raise
#                 await asyncio.sleep(REFRESH_RETRY_DELAY)
#
#     finally:
#         stop_ka.set()
#         ka_task.cancel()
#         try:
#             await ka_task
#         except asyncio.CancelledError:
#             pass
#         except Exception:
#             pass
#
#
# # ---------------------------------------------------------------------------
# # MAIN
# # ---------------------------------------------------------------------------
#
# async def send_hex_to_device(job_id: str, token_id: str, hex_bytes: bytes):
#     """
#     Receive ASCII start#...2A...#end as bytes (len ~43212 for 3.52").
#     Scan → connect → chunked writes (command) → REFRESH (request) → disconnect
#     """
#     client = None
#     try:
#         update_job(job_id, "scanning", 5, f"Starting for {token_id}...")
#
#         if not BLEAK_OK:
#             update_job(
#                 job_id,
#                 "failed",
#                 100,
#                 f"Bleak not available: {BLEAK_IMPORT_ERROR}",
#                 False,
#             )
#             return
#
#         if not hex_bytes:
#             update_job(job_id, "failed", 100, "Empty payload", False)
#             return
#
#         print(
#             f"[BLE] send payload len={len(hex_bytes)} "
#             f"head={hex_bytes[:16]!r} tail={hex_bytes[-8]!r}",
#             flush=True,
#         )
#
#         device = await ble_wait_for_device(token_id, job_id)
#         if device is None:
#             update_job(job_id, "failed", 100, f"Device {token_id} not found", False)
#             return
#
#         if not _name_matches(getattr(device, "name", None), token_id):
#             update_job(
#                 job_id,
#                 "failed",
#                 100,
#                 f"Wrong device identity: {getattr(device, 'name', None)}",
#                 False,
#             )
#             return
#
#         address = device.address
#         last_err = None
#
#         for attempt in range(1, MAX_CONNECT_RETRIES + 1):
#             try:
#                 update_job(
#                     job_id,
#                     "connecting",
#                     40 + attempt * 3,
#                     f"Connect attempt {attempt}/{MAX_CONNECT_RETRIES} to {token_id}...",
#                 )
#                 target = device if attempt == 1 else address
#                 client = BleakClient(target, timeout=CONNECT_TIMEOUT)
#                 await asyncio.wait_for(client.connect(), timeout=CONNECT_TIMEOUT)
#                 if client.is_connected:
#                     break
#                 client = None
#             except Exception as e:
#                 last_err = e
#                 print(f"[BLE] Connect attempt {attempt} failed: {e!r}", flush=True)
#                 try:
#                     if client is not None and client.is_connected:
#                         await client.disconnect()
#                 except Exception:
#                     pass
#                 client = None
#                 if attempt < MAX_CONNECT_RETRIES:
#                     update_job(job_id, "scanning", 20, "Re-scan before retry...")
#                     device = await ble_wait_for_device(token_id, job_id)
#                     if device is not None:
#                         address = device.address
#                     await asyncio.sleep(1.0)
#
#         if client is None or not client.is_connected:
#             msg = f"Connect failed for {token_id}"
#             if last_err is not None:
#                 err = str(last_err).strip() or type(last_err).__name__
#                 msg += f" ({err})"
#             update_job(job_id, "failed", 100, msg, False)
#             return
#
#         update_job(job_id, "connected", 55, f"Connected to {token_id}")
#         await asyncio.sleep(PAUSE_AFTER_CONNECT)
#
#         update_job(job_id, "connected", 60, "Waiting services...")
#         await asyncio.sleep(0.4)
#
#         update_job(
#             job_id,
#             "sending",
#             65,
#             f"Preparing write ({len(hex_bytes)} bytes)...",
#         )
#         await write_chunks_flask_style(client, hex_bytes, job_id)
#
#         update_job(job_id, "done", 100, f"Sent successfully to {token_id}", True)
#
#     except Exception as e:
#         traceback.print_exc()
#         err = str(e).strip() or type(e).__name__
#         update_job(job_id, "failed", 100, f"BLE error: {err}", False)
#     finally:
#         if client is not None:
#             try:
#                 if client.is_connected:
#                     await client.disconnect()
#             except Exception:
#                 pass
#
#


# import asyncio
# import time
# import uuid
# import traceback
# from typing import Dict, Optional, List, Any
#
# jobs: Dict[str, dict] = {}
#
# try:
#     from bleak import BleakScanner, BleakClient
#     BLEAK_OK = True
#     BLEAK_IMPORT_ERROR = ""
# except Exception as e:
#     BLEAK_OK = False
#     BLEAK_IMPORT_ERROR = str(e)
#
# UART_WRITE_UUID = "6e400002-b5a3-f393-e0a9-e50e24dcca9e"
# UART_NOTIFY_UUID = "6e400003-b5a3-f393-e0a9-e50e24dcca9e"
#
# BLE_SCAN_TIMEOUT = 20.0
# BLE_SCAN_POLL = 0.2
# ALLOWED_SUFFIXES = ("D", "L", "N", "H")
#
# CHUNK_SIZE = 180
# PAUSE_AFTER_CONNECT = 0.5
# STABLE_WINDOW_BEFORE_SEND = 0.8
# PAUSE_BETWEEN_WRITES = 0.0005
# KEEPALIVE_INTERVAL = 2.0
# KEEPALIVE_PAYLOAD = b"\x00"
# MAX_CONNECT_RETRIES = 2          # was 3; production: max 2
# CONNECT_TIMEOUT = 20.0           # was 25; required 20.0
# REFRESH_PAYLOAD = b"REFRESH"
# REFRESH_RETRIES = 4
# REFRESH_RETRY_DELAY = 0.3
# DATA_WRITE_RESPONSE = False
# MAX_TRANSIENT_ATT_RETRIES = 8
# TRANSIENT_BACKOFF_BASE = 0.08
# MAX_WRITE_RETRIES = 5
# RETRY_DELAY_BASE = 0.08
#
#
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
#     print(f"[BLE] job created {job_id} token={token_id}", flush=True)
#     return job_id
#
#
# def update_job(
#     job_id: str,
#     stage: str,
#     percent: int,
#     message: str,
#     success: Optional[bool] = None,
# ):
#     if job_id in jobs:
#         jobs[job_id].update(
#             {
#                 "stage": stage,
#                 "percent": percent,
#                 "message": message,
#                 "success": success,
#             }
#         )
#         # Keep internal stages for optional debug; avoid noisy percent spam
#         if stage in ("done", "failed") or percent in (0, 100):
#             print(f"[BLE {job_id}] {stage} — {message}", flush=True)
#
#
# def get_job(job_id: str):
#     return jobs.get(job_id)
#
#
# def _norm(s: Optional[str]) -> str:
#     return (s or "").strip().upper()
#
#
# def _allowed_names(display_id: str) -> set:
#     base = _norm(display_id)
#     names = {base}
#     for s in ALLOWED_SUFFIXES:
#         names.add(f"{base}{s}")
#     return names
#
#
# def _name_matches(device_name: Optional[str], display_id: str) -> bool:
#     if not device_name or not display_id:
#         return False
#     return _norm(device_name) in _allowed_names(display_id)
#
#
# def _device_label(device) -> str:
#     return getattr(device, "name", None) or getattr(device, "address", "?")
#
#
# # ---------------------------------------------------------------------------
# # SCAN
# # ---------------------------------------------------------------------------
#
# async def _discover_once(timeout: float = 3.0) -> List[Any]:
#     try:
#         return await BleakScanner.discover(timeout=timeout)
#     except Exception as e:
#         print(f"[BLE] discover error: {e!r}", flush=True)
#         return []
#
#
# def _pick_from_list(devices: List[Any], display_id: str):
#     base = _norm(display_id)
#     exact = None
#     suffix_hit = None
#
#     for d in devices:
#         name = getattr(d, "name", None)
#         if not name:
#             continue
#         n = _norm(name)
#         if n == base:
#             exact = d
#             break
#         if n in _allowed_names(display_id) and suffix_hit is None:
#             suffix_hit = d
#
#     return exact or suffix_hit
#
#
# async def ble_wait_for_device(display_id: str, job_id: Optional[str] = None):
#     """
#     Scan by name (token_id). Returns BLEDevice or None.
#     No hardcoded MAC.
#     """
#     print(f"[BLE] Scanning for {display_id}", flush=True)
#     if job_id:
#         update_job(job_id, "scanning", 10, f"Scanning for {display_id}")
#
#     devices = await _discover_once(timeout=2.5)
#     found = _pick_from_list(devices, display_id)
#     if found is not None and _name_matches(getattr(found, "name", None), display_id):
#         print(f"[BLE] Found {getattr(found, 'name', display_id)}", flush=True)
#         print(f"[BLE] MAC: {found.address}", flush=True)
#         if job_id:
#             update_job(job_id, "scanning", 30, f"Found {_device_label(found)}")
#         return found
#
#     end_time = time.time() + BLE_SCAN_TIMEOUT
#     while time.time() < end_time:
#         devices = await _discover_once(timeout=1.5)
#         found = _pick_from_list(devices, display_id)
#         if found is not None and _name_matches(getattr(found, "name", None), display_id):
#             print(f"[BLE] Found {getattr(found, 'name', display_id)}", flush=True)
#             print(f"[BLE] MAC: {found.address}", flush=True)
#             if job_id:
#                 update_job(job_id, "scanning", 30, f"Found {_device_label(found)}")
#             return found
#         await asyncio.sleep(BLE_SCAN_POLL)
#
#     devices = await _discover_once(timeout=3.0)
#     for letter in ALLOWED_SUFFIXES:
#         fallback = f"{display_id}{letter}"
#         for d in devices:
#             name = getattr(d, "name", None)
#             if name and _norm(name) == _norm(fallback):
#                 if _name_matches(name, display_id):
#                     print(f"[BLE] Found {name}", flush=True)
#                     print(f"[BLE] MAC: {d.address}", flush=True)
#                     if job_id:
#                         update_job(job_id, "scanning", 30, f"Found fallback: {name}")
#                     return d
#
#     print(f"[BLE] Device {display_id} not found after scan", flush=True)
#     return None
#
#
# # ---------------------------------------------------------------------------
# # WRITE
# # ---------------------------------------------------------------------------
#
# async def _write_with_retries(client, char, payload: bytes, response: bool = False):
#     attempt = 0
#     last_err = None
#     limit = max(MAX_TRANSIENT_ATT_RETRIES, MAX_WRITE_RETRIES)
#
#     while attempt < limit:
#         attempt += 1
#         if not client.is_connected:
#             raise ConnectionError("Not connected during write")
#         try:
#             await client.write_gatt_char(char, payload, response=response)
#             return
#         except Exception as e:
#             last_err = e
#             msg = str(e).lower()
#             print(f"[BLE] write attempt {attempt} failed: {e}", flush=True)
#
#             if not client.is_connected:
#                 await asyncio.sleep(0.15)
#                 if not client.is_connected:
#                     raise ConnectionError(f"Disconnected during write ({e})")
#
#             transient = (
#                 "unlikely" in msg
#                 or "0x0e" in msg
#                 or "att error" in msg
#                 or "busy" in msg
#                 or "timeout" in msg
#             )
#             if transient:
#                 await asyncio.sleep(TRANSIENT_BACKOFF_BASE * attempt)
#                 continue
#             if attempt < MAX_WRITE_RETRIES:
#                 await asyncio.sleep(RETRY_DELAY_BASE * (2 ** (attempt - 1)))
#                 continue
#             raise
#
#     if last_err:
#         raise last_err
#
#
# async def _keepalive_task(client, write_char, stop_event: asyncio.Event):
#     try:
#         while not stop_event.is_set() and client.is_connected:
#             try:
#                 await client.write_gatt_char(
#                     write_char, KEEPALIVE_PAYLOAD, response=False
#                 )
#             except Exception:
#                 pass
#             try:
#                 await asyncio.wait_for(stop_event.wait(), timeout=KEEPALIVE_INTERVAL)
#             except asyncio.TimeoutError:
#                 pass
#     except asyncio.CancelledError:
#         return
#
#
# async def write_chunks_flask_style(client, data: bytes, job_id: Optional[str] = None):
#     total = len(data)
#     if total == 0:
#         return
#
#     chunks = [data[i : i + CHUNK_SIZE] for i in range(0, total, CHUNK_SIZE)]
#     n = len(chunks)
#     print(f"[BLE] Sending {total} bytes", flush=True)
#
#     stop_ka = asyncio.Event()
#     ka_task = asyncio.create_task(
#         _keepalive_task(client, UART_WRITE_UUID, stop_ka)
#     )
#
#     try:
#         sent = 0
#         if job_id:
#             update_job(job_id, "sending", 70, f"Sending 0/{total} bytes...")
#
#         for i, chunk in enumerate(chunks):
#             if not client.is_connected:
#                 raise ConnectionError(f"Disconnected at chunk {i + 1}/{n}")
#
#             await _write_with_retries(
#                 client,
#                 UART_WRITE_UUID,
#                 chunk,
#                 response=DATA_WRITE_RESPONSE,
#             )
#             sent += len(chunk)
#             if job_id and ((i + 1) % 25 == 0 or (i + 1) == n):
#                 pct = 70 + int((sent / total) * 20)
#                 update_job(
#                     job_id,
#                     "sending",
#                     min(pct, 90),
#                     f"Sending {sent}/{total} bytes...",
#                 )
#             await asyncio.sleep(PAUSE_BETWEEN_WRITES)
#
#         await asyncio.sleep(0.1)
#         print("[BLE] Transfer complete", flush=True)
#
#         for r in range(1, REFRESH_RETRIES + 1):
#             try:
#                 await _write_with_retries(
#                     client, UART_WRITE_UUID, REFRESH_PAYLOAD, response=True
#                 )
#                 print("[BLE] REFRESH sent", flush=True)
#                 break
#             except Exception as e:
#                 print(f"[BLE] REFRESH fail {r}: {e}", flush=True)
#                 if r == REFRESH_RETRIES:
#                     raise
#                 await asyncio.sleep(REFRESH_RETRY_DELAY)
#
#     finally:
#         stop_ka.set()
#         ka_task.cancel()
#         try:
#             await ka_task
#         except asyncio.CancelledError:
#             pass
#         except Exception:
#             pass
#
#
# # ---------------------------------------------------------------------------
# # MAIN — awaitable; returns dict for HTTP response
# # ---------------------------------------------------------------------------
#
# async def send_hex_to_device(
#     job_id: Optional[str],
#     token_id: str,
#     hex_bytes: bytes,
# ) -> dict:
#     """
#     Scan by token name → BleakClient(device, timeout=20) → chunks → REFRESH → disconnect.
#     Returns { success, message, token_id, mac?, bytes? }.
#     """
#     client = None
#     mac = None
#     result = {
#         "success": False,
#         "message": "Unknown error",
#         "token_id": token_id,
#         "mac": None,
#         "bytes": len(hex_bytes) if hex_bytes else 0,
#     }
#
#     try:
#         if job_id:
#             update_job(job_id, "scanning", 5, f"Starting for {token_id}...")
#
#         if not BLEAK_OK:
#             msg = f"Bleak not available: {BLEAK_IMPORT_ERROR}"
#             if job_id:
#                 update_job(job_id, "failed", 100, msg, False)
#             result["message"] = msg
#             return result
#
#         if not hex_bytes:
#             msg = "Empty payload"
#             if job_id:
#                 update_job(job_id, "failed", 100, msg, False)
#             result["message"] = msg
#             return result
#
#         print(
#             f"[BLE] POST send-hex token={token_id!r} bytes={len(hex_bytes)}",
#             flush=True,
#         )
#         print(
#             f"[BLE] head={hex_bytes[:16]!r} tail={hex_bytes[-8:]!r}",
#             flush=True,
#         )
#
#         device = await ble_wait_for_device(token_id, job_id)
#         if device is None:
#             msg = f"Device {token_id} not found"
#             if job_id:
#                 update_job(job_id, "failed", 100, msg, False)
#             result["message"] = msg
#             return result
#
#         if not _name_matches(getattr(device, "name", None), token_id):
#             msg = f"Wrong device identity: {getattr(device, 'name', None)}"
#             if job_id:
#                 update_job(job_id, "failed", 100, msg, False)
#             result["message"] = msg
#             return result
#
#         mac = device.address
#         result["mac"] = mac
#         last_err = None
#
#         # Max 2 attempts; retry uses same BLEDevice / MAC (no forced rescan)
#         for attempt in range(1, MAX_CONNECT_RETRIES + 1):
#             try:
#                 print("[BLE] Connecting...", flush=True)
#                 if job_id:
#                     update_job(
#                         job_id,
#                         "connecting",
#                         40 + attempt * 5,
#                         f"Connect attempt {attempt}/{MAX_CONNECT_RETRIES}",
#                     )
#
#                 # Prefer BLEDevice object; on retry address string is ok
#                 target = device if attempt == 1 else (device or mac)
#                 client = BleakClient(target, timeout=CONNECT_TIMEOUT)
#                 await asyncio.wait_for(client.connect(), timeout=CONNECT_TIMEOUT)
#
#                 if client.is_connected:
#                     print("[BLE] Connected", flush=True)
#                     break
#
#                 client = None
#             except Exception as e:
#                 last_err = e
#                 print(f"[BLE] Connect attempt {attempt} failed: {e!r}", flush=True)
#                 try:
#                     if client is not None and client.is_connected:
#                         await client.disconnect()
#                 except Exception:
#                     pass
#                 client = None
#                 if attempt < MAX_CONNECT_RETRIES:
#                     await asyncio.sleep(0.5)
#
#         if client is None or not client.is_connected:
#             msg = f"Connect failed for {token_id}"
#             if last_err is not None:
#                 err = str(last_err).strip() or type(last_err).__name__
#                 msg += f" ({err})"
#             if job_id:
#                 update_job(job_id, "failed", 100, msg, False)
#             result["message"] = msg
#             return result
#
#         if job_id:
#             update_job(job_id, "connected", 55, f"Connected to {token_id}")
#
#         await asyncio.sleep(PAUSE_AFTER_CONNECT)
#         await asyncio.sleep(0.4)  # services settle / GATT ready
#         print("[BLE] GATT ready", flush=True)
#
#         if job_id:
#             update_job(
#                 job_id,
#                 "sending",
#                 65,
#                 f"Preparing write ({len(hex_bytes)} bytes)...",
#             )
#
#         await write_chunks_flask_style(client, hex_bytes, job_id)
#
#         msg = f"Sent successfully to {token_id}"
#         if job_id:
#             update_job(job_id, "done", 100, msg, True)
#
#         result["success"] = True
#         result["message"] = msg
#         return result
#
#     except Exception as e:
#         traceback.print_exc()
#         err = str(e).strip() or type(e).__name__
#         msg = f"BLE error: {err}"
#         if job_id:
#             update_job(job_id, "failed", 100, msg, False)
#         result["message"] = msg
#         return result
#
#     finally:
#         if client is not None:
#             try:
#                 if client.is_connected:
#                     await client.disconnect()
#                     print("[BLE] Disconnected", flush=True)
#             except Exception:
#                 pass


#debus
# """
# Production BLE sender for Raspberry Pi — Bleak + BlueZ.
# Scan by name → connect → chunked GATT write → REFRESH → disconnect.
# One transfer at a time.
# """
# from __future__ import annotations
#
# import asyncio
# import time
# import uuid
# import traceback
# from typing import Dict, Optional, Any
#
# jobs: Dict[str, dict] = {}
# _ble_lock = asyncio.Lock()
#
# try:
#     from bleak import BleakScanner, BleakClient
#     from bleak.exc import BleakError
#
#     BLEAK_OK = True
#     BLEAK_IMPORT_ERROR = ""
# except Exception as e:
#     BLEAK_OK = False
#     BLEAK_IMPORT_ERROR = str(e)
#
# UART_WRITE_UUID = "6e400002-b5a3-f393-e0a9-e50e24dcca9e"
#
# ALLOWED_SUFFIXES = ("D", "L", "N", "H")
#
# # Scan: 3 windows × 3s
# SCAN_WINDOW = 3.0
# SCAN_ATTEMPTS = 3
#
# CHUNK_SIZE = 180
# PAUSE_AFTER_CONNECT = 0.5
# STABLE_WINDOW_BEFORE_SEND = 0.6
# PAUSE_BETWEEN_WRITES = 0.002
# CONNECT_TIMEOUT = 20.0
# MAX_CONNECT_RETRIES = 2
# REFRESH_PAYLOAD = b"REFRESH"
# REFRESH_RETRIES = 4
# REFRESH_RETRY_DELAY = 0.3
# POST_REFRESH_WAIT = 1.0
# POST_DISCONNECT_COOLDOWN = 0.8
# MAX_WRITE_RETRIES = 5
# RETRY_DELAY_BASE = 0.08
#
#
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
#     print(f"[BLE] job created {job_id} token={token_id}", flush=True)
#     return job_id
#
#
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
#     if stage in ("done", "failed") or percent in (0, 100):
#         print(f"[BLE {job_id}] {stage} — {message}", flush=True)
#
#
# def get_job(job_id: str):
#     return jobs.get(job_id)
#
#
# def _norm(s: Optional[str]) -> str:
#     return (s or "").strip().upper()
#
#
# def _allowed_names(display_id: str) -> set:
#     base = _norm(display_id)
#     names = {base}
#     for sfx in ALLOWED_SUFFIXES:
#         names.add(f"{base}{sfx}")
#     return names
#
#
# def _name_matches(device_name: Optional[str], display_id: str) -> bool:
#     if not device_name or not display_id:
#         return False
#     return _norm(device_name) in _allowed_names(display_id)
#
#
# def _pick_device(devices, display_id: str):
#     base = _norm(display_id)
#     exact = None
#     suffix_hit = None
#     allowed = _allowed_names(display_id)
#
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
#
#     return exact or suffix_hit
#
#
# async def ble_wait_for_device(display_id: str, job_id: Optional[str] = None):
#     """
#     3 × 3s scan windows. Returns BLEDevice or None.
#     """
#     print(
#         f"[BLE] Scanning for {display_id} ({SCAN_ATTEMPTS}×{SCAN_WINDOW:.0f}s)",
#         flush=True,
#     )
#     if job_id:
#         update_job(job_id, "scanning", 10, f"Scanning for {display_id}")
#
#     for attempt in range(1, SCAN_ATTEMPTS + 1):
#         if job_id:
#             update_job(
#                 job_id,
#                 "scanning",
#                 5 + attempt * 8,
#                 f"Scan {attempt}/{SCAN_ATTEMPTS}…",
#             )
#         print(f"[BLE] Scan window {attempt}/{SCAN_ATTEMPTS}…", flush=True)
#
#         try:
#             devices = await BleakScanner.discover(timeout=SCAN_WINDOW)
#         except Exception as e:
#             print(f"[BLE] discover error: {e!r}", flush=True)
#             devices = []
#
#         found = _pick_device(devices, display_id)
#         if found is not None and _name_matches(getattr(found, "name", None), display_id):
#             print(f"[BLE] Found {found.name}", flush=True)
#             print(f"[BLE] MAC: {found.address}", flush=True)
#             if job_id:
#                 update_job(job_id, "scanning", 30, f"Found {found.name}")
#             return found
#
#         print(f"[BLE] Not found in window {attempt}", flush=True)
#         if attempt < SCAN_ATTEMPTS:
#             await asyncio.sleep(0.2)
#
#     print(
#         f"[BLE] Device {display_id} not found after "
#         f"{SCAN_ATTEMPTS}×{SCAN_WINDOW:.0f}s",
#         flush=True,
#     )
#     return None
#
#
# async def _write_with_retries(client: "BleakClient", payload: bytes, response: bool = False):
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
#             msg = str(e).lower()
#             print(f"[BLE] write attempt {attempt} failed: {e}", flush=True)
#             if not client.is_connected:
#                 raise ConnectionError(f"Disconnected during write ({e})")
#             if attempt < MAX_WRITE_RETRIES:
#                 await asyncio.sleep(RETRY_DELAY_BASE * (2 ** (attempt - 1)))
#                 continue
#             raise
#     if last_err:
#         raise last_err
#
#
# async def write_chunks(client: "BleakClient", data: bytes, job_id: Optional[str] = None):
#     total = len(data)
#     if total == 0:
#         return
#
#     chunks = [data[i : i + CHUNK_SIZE] for i in range(0, total, CHUNK_SIZE)]
#     n = len(chunks)
#     print(f"[BLE] Sending {total} bytes ({n} chunks)", flush=True)
#     print(f"[BLE] head={data[:16]!r} tail={data[-8:]!r}", flush=True)
#
#     sent = 0
#     if job_id:
#         update_job(job_id, "sending", 70, f"Sending 0/{total} bytes...")
#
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
#
#     await asyncio.sleep(0.12)
#     print("[BLE] Transfer complete", flush=True)
#
#     for r in range(1, REFRESH_RETRIES + 1):
#         try:
#             await _write_with_retries(client, REFRESH_PAYLOAD, response=True)
#             print("[BLE] REFRESH sent", flush=True)
#             break
#         except Exception as e:
#             print(f"[BLE] REFRESH fail {r}: {e}", flush=True)
#             if r == REFRESH_RETRIES:
#                 try:
#                     await _write_with_retries(
#                         client, REFRESH_PAYLOAD, response=False
#                     )
#                     print("[BLE] REFRESH sent (no-response fallback)", flush=True)
#                     break
#                 except Exception:
#                     raise
#             await asyncio.sleep(REFRESH_RETRY_DELAY)
#
#     await asyncio.sleep(POST_REFRESH_WAIT)
#
#
# async def send_hex_to_device(
#     job_id: Optional[str],
#     token_id: str,
#     hex_bytes: bytes,
# ) -> dict:
#     """One BLE session at a time."""
#     async with _ble_lock:
#         return await _send_hex_unlocked(job_id, token_id, hex_bytes)
#
#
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
#
#     try:
#         if job_id:
#             update_job(job_id, "scanning", 5, f"Starting for {token_id}...")
#
#         if not BLEAK_OK:
#             msg = f"Bleak not available: {BLEAK_IMPORT_ERROR}"
#             if job_id:
#                 update_job(job_id, "failed", 100, msg, False)
#             result["message"] = msg
#             return result
#
#         if not hex_bytes:
#             msg = "Empty payload"
#             if job_id:
#                 update_job(job_id, "failed", 100, msg, False)
#             result["message"] = msg
#             return result
#
#         print(
#             f"[BLE] POST send-hex token={token_id!r} "
#             f"bytes={len(hex_bytes)} (Bleak/BlueZ)",
#             flush=True,
#         )
#         print(
#             f"[BLE] head={hex_bytes[:16]!r} tail={hex_bytes[-8:]!r}",
#             flush=True,
#         )
#
#         device = await ble_wait_for_device(token_id, job_id)
#         if device is None:
#             msg = f"Device {token_id} not found"
#             if job_id:
#                 update_job(job_id, "failed", 100, msg, False)
#             result["message"] = msg
#             return result
#
#         if not _name_matches(getattr(device, "name", None), token_id):
#             msg = f"Wrong device identity: {getattr(device, 'name', None)}"
#             if job_id:
#                 update_job(job_id, "failed", 100, msg, False)
#             result["message"] = msg
#             return result
#
#         result["mac"] = device.address
#         last_err = None
#
#         for attempt in range(1, MAX_CONNECT_RETRIES + 1):
#             try:
#                 if job_id:
#                     update_job(
#                         job_id,
#                         "connecting",
#                         40 + attempt * 8,
#                         f"Connect attempt {attempt}/{MAX_CONNECT_RETRIES}",
#                     )
#                 print(f"[BLE] Connecting attempt {attempt}...", flush=True)
#
#                 client = BleakClient(
#                     device,
#                     timeout=CONNECT_TIMEOUT,
#                 )
#                 await asyncio.wait_for(
#                     client.connect(),
#                     timeout=CONNECT_TIMEOUT,
#                 )
#
#                 if client.is_connected:
#                     print("[BLE] Connected", flush=True)
#                     last_err = None
#                     break
#
#                 client = None
#             except Exception as e:
#                 last_err = e
#                 print(f"[BLE] Connect attempt {attempt} failed: {e!r}", flush=True)
#                 if client is not None:
#                     try:
#                         if client.is_connected:
#                             await client.disconnect()
#                     except Exception:
#                         pass
#                 client = None
#                 if attempt < MAX_CONNECT_RETRIES:
#                     await asyncio.sleep(0.6)
#
#         if client is None or not client.is_connected:
#             msg = f"Connect failed for {token_id}"
#             if last_err is not None:
#                 msg += f" ({last_err})"
#             if job_id:
#                 update_job(job_id, "failed", 100, msg, False)
#             result["message"] = msg
#             return result
#
#         if job_id:
#             update_job(job_id, "connected", 55, f"Connected to {token_id}")
#
#         await asyncio.sleep(PAUSE_AFTER_CONNECT)
#         await asyncio.sleep(STABLE_WINDOW_BEFORE_SEND)
#         print("[BLE] GATT ready", flush=True)
#
#         if job_id:
#             update_job(
#                 job_id,
#                 "sending",
#                 65,
#                 f"Preparing write ({len(hex_bytes)} bytes)...",
#             )
#
#         await write_chunks(client, hex_bytes, job_id)
#
#         msg = f"Sent successfully to {token_id}"
#         if job_id:
#             update_job(job_id, "done", 100, msg, True)
#
#         result["success"] = True
#         result["message"] = msg
#         return result
#
#     except Exception as e:
#         traceback.print_exc()
#         err = str(e).strip() or type(e).__name__
#         msg = f"BLE error: {err}"
#         if job_id:
#             update_job(job_id, "failed", 100, msg, False)
#         result["message"] = msg
#         return result
#
#     finally:
#         if client is not None:
#             try:
#                 if client.is_connected:
#                     await client.disconnect()
#                     print("[BLE] Disconnected", flush=True)
#             except Exception:
#                 pass
#             await asyncio.sleep(POST_DISCONNECT_COOLDOWN)


#wokring code
# """
# Production BLE sender for Raspberry Pi — Bleak + BlueZ.
# Scan 3×3s → connect (12s timeout, rescan on retry) → chunks → REFRESH → disconnect.
# One transfer at a time.
# """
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

# SCAN_WINDOW = 3.0
# SCAN_ATTEMPTS = 3

# CHUNK_SIZE = 180
# PAUSE_AFTER_CONNECT = 0.5
# STABLE_WINDOW_BEFORE_SEND = 0.6
# PAUSE_BETWEEN_WRITES = 0.002
# CONNECT_TIMEOUT = 10
# MAX_CONNECT_RETRIES = 2
# REFRESH_PAYLOAD = b"REFRESH"
# REFRESH_RETRIES = 4
# REFRESH_RETRY_DELAY = 0.3
# POST_REFRESH_WAIT = 1.0
# POST_DISCONNECT_COOLDOWN = 0.8
# MAX_WRITE_RETRIES = 5
# RETRY_DELAY_BASE = 0.08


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
#     """3 × 3s scan windows. Returns BLEDevice or None."""
#     print(f"[BLE] Scanning {display_id}…", flush=True)
#     if job_id:
#         update_job(job_id, "scanning", 10, f"Scanning for {display_id}")

#     for attempt in range(1, SCAN_ATTEMPTS + 1):
#         if job_id:
#             update_job(
#                 job_id,
#                 "scanning",
#                 5 + attempt * 8,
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

#     await asyncio.sleep(0.12)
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
#                     print("[BLE] REFRESH sent", flush=True)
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
#                         40 + attempt * 8,
#                         f"Connect attempt {attempt}/{MAX_CONNECT_RETRIES}",
#                     )
#                 print(
#                     f"[BLE] Connecting {token_id} (try {attempt})…",
#                     flush=True,
#                 )

#                 # Retry: fresh scan so BlueZ path is not stale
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

#                 client = BleakClient(device, timeout=CONNECT_TIMEOUT)
#                 await asyncio.wait_for(
#                     client.connect(), timeout=CONNECT_TIMEOUT
#                 )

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
#                     await asyncio.sleep(0.8)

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

# # === Tuned constants for Raspberry Pi + BlueZ ===
# SCAN_WINDOW = 2.5
# SCAN_ATTEMPTS = 2
# CHUNK_SIZE = 180
# PAUSE_AFTER_CONNECT = 0.8
# STABLE_WINDOW_BEFORE_SEND = 0.8
# PAUSE_BETWEEN_WRITES = 0.002
# CONNECT_TIMEOUT = 15
# MAX_CONNECT_RETRIES = 3
# REFRESH_PAYLOAD = b"REFRESH"
# REFRESH_RETRIES = 4
# REFRESH_RETRY_DELAY = 0.3
# POST_REFRESH_WAIT = 1.0
# POST_DISCONNECT_COOLDOWN = 1.2
# MAX_WRITE_RETRIES = 5
# RETRY_DELAY_BASE = 0.08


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
#             await asyncio.sleep(0.25)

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

#     await asyncio.sleep(0.12)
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

#                 # Only rescan on later attempts
#                 if attempt > 1:
#                     await asyncio.sleep(0.7)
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

#                 # Use address (cleaner for BlueZ on Raspberry Pi)
#                 client = BleakClient(device.address, timeout=CONNECT_TIMEOUT)

#                 await asyncio.wait_for(
#                     client.connect(), timeout=CONNECT_TIMEOUT
#                 )

#                 if not client.is_connected:
#                     raise RuntimeError("connect returned but not connected")

#                 # Wait for services to be resolved (critical on Pi/BlueZ)
#                 services_ready = False
#                 for _ in range(25):  # up to ~2.5 seconds
#                     try:
#                         if client.services is not None and len(list(client.services)) > 0:
#                             services_ready = True
#                             break
#                     except Exception:
#                         pass
#                     await asyncio.sleep(0.1)

#                 if not services_ready:
#                     try:
#                         await client.get_services()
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
#                     await asyncio.sleep(1.0)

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



from __future__ import annotations

import asyncio
import uuid
import traceback
from typing import Dict, Optional

jobs: Dict[str, dict] = {}
_ble_lock = asyncio.Lock()

try:
    from bleak import BleakScanner, BleakClient

    BLEAK_OK = True
    BLEAK_IMPORT_ERROR = ""
except Exception as e:
    BLEAK_OK = False
    BLEAK_IMPORT_ERROR = str(e)

UART_WRITE_UUID = "6e400002-b5a3-f393-e0a9-e50e24dcca9e"

ALLOWED_SUFFIXES = ("D", "L", "N", "H")

# === Faster / more aggressive settings ===
SCAN_WINDOW = 2.2
SCAN_ATTEMPTS = 2
CHUNK_SIZE = 180
PAUSE_AFTER_CONNECT = 0.45
STABLE_WINDOW_BEFORE_SEND = 0.40
PAUSE_BETWEEN_WRITES = 0.0015
CONNECT_TIMEOUT = 9                 # was 15 → fail faster
MAX_CONNECT_RETRIES = 3
REFRESH_PAYLOAD = b"REFRESH"
REFRESH_RETRIES = 3
REFRESH_RETRY_DELAY = 0.25
POST_REFRESH_WAIT = 0.8
POST_DISCONNECT_COOLDOWN = 0.9
MAX_WRITE_RETRIES = 4
RETRY_DELAY_BASE = 0.06


def create_job(token_id: str) -> str:
    job_id = str(uuid.uuid4())[:8]
    jobs[job_id] = {
        "job_id": job_id,
        "token_id": token_id,
        "stage": "queued",
        "percent": 0,
        "message": "Queued",
        "success": None,
    }
    return job_id


def update_job(
    job_id: str,
    stage: str,
    percent: int,
    message: str,
    success: Optional[bool] = None,
):
    if job_id not in jobs:
        return
    jobs[job_id].update(
        {
            "stage": stage,
            "percent": percent,
            "message": message,
            "success": success,
        }
    )
    if stage in ("done", "failed"):
        print(
            f"[BLE] {stage} token={jobs[job_id].get('token_id')} — {message}",
            flush=True,
        )


def get_job(job_id: str):
    return jobs.get(job_id)


def _norm(s: Optional[str]) -> str:
    return (s or "").strip().upper()


def _allowed_names(display_id: str) -> set:
    base = _norm(display_id)
    names = {base}
    for sfx in ALLOWED_SUFFIXES:
        names.add(f"{base}{sfx}")
    return names


def _name_matches(device_name: Optional[str], display_id: str) -> bool:
    if not device_name or not display_id:
        return False
    return _norm(device_name) in _allowed_names(display_id)


def _pick_device(devices, display_id: str):
    base = _norm(display_id)
    exact = None
    suffix_hit = None
    allowed = _allowed_names(display_id)

    for d in devices:
        name = getattr(d, "name", None)
        if not name:
            continue
        n = _norm(name)
        if n == base:
            exact = d
            break
        if n in allowed and suffix_hit is None:
            suffix_hit = d

    return exact or suffix_hit


async def ble_wait_for_device(display_id: str, job_id: Optional[str] = None):
    """Scan for device. Returns BLEDevice or None."""
    print(f"[BLE] Scanning {display_id}…", flush=True)
    if job_id:
        update_job(job_id, "scanning", 10, f"Scanning for {display_id}")

    for attempt in range(1, SCAN_ATTEMPTS + 1):
        if job_id:
            update_job(
                job_id,
                "scanning",
                5 + attempt * 10,
                f"Scan {attempt}/{SCAN_ATTEMPTS}…",
            )

        try:
            devices = await BleakScanner.discover(timeout=SCAN_WINDOW)
        except Exception as e:
            print(f"[BLE] scan error: {e}", flush=True)
            devices = []

        found = _pick_device(devices, display_id)
        if found is not None and _name_matches(
            getattr(found, "name", None), display_id
        ):
            print(f"[BLE] Found {found.name} ({found.address})", flush=True)
            if job_id:
                update_job(job_id, "scanning", 30, f"Found {found.name}")
            return found

        if attempt < SCAN_ATTEMPTS:
            await asyncio.sleep(0.2)

    print(f"[BLE] Not found: {display_id}", flush=True)
    return None


async def _write_with_retries(
    client: "BleakClient", payload: bytes, response: bool = False
):
    last_err = None
    for attempt in range(1, MAX_WRITE_RETRIES + 1):
        if not client.is_connected:
            raise ConnectionError("Not connected during write")
        try:
            await client.write_gatt_char(
                UART_WRITE_UUID, payload, response=response
            )
            return
        except Exception as e:
            last_err = e
            if not client.is_connected:
                raise ConnectionError(f"Disconnected during write ({e})")
            if attempt < MAX_WRITE_RETRIES:
                await asyncio.sleep(RETRY_DELAY_BASE * (2 ** (attempt - 1)))
                continue
            print(f"[BLE] write failed after {attempt} tries: {e}", flush=True)
            raise
    if last_err:
        raise last_err


async def write_chunks(
    client: "BleakClient", data: bytes, job_id: Optional[str] = None
):
    total = len(data)
    if total == 0:
        return

    chunks = [data[i : i + CHUNK_SIZE] for i in range(0, total, CHUNK_SIZE)]
    n = len(chunks)
    print(f"[BLE] Sending {total} bytes ({n} chunks)", flush=True)

    sent = 0
    if job_id:
        update_job(job_id, "sending", 70, f"Sending 0/{total} bytes...")

    for i, chunk in enumerate(chunks):
        if not client.is_connected:
            raise ConnectionError(f"Disconnected at chunk {i + 1}/{n}")
        await _write_with_retries(client, chunk, response=False)
        sent += len(chunk)
        if job_id and ((i + 1) % 25 == 0 or (i + 1) == n):
            pct = 70 + int((sent / total) * 20)
            update_job(
                job_id,
                "sending",
                min(pct, 90),
                f"Sending {sent}/{total} bytes...",
            )
        await asyncio.sleep(PAUSE_BETWEEN_WRITES)

    await asyncio.sleep(0.10)
    print("[BLE] Transfer complete", flush=True)

    for r in range(1, REFRESH_RETRIES + 1):
        try:
            await _write_with_retries(client, REFRESH_PAYLOAD, response=True)
            print("[BLE] REFRESH sent", flush=True)
            break
        except Exception as e:
            if r == REFRESH_RETRIES:
                try:
                    await _write_with_retries(
                        client, REFRESH_PAYLOAD, response=False
                    )
                    print("[BLE] REFRESH sent (no-response)", flush=True)
                    break
                except Exception:
                    print(f"[BLE] REFRESH failed: {e}", flush=True)
                    raise
            await asyncio.sleep(REFRESH_RETRY_DELAY)

    await asyncio.sleep(POST_REFRESH_WAIT)


async def send_hex_to_device(
    job_id: Optional[str],
    token_id: str,
    hex_bytes: bytes,
) -> dict:
    async with _ble_lock:
        return await _send_hex_unlocked(job_id, token_id, hex_bytes)


async def _send_hex_unlocked(
    job_id: Optional[str],
    token_id: str,
    hex_bytes: bytes,
) -> dict:
    client: Optional[BleakClient] = None
    result = {
        "success": False,
        "message": "Unknown error",
        "token_id": token_id,
        "mac": None,
        "bytes": len(hex_bytes) if hex_bytes else 0,
    }

    try:
        if job_id:
            update_job(job_id, "scanning", 5, f"Starting for {token_id}...")

        if not BLEAK_OK:
            msg = f"Bleak not available: {BLEAK_IMPORT_ERROR}"
            if job_id:
                update_job(job_id, "failed", 100, msg, False)
            result["message"] = msg
            return result

        if not hex_bytes:
            msg = "Empty payload"
            if job_id:
                update_job(job_id, "failed", 100, msg, False)
            result["message"] = msg
            return result

        device = await ble_wait_for_device(token_id, job_id)
        if device is None:
            msg = f"Device {token_id} not found"
            if job_id:
                update_job(job_id, "failed", 100, msg, False)
            result["message"] = msg
            return result

        if not _name_matches(getattr(device, "name", None), token_id):
            msg = f"Wrong device identity: {getattr(device, 'name', None)}"
            if job_id:
                update_job(job_id, "failed", 100, msg, False)
            result["message"] = msg
            return result

        result["mac"] = device.address
        last_err = None

        for attempt in range(1, MAX_CONNECT_RETRIES + 1):
            try:
                if job_id:
                    update_job(
                        job_id,
                        "connecting",
                        40 + attempt * 7,
                        f"Connect attempt {attempt}/{MAX_CONNECT_RETRIES}",
                    )
                print(
                    f"[BLE] Connecting {token_id} (try {attempt})…",
                    flush=True,
                )

                # Rescan only on later attempts
                if attempt > 1:
                    await asyncio.sleep(0.5)
                    device = await ble_wait_for_device(token_id, job_id)
                    if device is None:
                        last_err = RuntimeError("not found on retry scan")
                        print(
                            f"[BLE] Connect failed try {attempt}: "
                            "not found on rescan",
                            flush=True,
                        )
                        continue
                    result["mac"] = device.address

                client = BleakClient(device.address, timeout=CONNECT_TIMEOUT)

                await asyncio.wait_for(
                    client.connect(), timeout=CONNECT_TIMEOUT
                )

                if not client.is_connected:
                    raise RuntimeError("connect returned but not connected")

                # Fast service discovery check (max ~1.2 seconds)
                services_ready = False
                for _ in range(12):
                    try:
                        if client.services is not None and len(list(client.services)) > 0:
                            services_ready = True
                            break
                    except Exception:
                        pass
                    await asyncio.sleep(0.1)

                if not services_ready:
                    try:
                        await asyncio.wait_for(client.get_services(), timeout=1.5)
                    except Exception:
                        pass

                if client.is_connected:
                    print("[BLE] Connected", flush=True)
                    last_err = None
                    break

                client = None

            except Exception as e:
                last_err = e
                err_s = str(e).strip() or type(e).__name__
                print(
                    f"[BLE] Connect failed try {attempt}: {err_s}",
                    flush=True,
                )
                if client is not None:
                    try:
                        if client.is_connected:
                            await client.disconnect()
                    except Exception:
                        pass
                client = None
                if attempt < MAX_CONNECT_RETRIES:
                    await asyncio.sleep(0.7)

        if client is None or not client.is_connected:
            msg = f"Connect failed for {token_id}"
            if last_err is not None:
                msg += f" ({last_err})"
            if job_id:
                update_job(job_id, "failed", 100, msg, False)
            result["message"] = msg
            return result

        if job_id:
            update_job(job_id, "connected", 55, f"Connected to {token_id}")

        await asyncio.sleep(PAUSE_AFTER_CONNECT)
        await asyncio.sleep(STABLE_WINDOW_BEFORE_SEND)

        if job_id:
            update_job(
                job_id,
                "sending",
                65,
                f"Preparing write ({len(hex_bytes)} bytes)...",
            )

        await write_chunks(client, hex_bytes, job_id)

        msg = f"Sent successfully to {token_id}"
        if job_id:
            update_job(job_id, "done", 100, msg, True)

        result["success"] = True
        result["message"] = msg
        return result

    except Exception as e:
        traceback.print_exc()
        err = str(e).strip() or type(e).__name__
        msg = f"BLE error: {err}"
        if job_id:
            update_job(job_id, "failed", 100, msg, False)
        result["message"] = msg
        return result

    finally:
        if client is not None:
            try:
                if client.is_connected:
                    await client.disconnect()
                    print("[BLE] Disconnected", flush=True)
            except Exception:
                pass
            await asyncio.sleep(POST_DISCONNECT_COOLDOWN)