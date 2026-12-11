"""遥测册、隔离廊、链路窗。"""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, Request

from pulsegrid.http.deps import get_principal
from pulsegrid.security.hmac_session import Principal

router = APIRouter()


@router.get("/telemetry")
def telemetry(
    request: Request,
    bay: str = "",
    limit: int = Query(default=200, ge=1, le=500),
    principal: Principal = Depends(get_principal),
) -> dict:
    del principal
    return {"rows": request.app.state.store.list_telemetry(limit=limit, bay=bay.strip())}


@router.get("/quarantine")
def quarantine(
    request: Request,
    limit: int = Query(default=200, ge=1, le=500),
    principal: Principal = Depends(get_principal),
) -> dict:
    del principal
    return {"rows": request.app.state.store.list_quarantine(limit=limit)}


@router.get("/link-board")
def link_board(request: Request, principal: Principal = Depends(get_principal)) -> dict:
    del principal
    return {"rows": request.app.state.store.list_link_board()}


@router.get("/reject-board")
def reject_board(request: Request, principal: Principal = Depends(get_principal)) -> dict:
    """切口02甲路径：未登记类型拒帧统计与当班预算状态。不含任何原始载荷。"""
    del principal
    pipeline = request.app.state.pipeline
    board = pipeline.rejects.snapshot()
    # 以库内持久计数为准回填，内存板在重启后仍能从库恢复全貌
    durable = {
        (row["reason_code"], row["type_id"]): row
        for row in request.app.state.store.list_reject_counters()
    }
    merged: dict[tuple[str, int], dict] = {}
    for row in board["rows"]:
        key = (row["reason_code"], row["type_id"])
        saved = durable.pop(key, None)
        row = dict(row)
        row["count"] = int(saved["rejects"]) if saved else row["count"]
        if saved and not row["last_type_name"]:
            row["last_type_name"] = saved["last_type_name"]
        merged[key] = row
    for saved in durable.values():
        merged[(saved["reason_code"], saved["type_id"])] = {
            "reason_code": saved["reason_code"],
            "type_id": saved["type_id"],
            "count": int(saved["rejects"]),
            "last_type_name": saved["last_type_name"],
        }
    rows = sorted(merged.values(), key=lambda item: (-item["count"], item["type_id"]))
    board["rows"] = rows
    board["total"] = sum(row["count"] for row in rows)
    return board
