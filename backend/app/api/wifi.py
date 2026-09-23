# """
# WiFi API — match frontend:
#   POST /api/wifi  { "ssid": "...", "password": "..." }
# """
# from __future__ import annotations
#
# import asyncio
# import logging
# import re
# from typing import Optional
#
# from fastapi import APIRouter
# from pydantic import BaseModel, Field
#
# logger = logging.getLogger(__name__)
#
# router = APIRouter(prefix="/wifi", tags=["WiFi"])
#
#
# class WifiRequest(BaseModel):
#     ssid: str = Field(..., min_length=1, max_length=32)
#     password: Optional[str] = Field(default="", max_length=64)
#
#
# def _validate_ssid(ssid: str) -> str:
#     clean = (ssid or "").strip()
#     if not clean:
#         raise ValueError("WiFi network name is required")
#     if len(clean) > 32:
#         raise ValueError("SSID must be 32 characters or less")
#     # printable ASCII / common SSID chars
#     if not re.match(r"^[\x20-\x7E]+$", clean):
#         raise ValueError("SSID contains invalid characters")
#     return clean
#
#
# def _validate_password(password: Optional[str]) -> str:
#     pwd = password if password is not None else ""
#     if len(pwd) > 64:
#         raise ValueError("Password must be 64 characters or less")
#     # WPA: empty = open network; 8–63 for passphrase is typical but allow shorter for open/testing
#     return pwd
#
#
# NMCLI = ["sudo", "-n", "/usr/bin/nmcli"]
#
#
# async def _run(cmd: list[str], timeout: float = 45.0) -> tuple[int, str, str]:
#     proc = await asyncio.create_subprocess_exec(
#         *cmd,
#         stdout=asyncio.subprocess.PIPE,
#         stderr=asyncio.subprocess.PIPE,
#     )
#     stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=timeout)
#     return (
#         proc.returncode or 0,
#         (stdout or b"").decode("utf-8", errors="replace"),
#         (stderr or b"").decode("utf-8", errors="replace"),
#     )
#
#
# async def _apply_wifi(ssid: str, password: str) -> dict:
#     logger.info("[WiFi] apply ssid=%r password_len=%s", ssid, len(password or ""))
#
#     try:
#         await _run([*NMCLI, "radio", "wifi", "on"], timeout=10.0)
#         await _run([*NMCLI, "device", "wifi", "rescan"], timeout=20.0)
#         await asyncio.sleep(3.0)
#
#         code, out, err = await _run(
#             [*NMCLI, "-t", "-f", "SSID", "device", "wifi", "list"],
#             timeout=15.0,
#         )
#         visible = [ln.strip().replace("\\:", ":") for ln in out.splitlines() if ln.strip()]
#         if ssid not in visible:
#             await _run([*NMCLI, "device", "wifi", "rescan"], timeout=20.0)
#             await asyncio.sleep(4.0)
#             code, out, err = await _run(
#                 [*NMCLI, "-t", "-f", "SSID", "device", "wifi", "list"],
#                 timeout=15.0,
#             )
#             visible = [ln.strip().replace("\\:", ":") for ln in out.splitlines() if ln.strip()]
#
#         if ssid not in visible:
#             sample = ", ".join(visible[:12]) if visible else "(none)"
#             return {
#                 "success": False,
#                 "error": f"Network '{ssid}' not found in scan. Nearby: {sample}",
#             }
#
#         # ignore errors if profile does not exist
#         await _run([*NMCLI, "connection", "delete", ssid], timeout=10.0)
#
#         if password:
#             cmd = [*NMCLI, "device", "wifi", "connect", ssid, "password", password]
#         else:
#             cmd = [*NMCLI, "device", "wifi", "connect", ssid]
#
#         code, out, err = await _run(cmd, timeout=60.0)
#         if code != 0:
#             msg = (err or out or "nmcli connect failed").strip()
#             logger.warning("[WiFi] nmcli failed: %s", msg)
#             return {"success": False, "error": msg}
#
#         return {
#             "success": True,
#             "message": f"Connected to WiFi: {ssid}",
#             "ssid": ssid,
#         }
#
#     except FileNotFoundError:
#         return {"success": False, "error": "nmcli not found"}
#     except asyncio.TimeoutError:
#         return {"success": False, "error": "WiFi operation timed out"}
#     except Exception as e:
#         logger.exception("[WiFi] apply error")
#         return {"success": False, "error": str(e)}
#
#
# # --- Optional: send WiFi to tags over BLE (uncomment & wire when ready) ---
# # async def _send_wifi_via_ble(ssid: str, password: str) -> dict:
# #     from app.services.ble_sender import send_hex_to_device, create_job
# #     # Build payload your firmware expects, e.g. ASCII:
# #     payload = f"WIFI:{ssid}|{password}".encode("utf-8")
# #     job_id = create_job("WIFI")
# #     # Or broadcast to all known token_ids...
# #     result = await send_hex_to_device(job_id, "TS1", payload)
# #     return result
#
#
# @router.post("")
# @router.post("/")
# async def set_wifi(req: WifiRequest):
#     """
#     Frontend:
#       axios.post(`${API}/api/wifi`, { ssid, password })
#     """
#     try:
#         ssid = _validate_ssid(req.ssid)
#         password = _validate_password(req.password)
#     except ValueError as e:
#         return {"success": False, "error": str(e)}
#
#     result = await _apply_wifi(ssid, password)
#
#     if not result.get("success"):
#         return {
#             "success": False,
#             "error": result.get("error") or "WiFi failed",
#             "ssid": ssid,
#         }
#
#     return {
#         "success": True,
#         "message": result.get("message") or f"WiFi sent: {ssid}",
#         "ssid": ssid,
#     }
#
#
# @router.get("/health")
# def wifi_health():
#     return {"success": True, "service": "wifi"}

"""
POST /api/wifi  → accept credentials, start connect in background, return immediately
GET  /api/wifi/status → real Pi WiFi state (not BLE)
"""
from __future__ import annotations

import asyncio
import logging
import re
from typing import Optional

from fastapi import APIRouter
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/wifi", tags=["WiFi"])

NMCLI = ["sudo", "-n", "/usr/bin/nmcli"]

# last apply attempt (optional UI debug)
_last_apply: dict = {
    "ssid": None,
    "state": "idle",  # idle | applying | ok | error
    "message": "",
}


class WifiRequest(BaseModel):
    ssid: str = Field(..., min_length=1, max_length=32)
    password: Optional[str] = Field(default="", max_length=64)


def _validate_ssid(ssid: str) -> str:
    clean = (ssid or "").strip()
    if not clean:
        raise ValueError("WiFi network name is required")
    if len(clean) > 32:
        raise ValueError("SSID must be 32 characters or less")
    if not re.match(r"^[\x20-\x7E]+$", clean):
        raise ValueError("SSID contains invalid characters")
    return clean


async def _run(cmd: list[str], timeout: float = 45.0) -> tuple[int, str, str]:
    proc = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=timeout)
    except asyncio.TimeoutError:
        try:
            proc.kill()
        except Exception:
            pass
        return 1, "", "timeout"
    return (
        proc.returncode or 0,
        (stdout or b"").decode("utf-8", errors="replace"),
        (stderr or b"").decode("utf-8", errors="replace"),
    )


async def _connect_wifi_background(ssid: str, password: str) -> None:
    """Runs after POST returns — does not block HTTP."""
    global _last_apply
    _last_apply = {"ssid": ssid, "state": "applying", "message": "Connecting…"}
    try:
        await _run([*NMCLI, "radio", "wifi", "on"], timeout=10.0)
        await _run([*NMCLI, "device", "wifi", "rescan"], timeout=20.0)
        await asyncio.sleep(3.0)

        if password:
            cmd = [*NMCLI, "device", "wifi", "connect", ssid, "password", password]
        else:
            cmd = [*NMCLI, "device", "wifi", "connect", ssid]

        code, out, err = await _run(cmd, timeout=60.0)
        if code != 0:
            msg = (err or out or "nmcli failed").strip()
            logger.warning("[WiFi] background connect failed: %s", msg)
            _last_apply = {"ssid": ssid, "state": "error", "message": msg}
            return

        _last_apply = {
            "ssid": ssid,
            "state": "ok",
            "message": f"Connected to {ssid}",
        }
        logger.info("[WiFi] connected to %s", ssid)
    except Exception as e:
        logger.exception("[WiFi] background error")
        _last_apply = {"ssid": ssid, "state": "error", "message": str(e)}


async def _read_wifi_status() -> dict:
    """
    Actual local WiFi on the Pi.
    connected = wlan has GENERAL.STATE connected (or similar) + optional SSID.
    """
    connected = False
    ssid = None
    ip = None
    device = "wlan0"
    detail = ""

    try:
        # Prefer wifi device
        code, out, err = await _run(
            [*NMCLI, "-t", "-f", "DEVICE,TYPE,STATE,CONNECTION", "device", "status"],
            timeout=8.0,
        )
        for line in (out or "").splitlines():
            parts = line.split(":")
            if len(parts) < 4:
                continue
            dev, typ, state, conn = parts[0], parts[1], parts[2], parts[3]
            if typ == "wifi":
                device = dev
                detail = state
                if state == "connected":
                    connected = True
                    if conn and conn != "--":
                        ssid = conn.replace("\\:", ":")
                break

        if connected:
            code, out, err = await _run(
                [*NMCLI, "-t", "-f", "IP4.ADDRESS", "device", "show", device],
                timeout=8.0,
            )
            for line in (out or "").splitlines():
                if line.startswith("IP4.ADDRESS"):
                    # IP4.ADDRESS[1]:192.168.1.10/24
                    val = line.split(":", 1)[-1].strip()
                    ip = val.split("/")[0] if val else None
                    break

            # ACTIVE SSID if connection name != SSID
            code, out, err = await _run(
                [*NMCLI, "-t", "-f", "ACTIVE,SSID", "device", "wifi", "list"],
                timeout=8.0,
            )
            for line in (out or "").splitlines():
                if line.startswith("yes:"):
                    ssid = line.split(":", 1)[-1].replace("\\:", ":").strip() or ssid
                    break

    except FileNotFoundError:
        detail = "nmcli not found"
    except Exception as e:
        detail = str(e)

    return {
        "success": True,
        "connected": connected,
        "ssid": ssid,
        "ip": ip,
        "device": device,
        "detail": detail,
        "last_apply": dict(_last_apply),
    }


@router.post("")
@router.post("/")
async def set_wifi(req: WifiRequest):
    """
    Accept credentials and return immediately.
    Connection runs in the background.
    """
    try:
        ssid = _validate_ssid(req.ssid)
        password = req.password if req.password is not None else ""
        if len(password) > 64:
            return {"success": False, "error": "Password too long"}
    except ValueError as e:
        return {"success": False, "error": str(e)}

    # fire-and-forget
    asyncio.create_task(_connect_wifi_background(ssid, password))

    return {
        "success": True,
        "message": "WiFi credentials sent successfully",
        "ssid": ssid,
    }


@router.get("/status")
async def wifi_status():
    """Lightweight Pi WiFi status for the UI indicator."""
    try:
        return await _read_wifi_status()
    except Exception as e:
        logger.exception("[WiFi] status error")
        return {
            "success": False,
            "connected": False,
            "ssid": None,
            "ip": None,
            "error": str(e),
        }