from collections import Counter, defaultdict
import heapq

import numpy as np

from src.app.dashboard.dto import DashboardStatic
from src.app.data_structures.bootstrap import bootstrap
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
        bootstrap_interval=(int(low), int(high)),
    )
