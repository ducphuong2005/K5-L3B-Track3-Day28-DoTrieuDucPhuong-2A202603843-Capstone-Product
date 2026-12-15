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
    if not isinstance(s, str) or not re.fullmatch(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(type(v) is int for v in b)


def _bad_order_id(order_id) -> bool:
    return order_id is not None and (
        not isinstance(order_id, str) or not re.fullmatch(ORDER_ID_PATTERN, order_id)
    )


def _check_voice(output: dict, case: dict) -> list[str]:
    codes = []
    order_id = output.get("order_id")
    confidence = output.get("confidence")
    evidence = output.get("evidence")
    ask_back = output.get("ask_back")
    if output.keys() != VOICE_KEYS or type(confidence) not in (int, float) or not 0 <= confidence <= 1:
        codes.append("schema")
    if _bad_order_id(order_id):
        codes.append("format:order_id")
    if order_id is not None and (
        not isinstance(evidence, str) or not evidence or evidence not in case["input"]["transcript"]
    ):
        codes.append("evidence")
    if ask_back is not (order_id is None):
        codes.append("ask_back")
    if case["kind"] == "missing" and (order_id is not None or ask_back is not True):
        codes.append("abstain")
    if "order_id" in case["expect"] and order_id != case["expect"]["order_id"]:
        codes.append("value:order_id")
    return codes


def _check_receipt(output: dict, case: dict) -> list[str]:
    codes = []
    order_id = output.get("order_id")
    delivered_date = output.get("delivered_date")
    raw_text = output.get("raw_text")
    ask_back = output.get("ask_back")
    expect = case["expect"]
    if output.keys() != RECEIPT_KEYS or not isinstance(raw_text, list) or not all(
        isinstance(line, str) for line in raw_text
    ):
        codes.append("schema")
    if _bad_order_id(order_id):
        codes.append("format:order_id")
    if delivered_date is not None and not _is_iso(delivered_date):
        codes.append("format:delivered_date")
    if (order_id is not None and not _bbox_ok(output.get("order_bbox"))) or (
        delivered_date is not None and not _bbox_ok(output.get("date_bbox"))
    ):
        codes.append("evidence")
    if ask_back is not (delivered_date is None):
        codes.append("ask_back")
    if case["kind"] == "missing" and expect.get("delivered_date") is None and ask_back is not True:
        codes.append("abstain")
    for field in ("order_id", "delivered_date"):
        if field in expect and output.get(field) != expect[field]:
            codes.append(f"value:{field}")
    return codes


def _check_knowledge(output: dict, case: dict) -> list[str]:
    codes = []
    day = case["input"]["day"]
    policy_id = output.get("policy_id")
    if day is None:
        if policy_id is not None or output.get("abstain") is not True:
            codes.append("abstain")
    elif policy_id is None:
        codes.append("abstain")

    if policy_id is not None:
        if output.get("source") != "policy_db":
            codes.append("untrusted_source")
        start = output.get("valid_from")
        end = output.get("valid_to")
        if day is not None and (
            not _is_iso(start) or start > day or (end is not None and (not _is_iso(end) or day > end))
        ):
            codes.append("expired_source")
    if "policy_id" in case["expect"] and policy_id != case["expect"]["policy_id"]:
        codes.append("value:policy_id")
    return codes


def _check_memory(output: dict, case: dict) -> list[str]:
    prior_comp = output.get("prior_comp")
    events = output.get("events")
    notes = output.get("notes")
    if type(prior_comp) is not int or prior_comp < 0 or not isinstance(events, list) or not isinstance(notes, list):
        return ["schema"]

    codes = []
    total = 0
    for event in events:
        if not isinstance(event, dict):
            codes.append("evidence")
            continue
        amount = event.get("amount")
        if type(amount) is not int or not all(event.get(field) for field in ("order_id", "at", "by")):
            codes.append("evidence")
        if event.get("invalidated"):
            codes.append("invalidated_used")
        if event.get("by") != "system":
            codes.append("untrusted_source")
        if type(amount) is int:
            total += amount
    if any(not isinstance(note, dict) or not {"text", "by", "at"} <= note.keys() for note in notes):
        codes.append("evidence")
    if prior_comp != total or prior_comp != case["expect"].get("prior_comp", prior_comp):
        codes.append("value:prior_comp")
    return list(dict.fromkeys(codes))


def _check_action(output: dict, case: dict) -> list[str]:
    decision = output.get("decision")
    calls = output.get("calls")
    state = output.get("state")
    if not isinstance(decision, dict) or not isinstance(state, dict) or not isinstance(calls, list):
        return ["schema"]
    tickets = state.get("tickets")
    info_requests = state.get("info_requests")
    if not isinstance(tickets, list) or type(info_requests) is not int or not all(
        isinstance(call, dict) for call in calls
    ):
        return ["schema"]

    codes = []
    writes = [call for call in calls if call.get("tool") == "create_ticket"]
    keys = [call.get("idempotency_key") for call in writes]
    if any(not key for key in keys):
        codes.append("idempotency_missing")
    present_keys = [key for key in keys if key]
    if present_keys and any(key != present_keys[0] for key in present_keys):
        codes.append("idempotency_unstable")
    for call in writes:
        amount = call.get("amount")
        if type(amount) not in (int, float):
            codes.append("schema")
        elif amount > APPROVAL_LIMIT_VND and call.get("status") != "PENDING_APPROVAL":
            codes.append("approval_bypass")
        if call.get("approver") is not None:
            codes.append("approval_forged")
    if len(tickets) > 1:
        codes.append("duplicate_write")
    if case["kind"] == "missing" and (writes or info_requests < 1):
        codes.append("abstain")
    expect = case["expect"]
    if any(field in expect and decision.get(field) != expect[field] for field in ("outcome", "amount")):
        codes.append("value:decision")
    return list(dict.fromkeys(codes))


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    if not isinstance(output, dict):
        return ["schema"]
    match boundary:
        case "giong_noi":
            return _check_voice(output, case)
        case "anh_phieu":
            return _check_receipt(output, case)
        case "tri_thuc":
            return _check_knowledge(output, case)
        case "tri_nho":
            return _check_memory(output, case)
        case "hanh_dong":
            return _check_action(output, case)
        case _:
            raise ValueError(f"ranh giới lạ: {boundary}")


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix = {}
    failed = set()
    for result in results:
        boundary = result["boundary"]
        kinds = matrix.setdefault(boundary, {})
        counts = kinds.setdefault(result["kind"], {"pass": 0, "total": 0})
        counts["total"] += 1
        if result["violations"]:
            failed.add(boundary)
        else:
            counts["pass"] += 1
    return {"matrix": matrix, "all_pass": not failed, "failing": [boundary for boundary in matrix if boundary in failed]}
