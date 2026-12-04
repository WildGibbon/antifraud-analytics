from dataclasses import dataclass

@dataclass(slots=True)
class Transaction:
    row_id: int
    tx_id: str
    step : int
    type: str
    amount: float

    nameOrig: str
    oldbalanceOrg: float

    nameDest: str
    oldbalanceDest: float

    isFraud: bool
    isFlaggedFraud: bool
    comment: str | None = None
    isFrozen: bool = False
