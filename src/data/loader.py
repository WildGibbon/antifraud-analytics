from pathlib import Path

import pandas as pd

from src.app.data_structures.hash_map import HashMap
from src.app.transaction.dto import Transaction

dataset_name = "dataset_saml.csv"
dataset_path = Path(__file__).resolve().parent / dataset_name

df = pd.read_csv(dataset_path)

def load_transactions():
    return [Transaction(**row) for row in df.to_dict(orient='records')]
