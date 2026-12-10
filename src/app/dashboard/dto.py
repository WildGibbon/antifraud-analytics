from dataclasses import dataclass
from typing import List
from src.app.transaction.dto import Transaction


@dataclass(slots=True)
class DashboardStatic:
    total_count: int
    total_amount: float
    fraud_count: int
    fraud_amount: float
    fraud_percent: float
    types_labels: List[str]
    types_counts: List[int]
    types_amounts: List[float]
    hours_labels: List[int]
    hours_amounts: List[float]
    hours_fraud_amounts: List[float]
    top_transactions: List[Transaction]
    min_step: int
    max_step: int
    bootstrap_interval: tuple[int, int]