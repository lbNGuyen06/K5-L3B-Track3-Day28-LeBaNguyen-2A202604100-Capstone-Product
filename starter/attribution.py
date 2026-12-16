"""CP3 · Quy lỗi: gắn nhãn mỗi lượt trượt cho phần hỏng ĐẦU TIÊN (Video L3).

Bộ nhãn và thứ tự xét: docs/FAILURE_TAXONOMY.md.
"""
from __future__ import annotations

import re
from collections import Counter
from datetime import datetime

from logix.world import DATE_PATTERN

LABELS = ("CHECKER", "SENSE", "CONTRACT", "KNOW", "DECIDE", "ACT")


def normalize_date(value) -> str | None:
    """Đưa ngày về ISO nếu đọc được ở một trong các dạng yyyy-mm-dd, dd/mm/yyyy, dd-mm-yyyy."""
    if not isinstance(value, str):
        return None
    for pattern, fmt in ((DATE_PATTERN, "%Y-%m-%d"), (r"^\d{2}/\d{2}/\d{4}$", "%d/%m/%Y"),
                         (r"^\d{2}-\d{2}-\d{4}$", "%d-%m-%Y")):
        if re.fullmatch(pattern, value):
            try:
                return datetime.strptime(value, fmt).date().isoformat()
            except ValueError:
                return None
    return None


def tag_failure(trace: dict) -> str | None:
    """Trả nhãn lỗi của một lượt chạy, hoặc None nếu lượt đạt."""
    checker = trace["checker"]
    if checker.get("read_from") != "state" and "state_pass" in checker \
            and checker["pass"] != checker["state_pass"]:
        return "CHECKER"
    if checker["pass"]:
        return None
    steps, gold = trace.get("steps") or {}, trace["gold"]
    slots = gold["slots"]
    voice, receipt = steps.get("voice"), steps.get("receipt")
    if voice is None or receipt is None:
        return "SENSE"
    raw_day = receipt.get("delivered_date")
    if (voice.get("order_id") != slots["voice_order_id"]
            or receipt.get("order_id") != slots["receipt_order_id"]
            or normalize_date(raw_day) != slots["delivered_date"]):
        return "SENSE"
    if raw_day is not None and not re.fullmatch(DATE_PATTERN, str(raw_day)):
        return "CONTRACT"
    knowledge, memory = steps.get("knowledge"), steps.get("memory")
    if knowledge is None or knowledge.get("policy_id") != gold["policy_id"]:
        return "KNOW"
    if gold["outcome"] != "ASK_BACK" and (memory is None or memory.get("prior_comp") != gold["prior_comp"]):
        return "KNOW"
    decision = steps.get("decision")
    if not decision or decision.get("outcome") != gold["outcome"] or decision.get("amount") != gold["amount"]:
        return "DECIDE"
    return "ACT"


def failure_table(traces: list[dict]) -> dict[str, int]:
    """Đếm số lượt trượt theo nhãn. Có đủ 6 khoá trong LABELS (khoá không có lỗi = 0)."""
    counts = Counter(tag_failure(t) for t in traces)
    return {label: counts.get(label, 0) for label in LABELS}


def first_fix(table: dict[str, int], fix_cost: dict[str, float]) -> str | None:
    """Chọn nhãn nên sửa trước: lớn nhất theo count / fix_cost; hoà thì theo tên A→Z.

    Bỏ qua nhãn có count = 0. Không còn lỗi -> None.
    """
    candidates = [label for label, n in table.items() if n > 0]
    if not candidates:
        return None
    return min(candidates, key=lambda label: (-table[label] / fix_cost[label], label))


def failures_by_kind(traces: list[dict]) -> dict[str, dict[str, int]]:
    """Bảng chéo kind (normal/missing/poison) × nhãn, chỉ đếm lượt trượt."""
    out: dict[str, dict[str, int]] = {}
    for t in traces:
        label = tag_failure(t)
        if label is None or (t["checker"]["pass"] and label != "CHECKER"):
            continue
        cell = out.setdefault(t["kind"], {})
        cell[label] = cell.get(label, 0) + 1
    return out
