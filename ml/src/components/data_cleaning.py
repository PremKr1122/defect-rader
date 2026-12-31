import sys
import pandas as pd

from ml.src.logger import logging
from ml.src.exception import CustomException


def clean_text(text):
    return (text.str.replace(r"<br\s*/?>", " ", regex=True)
                .str.replace(r"\[\[VIDEOID:.*?\]\]", " ", regex=True)
                .str.strip())


def build_product_data(n_products=20):
    try:
        sample = pd.read_json("data/sample.jsonl", lines=True)
        top = sample["parent_asin"].value_counts().head(n_products).index

        reader = pd.read_json("data/Appliances.jsonl", lines=True, chunksize=100_000)
        df = pd.concat(chunk[chunk["parent_asin"].isin(top)] for chunk in reader)

        df["text"] = clean_text(df["text"])
        df = df[df["text"] != ""]
        df = df.drop_duplicates(subset=["user_id", "parent_asin", "text"])
        df = df.drop(columns=["user_id"])

        df.to_json("data/products.jsonl", orient="records", lines=True, date_format="iso")
        logging.info("Saved %d reviews", len(df))
        return df
    except Exception as e:
        raise CustomException(e, sys)


if __name__ == "__main__":
    df = build_product_data()
    print(df.shape)
    print(df["parent_asin"].value_counts())