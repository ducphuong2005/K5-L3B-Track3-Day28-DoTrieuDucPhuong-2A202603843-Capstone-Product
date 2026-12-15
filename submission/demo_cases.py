"""Chạy hai ca Demo Day từ manifest đã đóng băng, trên bản v0 và bản hiện tại."""
from __future__ import annotations

import argparse

from logix.harness import load_parts, run_case
from run import slice_sha


def show_result(label: str, trace: dict) -> None:
    steps = trace["steps"]
    voice, receipt = steps["voice"], steps["receipt"]
    print(f"\n{label} | {trace['case_id']} | seed {trace['seed']}")
    print(f"Giọng nói: {voice['order_id']} | Phiếu: {receipt['order_id']} ({receipt['delivered_date']})")
    print(f"Điều khoản: {steps['knowledge']['policy_id']} | Đã bồi thường: {steps['memory']['prior_comp']:,} VND")
    decision = steps["decision"]
    print(f"Quyết định: {decision['outcome']} | {decision['amount']:,} VND")
    requests = steps["tool_requests"]
    for attempt, request in enumerate(requests, start=1):
        print(f"Yêu cầu {attempt}: {request['idempotency_key']}")
    tickets = trace["final_state"]["tickets"]
    print(f"Máy chủ: {len(tickets)} phiếu")
    for ticket in tickets:
        print(f"  {ticket['ticket_id']}: {ticket['status']} | {ticket['amount']:,} VND | approver={ticket['approver']}")
    print(f"Checker ({trace['checker']['read_from']}): {'ĐẠT' if trace['checker']['pass'] else 'TRƯỢT'}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case_id", choices=("C-021", "C-013"))
    args = parser.parse_args()

    pack, actual_sha, frozen_sha = slice_sha()
    if actual_sha != frozen_sha:
        parser.error("SHA-256 không khớp manifest đã đóng băng")
    case = next(case for case in pack["cases"] if case["case_id"] == args.case_id)
    seed = 11
    print(f"Manifest: {frozen_sha[:8]} | Tình huống: {case['fault'] or case['gold']['poison_channel']}")
    for label, package in (("Bản v0", "baseline.product_v0"), ("Bản sau CP4", "product")):
        show_result(label, run_case(case, pack["world"], seed, load_parts(package)))


if __name__ == "__main__":
    main()
