# # """
# # MySQL-backed BLE job queue.
# #
# # Replaces the old in-memory dict, which lost jobs on restart and was invisible
# # between uvicorn/gunicorn workers (POST /send-hex in worker A, GET /next-job in
# # worker B -> ESP always saw "no job").
# # """
# # from __future__ import annotations
# #
# # import uuid
# # from typing import Any, Dict, List, Optional
# #
# # from app.services.database import get_connection
# #
# # # Jobs stuck in these stages longer than this are offered to the ESP again.
# # STALE_AFTER_SECONDS = 300  # a full 3.68" BLE transfer takes ~2 min
# # _STALE_STAGES = ("connecting", "connected")
# #
# # _table_ready = False
# #
# #
# # def _ensure_table() -> None:
# #     global _table_ready
# #     if _table_ready:
# #         return
# #     conn = get_connection()
# #     try:
# #         cur = conn.cursor()
# #         cur.execute(
# #             """
# #             CREATE TABLE IF NOT EXISTS ble_jobs (
# #                 job_id      VARCHAR(16)  NOT NULL PRIMARY KEY,
# #                 token_id    VARCHAR(64)  NOT NULL,
# #                 product_id  INT          NULL,
# #                 hex_data    LONGTEXT     NULL,
# #                 stage       VARCHAR(32)  NOT NULL DEFAULT 'pending_scan',
# #                 percent     INT          NOT NULL DEFAULT 0,
# #                 message     VARCHAR(255) NOT NULL DEFAULT '',
# #                 success     TINYINT(1)   NULL,
# #                 created_at  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
# #                 updated_at  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
# #                                          ON UPDATE CURRENT_TIMESTAMP,
# #                 KEY idx_stage (stage, created_at)
# #             )
# #             """
# #         )
# #         conn.commit()
# #         cur.close()
# #         _table_ready = True
# #     finally:
# #         conn.close()
# #
# #
# # def _row_to_job(cur, row) -> dict:
# #     job = dict(zip([c[0] for c in cur.description], row))
# #     if job.get("success") is not None:
# #         job["success"] = bool(job["success"])
# #     return job
# #
# #
# # def create_job(
# #     token_id: str,
# #     hex_data: str = "",
# #     product_id: Optional[int] = None,
# # ) -> str:
# #     _ensure_table()
# #     job_id = str(uuid.uuid4())[:8]
# #     conn = get_connection()
# #     try:
# #         cur = conn.cursor()
# #         cur.execute(
# #             "INSERT INTO ble_jobs (job_id, token_id, product_id, hex_data, stage, percent, message) "
# #             "VALUES (%s,%s,%s,%s,'pending_scan',0,'Queued')",
# #             ((job_id), (token_id or "").strip(), product_id, hex_data or ""),
# #         )
# #         conn.commit()
# #         cur.close()
# #     finally:
# #         conn.close()
# #     return job_id
# #
# #
# # def get_job(job_id: str) -> Optional[dict]:
# #     if not job_id:
# #         return None
# #     _ensure_table()
# #     conn = get_connection()
# #     try:
# #         cur = conn.cursor()
# #         cur.execute("SELECT * FROM ble_jobs WHERE job_id=%s", (job_id,))
# #         row = cur.fetchone()
# #         job = _row_to_job(cur, row) if row else None
# #         cur.close()
# #         return job
# #     finally:
# #         conn.close()
# #
# #
# # def update_job(
# #     job_id: str,
# #     stage: str,
# #     percent: int,
# #     message: str,
# #     success: Optional[bool] = None,
# # ) -> None:
# #     _ensure_table()
# #     conn = get_connection()
# #     try:
# #         cur = conn.cursor()
# #         if success is None:
# #             cur.execute(
# #                 "UPDATE ble_jobs SET stage=%s, percent=%s, message=%s WHERE job_id=%s",
# #                 (stage, int(percent), (message or "")[:255], job_id),
# #             )
# #         else:
# #             cur.execute(
# #                 "UPDATE ble_jobs SET stage=%s, percent=%s, message=%s, success=%s WHERE job_id=%s",
# #                 (stage, int(percent), (message or "")[:255], 1 if success else 0, job_id),
# #             )
# #         conn.commit()
# #         cur.close()
# #     finally:
# #         conn.close()
# #
# #
# # def set_job_hex(job_id: str, hex_data: str) -> bool:
# #     _ensure_table()
# #     conn = get_connection()
# #     try:
# #         cur = conn.cursor()
# #         cur.execute(
# #             "UPDATE ble_jobs SET hex_data=%s, "
# #             "stage=IF(stage IN ('pending_scan','connected','waiting_hex'),'pending_scan',stage), "
# #             "message=IF(stage IN ('pending_scan','connected','waiting_hex'),'Hex ready',message) "
# #             "WHERE job_id=%s",
# #             (hex_data or "", job_id),
# #         )
# #         conn.commit()
# #         ok = cur.rowcount > 0
# #         cur.close()
# #         return ok
# #     finally:
# #         conn.close()
# #
# #
# # def get_pending_jobs() -> List[dict]:
# #     _ensure_table()
# #     conn = get_connection()
# #     try:
# #         cur = conn.cursor()
# #         cur.execute(
# #             "SELECT job_id, token_id, product_id, stage, percent, message, "
# #             "CHAR_LENGTH(hex_data) AS hex_len "
# #             "FROM ble_jobs WHERE stage IN ('pending_scan','queued','connecting') "
# #             "ORDER BY created_at"
# #         )
# #         out = [_row_to_job(cur, r) for r in cur.fetchall()]
# #         cur.close()
# #         return out
# #     finally:
# #         conn.close()
# #
# #
# # def get_next_job() -> Optional[dict]:
# #     """
# #     Atomically claim the oldest waiting job. Safe with multiple workers/ESPs:
# #     the UPDATE only succeeds for one caller (rowcount == 1).
# #     Jobs stuck in connecting/connected for > STALE_AFTER_SECONDS are re-queued.
# #     """
# #     _ensure_table()
# #     conn = get_connection()
# #     try:
# #         cur = conn.cursor()
# #
# #         # Re-queue jobs the ESP claimed but never finished (crash, lost report).
# #         cur.execute(
# #             "UPDATE ble_jobs SET stage='pending_scan', message='Re-queued (stale)' "
# #             "WHERE stage IN (%s,%s) AND updated_at < (NOW() - INTERVAL %s SECOND)",
# #             (*_STALE_STAGES, STALE_AFTER_SECONDS),
# #         )
# #         conn.commit()
# #
# #         for _ in range(5):
# #             cur.execute(
# #                 "SELECT job_id, token_id, product_id FROM ble_jobs "
# #                 "WHERE stage IN ('pending_scan','queued') AND token_id <> '' "
# #                 "ORDER BY created_at LIMIT 1"
# #             )
# #             row = cur.fetchone()
# #             if not row:
# #                 return None
# #             job_id, token_id, product_id = row
# #
# #             cur.execute(
# #                 "UPDATE ble_jobs SET stage='connecting', percent=20, message=%s "
# #                 "WHERE job_id=%s AND stage IN ('pending_scan','queued')",
# #                 (f"Scanning {token_id}", job_id),
# #             )
# #             conn.commit()
# #             if cur.rowcount == 1:
# #                 return {
# #                     "job_id": job_id,
# #                     "token_id": token_id,
# #                     "product_id": product_id,
# #                     "action": "scan_connect",
# #                     "stage": "connecting",
# #                     "message": f"Scanning {token_id}",
# #                 }
# #             # someone else claimed it first -> try the next one
# #         return None
# #     finally:
# #         conn.close()
# #
# #
# # def clear_old_jobs(keep_last: int = 200) -> None:
# #     _ensure_table()
# #     conn = get_connection()
# #     try:
# #         cur = conn.cursor()
# #         cur.execute(
# #             "DELETE FROM ble_jobs WHERE stage IN ('done','failed') AND job_id NOT IN ("
# #             " SELECT job_id FROM (SELECT job_id FROM ble_jobs WHERE stage IN ('done','failed') "
# #             " ORDER BY created_at DESC LIMIT %s) t)",
# #             (int(keep_last),),
# #         )
# #         conn.commit()
# #         cur.close()
# #     finally:
# #         conn.close()
# #
# #
# # def dump_jobs_summary() -> List[Dict[str, Any]]:
# #     _ensure_table()
# #     conn = get_connection()
# #     try:
# #         cur = conn.cursor()
# #         cur.execute(
# #             "SELECT job_id, token_id, stage, percent, message, success, "
# #             "CHAR_LENGTH(hex_data) AS hex_len FROM ble_jobs ORDER BY created_at DESC LIMIT 100"
# #         )
# #         out = [_row_to_job(cur, r) for r in cur.fetchall()]
# #         cur.close()
# #         return out
# #     finally:
# #         conn.close()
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
# STALE_AFTER_SECONDS = 300  # a full 3.68" BLE transfer takes ~2 min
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
#         _ensure_columns(cur)
#         conn.commit()
#         cur.close()
#         _table_ready = True
#     finally:
#         conn.close()
#
#
# _EXTRA_COLUMNS = (
#     ("display_size", "VARCHAR(8) NOT NULL DEFAULT '3.52'"),
#     ("preparing", "TINYINT(1) NOT NULL DEFAULT 0"),
#     ("prep_error", "VARCHAR(255) NULL"),
# )
#
#
# def _ensure_columns(cur) -> None:
#     cur.execute(
#         "SELECT COLUMN_NAME FROM information_schema.COLUMNS "
#         "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'ble_jobs'"
#     )
#     have = {row[0].lower() for row in cur.fetchall()}
#     for name, ddl in _EXTRA_COLUMNS:
#         if name not in have:
#             cur.execute(f"ALTER TABLE ble_jobs ADD COLUMN {name} {ddl}")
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
#     display_size: str = "3.52",
#     preparing: bool = False,
# ) -> str:
#     _ensure_table()
#     job_id = str(uuid.uuid4())[:8]
#     conn = get_connection()
#     try:
#         cur = conn.cursor()
#         cur.execute(
#             "INSERT INTO ble_jobs (job_id, token_id, product_id, hex_data, stage, percent, "
#             "message, display_size, preparing) "
#             "VALUES (%s,%s,%s,%s,'pending_scan',0,'Queued',%s,%s)",
#             (
#                 job_id,
#                 (token_id or "").strip(),
#                 product_id,
#                 hex_data or "",
#                 (display_size or "3.52").strip(),
#                 1 if preparing else 0,
#             ),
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
# def attach_job_hex(
#     job_id: str,
#     hex_data: str,
#     display_size: Optional[str] = None,
#     message: Optional[str] = None,
# ) -> bool:
#     _ensure_table()
#     conn = get_connection()
#     try:
#         cur = conn.cursor()
#         cur.execute(
#             "UPDATE ble_jobs SET hex_data=%s, preparing=0, prep_error=NULL, "
#             "display_size=COALESCE(%s, display_size), message=COALESCE(%s, message) "
#             "WHERE job_id=%s",
#             (hex_data or "", display_size, (message or None) and message[:255], job_id),
#         )
#         conn.commit()
#         ok = cur.rowcount > 0
#         cur.close()
#         return ok
#     finally:
#         conn.close()
#
#
# def set_job_prep_error(job_id: str, error: str) -> None:
#     _ensure_table()
#     conn = get_connection()
#     try:
#         cur = conn.cursor()
#         cur.execute(
#             "UPDATE ble_jobs SET preparing=0, prep_error=%s WHERE job_id=%s",
#             ((error or "")[:255], job_id),
#         )
#         conn.commit()
#         cur.close()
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

#claud code logo and bg
# # """
# # MySQL-backed BLE job queue.
# #
# # Replaces the old in-memory dict, which lost jobs on restart and was invisible
# # between uvicorn/gunicorn workers (POST /send-hex in worker A, GET /next-job in
# # worker B -> ESP always saw "no job").
# # """
# # from __future__ import annotations
# #
# # import uuid
# # from typing import Any, Dict, List, Optional
# #
# # from app.services.database import get_connection
# #
# # # Jobs stuck in these stages longer than this are offered to the ESP again.
# # STALE_AFTER_SECONDS = 300  # a full 3.68" BLE transfer takes ~2 min
# # _STALE_STAGES = ("connecting", "connected")
# #
# # _table_ready = False
# #
# #
# # def _ensure_table() -> None:
# #     global _table_ready
# #     if _table_ready:
# #         return
# #     conn = get_connection()
# #     try:
# #         cur = conn.cursor()
# #         cur.execute(
# #             """
# #             CREATE TABLE IF NOT EXISTS ble_jobs (
# #                 job_id      VARCHAR(16)  NOT NULL PRIMARY KEY,
# #                 token_id    VARCHAR(64)  NOT NULL,
# #                 product_id  INT          NULL,
# #                 hex_data    LONGTEXT     NULL,
# #                 stage       VARCHAR(32)  NOT NULL DEFAULT 'pending_scan',
# #                 percent     INT          NOT NULL DEFAULT 0,
# #                 message     VARCHAR(255) NOT NULL DEFAULT '',
# #                 success     TINYINT(1)   NULL,
# #                 created_at  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
# #                 updated_at  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
# #                                          ON UPDATE CURRENT_TIMESTAMP,
# #                 KEY idx_stage (stage, created_at)
# #             )
# #             """
# #         )
# #         conn.commit()
# #         cur.close()
# #         _table_ready = True
# #     finally:
# #         conn.close()
# #
# #
# # def _row_to_job(cur, row) -> dict:
# #     job = dict(zip([c[0] for c in cur.description], row))
# #     if job.get("success") is not None:
# #         job["success"] = bool(job["success"])
# #     return job
# #
# #
# # def create_job(
# #     token_id: str,
# #     hex_data: str = "",
# #     product_id: Optional[int] = None,
# # ) -> str:
# #     _ensure_table()
# #     job_id = str(uuid.uuid4())[:8]
# #     conn = get_connection()
# #     try:
# #         cur = conn.cursor()
# #         cur.execute(
# #             "INSERT INTO ble_jobs (job_id, token_id, product_id, hex_data, stage, percent, message) "
# #             "VALUES (%s,%s,%s,%s,'pending_scan',0,'Queued')",
# #             ((job_id), (token_id or "").strip(), product_id, hex_data or ""),
# #         )
# #         conn.commit()
# #         cur.close()
# #     finally:
# #         conn.close()
# #     return job_id
# #
# #
# # def get_job(job_id: str) -> Optional[dict]:
# #     if not job_id:
# #         return None
# #     _ensure_table()
# #     conn = get_connection()
# #     try:
# #         cur = conn.cursor()
# #         cur.execute("SELECT * FROM ble_jobs WHERE job_id=%s", (job_id,))
# #         row = cur.fetchone()
# #         job = _row_to_job(cur, row) if row else None
# #         cur.close()
# #         return job
# #     finally:
# #         conn.close()
# #
# #
# # def update_job(
# #     job_id: str,
# #     stage: str,
# #     percent: int,
# #     message: str,
# #     success: Optional[bool] = None,
# # ) -> None:
# #     _ensure_table()
# #     conn = get_connection()
# #     try:
# #         cur = conn.cursor()
# #         if success is None:
# #             cur.execute(
# #                 "UPDATE ble_jobs SET stage=%s, percent=%s, message=%s WHERE job_id=%s",
# #                 (stage, int(percent), (message or "")[:255], job_id),
# #             )
# #         else:
# #             cur.execute(
# #                 "UPDATE ble_jobs SET stage=%s, percent=%s, message=%s, success=%s WHERE job_id=%s",
# #                 (stage, int(percent), (message or "")[:255], 1 if success else 0, job_id),
# #             )
# #         conn.commit()
# #         cur.close()
# #     finally:
# #         conn.close()
# #
# #
# # def set_job_hex(job_id: str, hex_data: str) -> bool:
# #     _ensure_table()
# #     conn = get_connection()
# #     try:
# #         cur = conn.cursor()
# #         cur.execute(
# #             "UPDATE ble_jobs SET hex_data=%s, "
# #             "stage=IF(stage IN ('pending_scan','connected','waiting_hex'),'pending_scan',stage), "
# #             "message=IF(stage IN ('pending_scan','connected','waiting_hex'),'Hex ready',message) "
# #             "WHERE job_id=%s",
# #             (hex_data or "", job_id),
# #         )
# #         conn.commit()
# #         ok = cur.rowcount > 0
# #         cur.close()
# #         return ok
# #     finally:
# #         conn.close()
# #
# #
# # def get_pending_jobs() -> List[dict]:
# #     _ensure_table()
# #     conn = get_connection()
# #     try:
# #         cur = conn.cursor()
# #         cur.execute(
# #             "SELECT job_id, token_id, product_id, stage, percent, message, "
# #             "CHAR_LENGTH(hex_data) AS hex_len "
# #             "FROM ble_jobs WHERE stage IN ('pending_scan','queued','connecting') "
# #             "ORDER BY created_at"
# #         )
# #         out = [_row_to_job(cur, r) for r in cur.fetchall()]
# #         cur.close()
# #         return out
# #     finally:
# #         conn.close()
# #
# #
# # def get_next_job() -> Optional[dict]:
# #     """
# #     Atomically claim the oldest waiting job. Safe with multiple workers/ESPs:
# #     the UPDATE only succeeds for one caller (rowcount == 1).
# #     Jobs stuck in connecting/connected for > STALE_AFTER_SECONDS are re-queued.
# #     """
# #     _ensure_table()
# #     conn = get_connection()
# #     try:
# #         cur = conn.cursor()
# #
# #         # Re-queue jobs the ESP claimed but never finished (crash, lost report).
# #         cur.execute(
# #             "UPDATE ble_jobs SET stage='pending_scan', message='Re-queued (stale)' "
# #             "WHERE stage IN (%s,%s) AND updated_at < (NOW() - INTERVAL %s SECOND)",
# #             (*_STALE_STAGES, STALE_AFTER_SECONDS),
# #         )
# #         conn.commit()
# #
# #         for _ in range(5):
# #             cur.execute(
# #                 "SELECT job_id, token_id, product_id FROM ble_jobs "
# #                 "WHERE stage IN ('pending_scan','queued') AND token_id <> '' "
# #                 "ORDER BY created_at LIMIT 1"
# #             )
# #             row = cur.fetchone()
# #             if not row:
# #                 return None
# #             job_id, token_id, product_id = row
# #
# #             cur.execute(
# #                 "UPDATE ble_jobs SET stage='connecting', percent=20, message=%s "
# #                 "WHERE job_id=%s AND stage IN ('pending_scan','queued')",
# #                 (f"Scanning {token_id}", job_id),
# #             )
# #             conn.commit()
# #             if cur.rowcount == 1:
# #                 return {
# #                     "job_id": job_id,
# #                     "token_id": token_id,
# #                     "product_id": product_id,
# #                     "action": "scan_connect",
# #                     "stage": "connecting",
# #                     "message": f"Scanning {token_id}",
# #                 }
# #             # someone else claimed it first -> try the next one
# #         return None
# #     finally:
# #         conn.close()
# #
# #
# # def clear_old_jobs(keep_last: int = 200) -> None:
# #     _ensure_table()
# #     conn = get_connection()
# #     try:
# #         cur = conn.cursor()
# #         cur.execute(
# #             "DELETE FROM ble_jobs WHERE stage IN ('done','failed') AND job_id NOT IN ("
# #             " SELECT job_id FROM (SELECT job_id FROM ble_jobs WHERE stage IN ('done','failed') "
# #             " ORDER BY created_at DESC LIMIT %s) t)",
# #             (int(keep_last),),
# #         )
# #         conn.commit()
# #         cur.close()
# #     finally:
# #         conn.close()
# #
# #
# # def dump_jobs_summary() -> List[Dict[str, Any]]:
# #     _ensure_table()
# #     conn = get_connection()
# #     try:
# #         cur = conn.cursor()
# #         cur.execute(
# #             "SELECT job_id, token_id, stage, percent, message, success, "
# #             "CHAR_LENGTH(hex_data) AS hex_len FROM ble_jobs ORDER BY created_at DESC LIMIT 100"
# #         )
# #         out = [_row_to_job(cur, r) for r in cur.fetchall()]
# #         cur.close()
# #         return out
# #     finally:
# #         conn.close()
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
# STALE_AFTER_SECONDS = 300  # a full 3.68" BLE transfer takes ~2 min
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
#         _ensure_columns(cur)
#         conn.commit()
#         cur.close()
#         _table_ready = True
#     finally:
#         conn.close()
#
#
# _EXTRA_COLUMNS = (
#     ("display_size", "VARCHAR(8) NOT NULL DEFAULT '3.52'"),
#     ("preparing", "TINYINT(1) NOT NULL DEFAULT 0"),
#     ("prep_error", "VARCHAR(255) NULL"),
# )
#
#
# def _ensure_columns(cur) -> None:
#     cur.execute(
#         "SELECT COLUMN_NAME FROM information_schema.COLUMNS "
#         "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'ble_jobs'"
#     )
#     have = {row[0].lower() for row in cur.fetchall()}
#     for name, ddl in _EXTRA_COLUMNS:
#         if name not in have:
#             cur.execute(f"ALTER TABLE ble_jobs ADD COLUMN {name} {ddl}")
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
#     display_size: str = "3.52",
#     preparing: bool = False,
# ) -> str:
#     _ensure_table()
#     job_id = str(uuid.uuid4())[:8]
#     conn = get_connection()
#     try:
#         cur = conn.cursor()
#         cur.execute(
#             "INSERT INTO ble_jobs (job_id, token_id, product_id, hex_data, stage, percent, "
#             "message, display_size, preparing) "
#             "VALUES (%s,%s,%s,%s,'pending_scan',0,'Queued',%s,%s)",
#             (
#                 job_id,
#                 (token_id or "").strip(),
#                 product_id,
#                 hex_data or "",
#                 (display_size or "3.52").strip(),
#                 1 if preparing else 0,
#             ),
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
# def attach_job_hex(
#     job_id: str,
#     hex_data: str,
#     display_size: Optional[str] = None,
#     message: Optional[str] = None,
# ) -> bool:
#     _ensure_table()
#     conn = get_connection()
#     try:
#         cur = conn.cursor()
#         cur.execute(
#             "UPDATE ble_jobs SET hex_data=%s, preparing=0, prep_error=NULL, "
#             "display_size=COALESCE(%s, display_size), message=COALESCE(%s, message) "
#             "WHERE job_id=%s",
#             (hex_data or "", display_size, (message or None) and message[:255], job_id),
#         )
#         conn.commit()
#         ok = cur.rowcount > 0
#         cur.close()
#         return ok
#     finally:
#         conn.close()
#
#
# def set_job_prep_error(job_id: str, error: str) -> None:
#     _ensure_table()
#     conn = get_connection()
#     try:
#         cur = conn.cursor()
#         cur.execute(
#             "UPDATE ble_jobs SET preparing=0, prep_error=%s WHERE job_id=%s",
#             ((error or "")[:255], job_id),
#         )
#         conn.commit()
#         cur.close()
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

#claud code logo and bg
"""
MySQL-backed BLE job queue.

Replaces the old in-memory dict, which lost jobs on restart and was invisible
between uvicorn/gunicorn workers (POST /send-hex in worker A, GET /next-job in
worker B -> ESP always saw "no job").
"""
from __future__ import annotations

import os
import tempfile
import time
import uuid
from typing import Any, Dict, List, Optional

from app.services.database import get_connection

# Jobs stuck in these stages longer than this are offered to the ESP again.
STALE_AFTER_SECONDS = 300  # a full 3.68" BLE transfer takes ~2 min
_STALE_STAGES = ("connecting", "connected")

_table_ready = False

JOB_DIR = os.getenv("BLE_JOB_DIR", os.path.join(tempfile.gettempdir(), "epaper_ble_jobs"))
PAYLOAD_MAX_AGE_SECONDS = 3600


def _payload_path(job_id: str) -> str:
    safe = "".join(ch for ch in str(job_id) if ch.isalnum() or ch in "-_")
    return os.path.join(JOB_DIR, f"{safe}.bin")


def _hex_to_bytes(hex_data: str) -> bytes:
    return bytes.fromhex((hex_data or "").strip())


def save_job_payload(job_id: str, data: bytes) -> None:
    os.makedirs(JOB_DIR, exist_ok=True)
    path = _payload_path(job_id)
    tmp = f"{path}.{uuid.uuid4().hex[:6]}.tmp"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, path)


def load_job_payload(job_id: str) -> Optional[bytes]:
    try:
        with open(_payload_path(job_id), "rb") as f:
            return f.read()
    except OSError:
        return None


def job_payload_size(job_id: str) -> int:
    try:
        return os.path.getsize(_payload_path(job_id))
    except OSError:
        return 0


def read_job_payload_slice(job_id: str, offset: int, length: int) -> Optional[bytes]:
    try:
        with open(_payload_path(job_id), "rb") as f:
            f.seek(int(offset))
            return f.read(int(length))
    except OSError:
        return None


def delete_job_payload(job_id: str) -> None:
    try:
        os.remove(_payload_path(job_id))
    except OSError:
        pass


def cleanup_old_payloads(max_age: int = PAYLOAD_MAX_AGE_SECONDS) -> None:
    try:
        names = os.listdir(JOB_DIR)
    except OSError:
        return
    now = time.time()
    for name in names:
        path = os.path.join(JOB_DIR, name)
        try:
            if now - os.path.getmtime(path) > max_age:
                os.remove(path)
        except OSError:
            pass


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
        _ensure_columns(cur)
        conn.commit()
        cur.close()
        _table_ready = True
    finally:
        conn.close()


_EXTRA_COLUMNS = (
    ("display_size", "VARCHAR(8) NOT NULL DEFAULT '3.52'"),
    ("preparing", "TINYINT(1) NOT NULL DEFAULT 0"),
    ("prep_error", "VARCHAR(255) NULL"),
    ("chunked", "TINYINT(1) NOT NULL DEFAULT 0"),
    ("served_chunks", "INT NOT NULL DEFAULT 0"),
)


def _ensure_columns(cur) -> None:
    cur.execute(
        "SELECT COLUMN_NAME FROM information_schema.COLUMNS "
        "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'ble_jobs'"
    )
    have = {row[0].lower() for row in cur.fetchall()}
    for name, ddl in _EXTRA_COLUMNS:
        if name not in have:
            cur.execute(f"ALTER TABLE ble_jobs ADD COLUMN {name} {ddl}")


def _row_to_job(cur, row) -> dict:
    job = dict(zip([c[0] for c in cur.description], row))
    if job.get("success") is not None:
        job["success"] = bool(job["success"])
    return job


def create_job(
    token_id: str,
    hex_data: str = "",
    product_id: Optional[int] = None,
    display_size: str = "3.52",
    preparing: bool = False,
    payload: Optional[bytes] = None,
) -> str:
    _ensure_table()
    job_id = str(uuid.uuid4())[:8]
    # Save the image FIRST: a job row must never exist without its image file.
    data = payload if payload else (_hex_to_bytes(hex_data) if hex_data else None)
    if data:
        save_job_payload(job_id, data)
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO ble_jobs (job_id, token_id, product_id, hex_data, stage, percent, "
            "message, display_size, preparing) "
            "VALUES (%s,%s,%s,%s,'pending_scan',0,'Queued',%s,%s)",
            (
                job_id,
                (token_id or "").strip(),
                product_id,
                "",
                (display_size or "3.52").strip(),
                1 if preparing else 0,
            ),
        )
        conn.commit()
        cur.close()
    except Exception:
        delete_job_payload(job_id)
        raise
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
        if job is not None:
            job["hex_data"] = ""
            job["payload_bytes"] = job_payload_size(job_id)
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
    if stage in ("done", "failed"):
        delete_job_payload(job_id)


def set_job_hex(job_id: str, hex_data: str) -> bool:
    _ensure_table()
    save_job_payload(job_id, _hex_to_bytes(hex_data))
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "UPDATE ble_jobs SET "
            "stage=IF(stage IN ('pending_scan','connected','waiting_hex'),'pending_scan',stage), "
            "message=IF(stage IN ('pending_scan','connected','waiting_hex'),'Hex ready',message) "
            "WHERE job_id=%s",
            (job_id,),
        )
        conn.commit()
        ok = cur.rowcount > 0
        cur.close()
        return ok
    finally:
        conn.close()


def attach_job_hex(
    job_id: str,
    hex_data: str,
    display_size: Optional[str] = None,
    message: Optional[str] = None,
) -> bool:
    _ensure_table()
    save_job_payload(job_id, _hex_to_bytes(hex_data))
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "UPDATE ble_jobs SET preparing=0, prep_error=NULL, "
            "display_size=COALESCE(%s, display_size), message=COALESCE(%s, message) "
            "WHERE job_id=%s",
            (display_size, (message or None) and message[:255], job_id),
        )
        conn.commit()
        ok = cur.rowcount > 0
        cur.close()
        return ok
    finally:
        conn.close()


def mark_job_chunked(job_id: str) -> None:
    _ensure_table()
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("UPDATE ble_jobs SET chunked=1 WHERE job_id=%s", (job_id,))
        conn.commit()
        cur.close()
    finally:
        conn.close()


def mark_chunks_served(job_id: str, upto: int) -> None:
    _ensure_table()
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "UPDATE ble_jobs SET served_chunks=GREATEST(served_chunks, %s) WHERE job_id=%s",
            (int(upto), job_id),
        )
        conn.commit()
        cur.close()
    finally:
        conn.close()


def set_job_prep_error(job_id: str, error: str) -> None:
    _ensure_table()
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "UPDATE ble_jobs SET preparing=0, prep_error=%s WHERE job_id=%s",
            ((error or "")[:255], job_id),
        )
        conn.commit()
        cur.close()
    finally:
        conn.close()


def get_pending_jobs() -> List[dict]:
    _ensure_table()
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT job_id, token_id, product_id, stage, percent, message, "
            "0 AS hex_len "
            "FROM ble_jobs WHERE stage IN ('pending_scan','queued','connecting') "
            "ORDER BY created_at"
        )
        out = [_row_to_job(cur, r) for r in cur.fetchall()]
        cur.close()
        return out
    finally:
        conn.close()


def get_next_job(sizes: Optional[List[str]] = None) -> Optional[dict]:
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

        size_sql, size_args = "", ()
        if sizes:
            size_sql = " AND display_size IN (" + ",".join(["%s"] * len(sizes)) + ")"
            size_args = tuple(sizes)
        for _ in range(5):
            cur.execute(
                "SELECT job_id, token_id, product_id FROM ble_jobs "
                "WHERE stage IN ('pending_scan','queued') AND token_id <> ''" + size_sql +
                " ORDER BY created_at LIMIT 1",
                size_args,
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
    cleanup_old_payloads()


def dump_jobs_summary() -> List[Dict[str, Any]]:
    _ensure_table()
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT job_id, token_id, stage, percent, message, success, "
            "0 AS hex_len FROM ble_jobs ORDER BY created_at DESC LIMIT 100"
        )
        out = [_row_to_job(cur, r) for r in cur.fetchall()]
        cur.close()
        return out
    finally:
        conn.close()