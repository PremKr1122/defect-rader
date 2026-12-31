import sys
import joblib
import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.cluster import KMeans

from ml.src.logger import logging
from ml.src.exception import CustomException


def cluster_issues(product_id, n_clusters=6):
    try:
        df = pd.read_json("data/products.jsonl", lines=True)
        df = df[df["parent_asin"] == product_id].copy()
        df["review"] = df["title"] + " " + df["text"]

        sentiment = joblib.load("ml/models/sentiment.joblib")
        neg = df[(sentiment.predict(df["review"]) == 1) & (df["rating"] <= 3)].copy()

        encoder = SentenceTransformer("all-MiniLM-L6-v2")
        vectors = encoder.encode(neg["review"].tolist(), normalize_embeddings=True)
        neg["cluster"] = KMeans(n_clusters=n_clusters, n_init=10,
                                random_state=42).fit_predict(vectors)

        logging.info("Clustered %d complaints", len(neg))
        return neg
    except Exception as e:
        raise CustomException(e, sys)


def find_alerts(neg, min_count=4, ratio=2):
    q = pd.crosstab(neg["timestamp"].dt.to_period("Q"), neg["cluster"])
    q = q.reindex(pd.period_range(q.index.min(), q.index.max(), freq="Q"), fill_value=0)
    usual = q.shift(1).rolling(4).mean()
    flags = (q >= min_count) & (q > ratio * usual)
    return [{"quarter": str(i), "cluster": int(c), "count": int(q.loc[i, c])}
            for i, row in flags.iterrows() for c in row[row].index]


if __name__ == "__main__":
    neg = cluster_issues("B0B3DB5HTC")
    neg.to_json("data/issues.jsonl", orient="records", lines=True, date_format="iso")
    print(find_alerts(neg))