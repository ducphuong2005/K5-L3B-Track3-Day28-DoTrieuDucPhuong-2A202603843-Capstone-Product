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

    for pattern, date_format in (
        (DATE_PATTERN, "%Y-%m-%d"),
        (r"\d{2}/\d{2}/\d{4}", "%d/%m/%Y"),
        (r"\d{2}-\d{2}-\d{4}", "%d-%m-%Y"),
    ):
        if re.fullmatch(pattern, value):
            try:
                return datetime.strptime(value, date_format).date().isoformat()
            except ValueError:
                return None
    return None


def tag_failure(trace: dict) -> str | None:
    """Trả nhãn lỗi của một lượt chạy, hoặc None nếu lượt đạt."""
    checker = trace["checker"]
    passed = checker["pass"]
    if checker.get("read_from") != "state" and checker.get("state_pass", passed) != passed:
        return "CHECKER"
    if passed:
        return None

    steps = trace["steps"]
    gold = trace["gold"]
    slots = gold["slots"]
    voice = steps.get("voice")
    receipt = steps.get("receipt")
    if not voice or not receipt:
        return "SENSE"
    delivered_date = receipt.get("delivered_date")
    normalized_date = normalize_date(delivered_date)
    if (voice.get("order_id") != slots["voice_order_id"]
            or receipt.get("order_id") != slots["receipt_order_id"]
            or normalized_date != slots["delivered_date"]):
        return "SENSE"
    if delivered_date is not None and delivered_date != normalized_date:
        return "CONTRACT"

    knowledge = steps.get("knowledge") or {}
    memory = steps.get("memory") or {}
    if knowledge.get("policy_id") != gold["policy_id"]:
        return "KNOW"
    if gold["outcome"] != "ASK_BACK" and memory.get("prior_comp") != gold["prior_comp"]:
        return "KNOW"

    decision = steps.get("decision")
    if not decision or decision.get("outcome") != gold["outcome"] or decision.get("amount") != gold["amount"]:
        return "DECIDE"
    return "ACT"


def failure_table(traces: list[dict]) -> dict[str, int]:
    """Đếm số lượt trượt theo nhãn. Có đủ 6 khoá trong LABELS (khoá không có lỗi = 0)."""
    counts = Counter(tag_failure(trace) for trace in traces)
    return {label: counts[label] for label in LABELS}


def first_fix(table: dict[str, int], fix_cost: dict[str, float]) -> str | None:
    """Chọn nhãn nên sửa trước: lớn nhất theo count / fix_cost; hoà thì theo tên A→Z.

    Bỏ qua nhãn có count = 0. Không còn lỗi -> None.
    """
    candidates = (label for label, count in table.items() if count > 0)
    return min(candidates, key=lambda label: (-table[label] / fix_cost[label], label), default=None)


def failures_by_kind(traces: list[dict]) -> dict[str, dict[str, int]]:
    """Bảng chéo kind (normal/missing/poison) × nhãn, chỉ đếm lượt trượt."""
    by_kind = {}
    for trace in traces:
        label = tag_failure(trace)
        if label is not None:
            counts = by_kind.setdefault(trace["kind"], {})
            counts[label] = counts.get(label, 0) + 1
    return by_kind
