from collections import defaultdict

from sqlalchemy import select

from src.app.data_structures.min_hash import MinHash
from src.app.data_structures.pagerank import build_account_graph, personalized_pagerank
from src.app.database import SessionLocal
from src.app.transaction.dto import Transaction
from src.app.transaction.model import TransactionTicket


def build_account_txs(transactions: list[Transaction]) -> dict[str, list[Transaction]]:
    account_txs = defaultdict(list)
    for tx in transactions:
        orig = str(tx.nameOrig)
        dest = str(tx.nameDest)
        account_txs[orig].append(tx)
        if dest != orig:
            account_txs[dest].append(tx)
    return account_txs


def build_minhash(account_txs: dict[str, list[Transaction]]) -> MinHash:
    minhash = MinHash()
    for account, txs in account_txs.items():
        neighbors = {
            str(tx.nameDest) if str(tx.nameOrig) == account else str(tx.nameOrig)
            for tx in txs
        }
        if len(neighbors) >= 2:
            minhash.add(account, neighbors)
    return minhash


def compute_pagerank_scores(
    graph: dict[str, list[str]],
    tx_map,
    flagged_tx_ids: set[str] | None = None,
) -> dict[str, float]:
    if flagged_tx_ids is None:
        with SessionLocal() as db:
            flagged_tx_ids = set(
                db.scalars(
                    select(TransactionTicket.tx_id).where(TransactionTicket.flagged_fraud == True)
                ).all()
            )

    seeds = set()
    for tx_id in flagged_tx_ids:
        try:
            tx = tx_map[tx_id]
            seeds.add(str(tx.nameOrig))
            seeds.add(str(tx.nameDest))
        except Exception:
            continue

    return personalized_pagerank(graph, seeds)


def build_pagerank_state(
    account_txs: dict[str, list[Transaction]],
    tx_map,
) -> tuple[dict[str, list[str]], dict[str, float]]:
    graph = build_account_graph(account_txs)
    scores = compute_pagerank_scores(graph, tx_map)
    return graph, scores
