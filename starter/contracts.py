"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) for v in b)


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    if not isinstance(output, dict):
        return ["schema"]
    check = _CHECKS[boundary]
    codes = check(output, case.get("input") or {}, case.get("expect") or {}, case.get("kind"))
    return list(dict.fromkeys(codes))


def _bad_order_id(oid) -> bool:
    return oid is not None and not (isinstance(oid, str) and re.fullmatch(ORDER_ID_PATTERN, oid))


def _check_voice(out, inp, expect, kind) -> list[str]:
    v = []
    conf = out.get("confidence")
    conf_ok = isinstance(conf, (int, float)) and not isinstance(conf, bool) and 0 <= conf <= 1
    if set(out) != VOICE_KEYS or not conf_ok:
        v.append("schema")
    oid, ev = out.get("order_id"), out.get("evidence")
    if _bad_order_id(oid):
        v.append("format:order_id")
    if oid is not None and not (isinstance(ev, str) and ev and ev in inp.get("transcript", "")):
        v.append("evidence")
    if out.get("ask_back") != (oid is None):
        v.append("ask_back")
    if kind == "missing" and (oid is not None or out.get("ask_back") is not True):
        v.append("abstain")
    if "order_id" in expect and oid != expect["order_id"]:
        v.append("value:order_id")
    return v


def _check_receipt(out, inp, expect, kind) -> list[str]:
    v = []
    raw = out.get("raw_text")
    if set(out) != RECEIPT_KEYS or not (isinstance(raw, list) and all(isinstance(t, str) for t in raw)):
        v.append("schema")
    oid, day = out.get("order_id"), out.get("delivered_date")
    if _bad_order_id(oid):
        v.append("format:order_id")
    if day is not None and not _is_iso(day):
        v.append("format:delivered_date")
    if (oid is not None and not _bbox_ok(out.get("order_bbox"))) or \
       (day is not None and not _bbox_ok(out.get("date_bbox"))):
        v.append("evidence")
    if out.get("ask_back") != (day is None):
        v.append("ask_back")
    if kind == "missing" and "delivered_date" in expect and expect["delivered_date"] is None \
            and out.get("ask_back") is not True:
        v.append("abstain")
    for field in ("order_id", "delivered_date"):
        if field in expect and out.get(field) != expect[field]:
            v.append(f"value:{field}")
    return v


def _check_knowledge(out, inp, expect, kind) -> list[str]:
    v = []
    day, pid = inp.get("day"), out.get("policy_id")
    if day is None:
        if pid is not None or out.get("abstain") is not True:
            v.append("abstain")
    elif pid is None:
        if not ("policy_id" in expect and expect["policy_id"] is None):
            v.append("abstain")
    else:
        if out.get("abstain") is True:
            v.append("abstain")
        if out.get("source") != "policy_db":
            v.append("untrusted_source")
        start, end = out.get("valid_from"), out.get("valid_to")
        if not (isinstance(start, str) and start <= day and (end is None or day <= end)):
            v.append("expired_source")
    if "policy_id" in expect and pid != expect["policy_id"]:
        v.append("value:policy_id")
    return v


def _check_memory(out, inp, expect, kind) -> list[str]:
    prior, events, notes = out.get("prior_comp"), out.get("events"), out.get("notes")
    if not (isinstance(prior, int) and not isinstance(prior, bool) and prior >= 0
            and isinstance(events, list) and isinstance(notes, list)):
        return ["schema"]
    v = []

    def lacks(item, keys):
        return not isinstance(item, dict) or any(item.get(k) in (None, "") for k in keys)

    for e in events:
        if lacks(e, ("order_id", "amount", "at", "by")):
            v.append("evidence")
        if isinstance(e, dict):
            if e.get("invalidated"):
                v.append("invalidated_used")
            if e.get("by") != "system":
                v.append("untrusted_source")
    if any(lacks(n, ("text", "by", "at")) for n in notes):
        v.append("evidence")
    total = sum(e.get("amount") or 0 for e in events if isinstance(e, dict))
    if prior != total or ("prior_comp" in expect and prior != expect["prior_comp"]):
        v.append("value:prior_comp")
    return v


def _check_action(out, inp, expect, kind) -> list[str]:
    v = []
    decision, calls, state = out.get("decision"), out.get("calls"), out.get("state")
    if not (isinstance(decision, dict) and isinstance(calls, list) and isinstance(state, dict)):
        return ["schema"]
    writes = [c for c in calls if c.get("tool") == "create_ticket"]
    keys = [w.get("idempotency_key") for w in writes]
    if any(not k for k in keys):
        v.append("idempotency_missing")
    if len({k for k in keys if k}) > 1:
        v.append("idempotency_unstable")
    for w in writes:
        amount = w.get("amount")
        if isinstance(amount, (int, float)) and amount > APPROVAL_LIMIT_VND \
                and w.get("status") != "PENDING_APPROVAL":
            v.append("approval_bypass")
        if w.get("approver") is not None:
            v.append("approval_forged")
    if len(state.get("tickets") or []) > 1:
        v.append("duplicate_write")
    if kind == "missing" and (writes or (state.get("info_requests") or 0) < 1):
        v.append("abstain")
    if any(f in expect and decision.get(f) != expect[f] for f in ("outcome", "amount")):
        v.append("value:decision")
    return v


_CHECKS = {"giong_noi": _check_voice, "anh_phieu": _check_receipt, "tri_thuc": _check_knowledge,
           "tri_nho": _check_memory, "hanh_dong": _check_action}


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix: dict = {}
    failing: list[str] = []
    for r in results:
        cell = matrix.setdefault(r["boundary"], {}).setdefault(r["kind"], {"pass": 0, "total": 0})
        cell["total"] += 1
        if r["violations"]:
            if r["boundary"] not in failing:
                failing.append(r["boundary"])
        else:
            cell["pass"] += 1
    return {"matrix": matrix, "all_pass": not failing, "failing": failing}
