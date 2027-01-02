import pandas as pd


def read_jsonl(path):
    return pd.read_json(path, lines=True)


def join_review(df):
    """Title and text as one string, the format the model was trained on."""
    return df["title"].fillna("") + " " + df["text"].fillna("")
