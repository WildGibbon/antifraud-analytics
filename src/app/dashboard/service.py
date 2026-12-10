import heapq
from typing import List, Protocol

from src.app.dashboard.dto import DashboardStatic
from src.app.data_structures.segment_tree import SegmentTree
from src.app.transaction.dto import Transaction


class DashboardRepository(Protocol):
    def get_tickets_count(self) -> int:
        ...

    def get_frozen_count(self) -> int:
        ...

    def get_frozen_tx_ids(self) -> set[str]:
        ...


class DashboardService:
    def __init__(
        self,
        records: List[Transaction],
        seg_tree: SegmentTree,
        repo: DashboardRepository,
        state,
    ):
        self._records = records
        self._seg_tree = seg_tree
        self._repo = repo
        self._state = state
        self._dashboard_cache: DashboardStatic | None = getattr(state, "dashboard_cache", None)
        self._steps: List[int] = getattr(state, "steps", [])

    def _build_static(self) -> DashboardStatic:
        total_count = len(self._records)
        total_amount = 0.0
        fraud_count = 0
        fraud_amount = 0.0
        type_counts_map: dict[str, int] = {}
        type_amounts_map: dict[str, float] = {}
        hour_amounts_map: dict[int, float] = {}
        hour_fraud_map: dict[int, float] = {}

        for tx in self._records:
            total_amount += tx.amount
            if tx.isFraud:
                fraud_count += 1
                fraud_amount += tx.amount

            type_counts_map[tx.type] = type_counts_map.get(tx.type, 0) + 1
            type_amounts_map[tx.type] = type_amounts_map.get(tx.type, 0.0) + tx.amount
            hour_amounts_map[tx.step] = hour_amounts_map.get(tx.step, 0.0) + tx.amount

            if tx.isFraud:
                hour_fraud_map[tx.step] = hour_fraud_map.get(tx.step, 0.0) + tx.amount

        fraud_percent = round(fraud_count / total_count * 100, 2) if total_count > 0 else 0.0

        types_order = ["PAYMENT", "TRANSFER", "CASH_OUT", "CASH_IN", "DEBIT"]
        types_labels = [t for t in types_order if t in type_counts_map]
        for t in type_counts_map:
            if t not in types_labels:
                types_labels.append(t)

        types_counts = [type_counts_map[t] for t in types_labels]
        types_amounts = [round(type_amounts_map[t], 2) for t in types_labels]

        hours_labels = sorted(hour_amounts_map.keys())
        hours_amounts = [round(hour_amounts_map[h], 2) for h in hours_labels]
        hours_fraud_amounts = [round(hour_fraud_map.get(h, 0.0), 2) for h in hours_labels]

        top_transactions = heapq.nlargest(
            15,
            (tx for tx in self._records if tx.type in ("TRANSFER", "CASH_OUT")),
            key=lambda tx: tx.amount,
        )

        min_step = self._records[0].step if total_count > 0 else 0
        max_step = self._records[-1].step if total_count > 0 else 0

        return DashboardStatic(
            total_count=total_count,
            total_amount=total_amount,
            fraud_count=fraud_count,
            fraud_amount=fraud_amount,
            fraud_percent=fraud_percent,
            types_labels=types_labels,
            types_counts=types_counts,
            types_amounts=types_amounts,
            hours_labels=hours_labels,
            hours_amounts=hours_amounts,
            hours_fraud_amounts=hours_fraud_amounts,
            top_transactions=top_transactions,
            min_step=min_step,
            max_step=max_step,
        )

    def _ensure_cache(self) -> DashboardStatic:
        if self._dashboard_cache is None:
            self._dashboard_cache = self._build_static()
            self._steps = [tx.step for tx in self._records]
            self._state.dashboard_cache = self._dashboard_cache
            self._state.steps = self._steps

        return self._dashboard_cache

    def get_dashboard(self) -> dict:
        static = self._ensure_cache()
        active_amount = self._seg_tree.query(0, len(self._records) - 1) if self._records else 0.0
        frozen_amount = max(0.0, round(static.total_amount - active_amount, 2))

        return {
            "total_count": static.total_count,
            "total_amount": round(static.total_amount, 2),
            "fraud_count": static.fraud_count,
            "fraud_amount": round(static.fraud_amount, 2),
            "fraud_percent": static.fraud_percent,
            "types_labels": static.types_labels,
            "types_counts": static.types_counts,
            "types_amounts": static.types_amounts,
            "hours_labels": static.hours_labels,
            "hours_amounts": static.hours_amounts,
            "hours_fraud_amounts": static.hours_fraud_amounts,
            "top_transactions": static.top_transactions,
            "min_step": static.min_step,
            "max_step": static.max_step,
            "active_amount": round(active_amount, 2),
            "frozen_amount": frozen_amount,
            "tickets_count": self._repo.get_tickets_count(),
            "frozen_count": self._repo.get_frozen_count(),
        }
