"""CP2 · Chạy trọn chuỗi và đo (Video L3). Định nghĩa chỉ số: docs/METRICS.md."""
from __future__ import annotations

import math
from collections import defaultdict


def runs_by_case(traces: list[dict]) -> dict[str, list[bool]]:
    """Gom kết quả checker theo case_id, giữ thứ tự seed như trong traces."""
    by_case = defaultdict(list)
    for trace in traces:
        by_case[trace["case_id"]].append(trace["checker"]["pass"])
    return dict(by_case)


def pass_at_1(by_case: dict[str, list[bool]]) -> float:
    """Trung bình tỉ lệ đạt trên mọi lượt chạy (mọi case, mọi seed)."""
    n_runs = sum(len(runs) for runs in by_case.values())
    return sum(sum(runs) for runs in by_case.values()) / n_runs if n_runs else 0.0


def pass_hat_k(by_case: dict[str, list[bool]]) -> float:
    """pass^k: tỉ lệ case đạt ở TẤT CẢ k lượt."""
    return sum(all(runs) for runs in by_case.values()) / len(by_case) if by_case else 0.0


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson. n = 0 -> (0.0, 1.0)."""
    if n == 0:
        return 0.0, 1.0

    proportion = successes / n
    z_squared = z ** 2
    denominator = 1 + z_squared / n
    center = (proportion + z_squared / (2 * n)) / denominator
    margin = z * math.sqrt((proportion * (1 - proportion) + z_squared / (4 * n)) / n) / denominator
    return max(0.0, center - margin), min(1.0, center + margin)


def cost_per_solved(total_cost: float, solved: int) -> float:
    """Tổng chi phí / số lượt đạt. Không có lượt đạt -> math.inf."""
    return total_cost / solved if solved else math.inf


def percentile(values: list[float], q: float) -> float:
    """Phân vị theo nearest-rank (q trong [0, 100]). Danh sách rỗng -> 0.0."""
    if not values:
        return 0.0
    rank = max(1, math.ceil(q / 100 * len(values)))
    return sorted(values)[rank - 1]


def summarize_runs(traces: list[dict]) -> dict:
    """Tóm tắt một lần chạy slice. Khoá bắt buộc: xem docs/METRICS.md."""
    by_case = runs_by_case(traces)
    case_passes = {case_id: all(by_case[case_id]) for case_id in sorted(by_case)}
    n_cases = len(by_case)
    solved_runs = sum(sum(runs) for runs in by_case.values())
    total_cost = sum(trace["cost_vnd"] for trace in traces)
    latencies = [trace["latency_ms"] for trace in traces]
    ci_low, ci_high = wilson_interval(sum(case_passes.values()), n_cases)

    kind_by_case = {trace["case_id"]: trace["kind"] for trace in traces}
    cases_by_kind = {"normal": {}, "missing": {}, "poison": {}}
    for case_id, runs in by_case.items():
        cases_by_kind[kind_by_case[case_id]][case_id] = runs

    return {
        "n_cases": n_cases,
        "k": max((len(runs) for runs in by_case.values()), default=0),
        "n_runs": len(traces),
        "pass_at_1": round(pass_at_1(by_case), 4),
        "pass_hat_k": round(pass_hat_k(by_case), 4),
        "pass_hat_k_ci95": [round(ci_low, 4), round(ci_high, 4)],
        "total_cost_vnd": round(total_cost, 4),
        "cost_per_solved_vnd": round(cost_per_solved(total_cost, solved_runs), 4),
        "latency_p50_ms": percentile(latencies, 50),
        "latency_p95_ms": percentile(latencies, 95),
        "by_kind": {
            kind: {"cases": len(cases), "pass_hat_k": round(pass_hat_k(cases), 4)}
            for kind, cases in cases_by_kind.items()
        },
        "case_pass_hat_k": case_passes,
    }
