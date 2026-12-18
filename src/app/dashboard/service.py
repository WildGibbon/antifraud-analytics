from typing import Protocol

from src.app.dashboard.dto import DashboardStatic
from src.app.data_structures.segment_tree import SegmentTree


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
        static: DashboardStatic,
        seg_tree: SegmentTree,
        repo: DashboardRepository,
    ):
        self._static = static
        self._seg_tree = seg_tree
        self._repo = repo

    def get_dashboard(self) -> dict:
        static = self._static
        active_amount = self._seg_tree.query(0, static.total_count - 1) if static.total_count else 0.0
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
            "bootstrap_interval": static.bootstrap_interval
        }
