"""切口02：ASDU类型未登记（空桩，不挂调度台路由）。

厂站口径已锁定为甲路径——当场无状态丢弃：类型标识不在目录内的远动帧在类型
识别面即被拒收，测点账零增、隔离廊不存原始载荷，仅递增拒帧统计等待源站重发
合规编码帧。落地在 pipeline/dispatch.py 的 drop 裁决与 reject_board 记账，
本桩只保留样本判定与口径描述，维持十五桩统一的未武装形态。
"""

from __future__ import annotations

TITLE = "ASDU类型未登记"
CUT_ID = 2
POLICY = "drop"  # 甲路径：无状态丢弃；锁定后禁止改口、禁止甲乙并用


def _lie(sample: dict) -> bool:
    type_id = sample.get("type_id")
    registered = sample.get("registered") or []
    if type_id is None:
        return False
    return int(type_id) not in {int(item) for item in registered}


def describe() -> dict:
    return {
        "id": CUT_ID,
        "title": TITLE,
        "armed": False,
        "policy": POLICY,
        "watches": "类型标识是否落在目录；未登记即无状态丢弃，仅拨拒帧计数",
    }


def run_stub(sample: dict | None = None) -> dict:
    sample = sample or {}
    fired = _lie(sample)
    if fired:
        detail = "ASDU类型未登记样本命中，口径为甲路径当场无状态丢弃"
    else:
        detail = "未命中ASDU类型未登记"
    return {"id": CUT_ID, "title": TITLE, "armed": False, "fired": fired, "policy": POLICY, "detail": detail}
