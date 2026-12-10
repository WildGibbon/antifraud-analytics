import pandas as pd

from src.app.data_structures.hash_map import HashMap
from src.app.transaction.dto import Transaction

df = pd.read_csv("src/data/dataset_saml.csv")

def load_transactions():
    return [Transaction(**row) for row in df.to_dict(orient='records')]
