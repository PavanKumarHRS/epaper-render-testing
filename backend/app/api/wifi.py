"""
POST /api/wifi  → accept credentials, start connect in background, return immediately
GET  /api/wifi/status → real Pi WiFi state (not BLE)
"""
from __future__ import annotations

import asyncio
import logging
import re
from typing import Optional

from fastapi import APIRouter, Depends

from app.security import get_current_user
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


@router.post("", dependencies=[Depends(get_current_user)])
@router.post("/", dependencies=[Depends(get_current_user)])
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


@router.get("/status", dependencies=[Depends(get_current_user)])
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