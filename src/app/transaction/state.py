from typing import List

from sklearn.ensemble import IsolationForest
from sqlalchemy import select

from src.app.data_structures.hash_map import HashMap
from src.app.data_structures.segment_tree import SegmentTree
from src.app.database import SessionLocal
from src.app.transaction.dto import Transaction
from src.app.transaction.model import TransactionTicket


def build_tx_state(transactions: List[Transaction]) -> tuple[HashMap, SegmentTree]:
    tx_map = HashMap()
    seg_tree = SegmentTree(
        [tx.amount for tx in transactions],
        lambda x, y: x + y,
        0,
    )

    for tx in transactions:
        tx_map[tx.tx_id] = tx

    with SessionLocal() as db:
        tickets = db.scalars(select(TransactionTicket))
        for ticket in tickets:
            if ticket.frozen:
                tx_with_ticket = tx_map[ticket.tx_id]
                seg_tree.update(tx_with_ticket.row_id, 0)

    return tx_map, seg_tree


def build_tx_anomalies(
    transactions: List[Transaction],
    account_txs: dict[str, List[Transaction]],
) -> dict[str, tuple[int, float]]:
    X = [
        [tx.amount, len(account_txs[str(tx.nameOrig)]), len(account_txs[str(tx.nameDest)])]
        for tx in transactions
    ]
    model = IsolationForest(contamination=0.01, random_state=42)
    model.fit(X)
    decisions = model.decision_function(X)
    predictions = model.predict(X)
    return {
        tx.tx_id: (int(is_anom), round(float(dec), 2))
        for tx, is_anom, dec in zip(transactions, predictions, decisions)
    }
