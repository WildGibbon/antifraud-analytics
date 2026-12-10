from collections import Counter, defaultdict
import heapq
from typing import Protocol

import numpy as np

from src.app.dashboard.dto import DashboardStatic
from src.app.data_structures.bootstrap import bootstrap
from src.app.data_structures.segment_tree import SegmentTree
from src.app.transaction.dto import Transaction


def build_dashboard_static(transactions: list[Transaction]) -> DashboardStatic:
    total_count = len(transactions)
    total_amount = 0.0
    fraud_count = 0
    fraud_amount = 0.0
    type_counts: Counter[str] = Counter()
    type_amounts: defaultdict[str, float] = defaultdict(float)
    hour_amounts: defaultdict[int, float] = defaultdict(float)
    hour_fraud: defaultdict[int, float] = defaultdict(float)


    for tx in transactions:
        total_amount += tx.amount
        type_counts[tx.type] += 1
        type_amounts[tx.type] += tx.amount
        hour_amounts[tx.step] += tx.amount

        if tx.isFraud:
            fraud_count += 1
            fraud_amount += tx.amount
            hour_fraud[tx.step] += tx.amount

    types_labels = sorted(type_counts, key=lambda t: type_counts[t], reverse=True)
    hours_labels = sorted(hour_amounts)

    amounts = [tx.amount for tx in transactions]
    boot = bootstrap(amounts, repeats=1000, statistic=np.mean, seed=42)
    low, high = np.percentile(boot, [2.5, 97.5])

    return DashboardStatic(
        total_count=total_count,
        total_amount=total_amount,
        fraud_count=fraud_count,
        fraud_amount=fraud_amount,
        fraud_percent=round(fraud_count / total_count * 100, 2) if total_count else 0.0,
        types_labels=types_labels,
        types_counts=[type_counts[t] for t in types_labels],
        types_amounts=[round(type_amounts[t], 2) for t in types_labels],
        hours_labels=hours_labels,
        hours_amounts=[round(hour_amounts[h], 2) for h in hours_labels],
        hours_fraud_amounts=[round(hour_fraud[h], 2) for h in hours_labels],
        top_transactions=heapq.nlargest(15, transactions, key=lambda tx: tx.amount),
        min_step=hours_labels[0] if hours_labels else 0,
        max_step=hours_labels[-1] if hours_labels else 0,
        bootstrap_interval=(int(low), int(high))
    )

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
