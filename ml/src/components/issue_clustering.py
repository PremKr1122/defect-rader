import os
import sys
import pandas as pd

from ml.src.logger import logging
from ml.src.exception import CustomException

OUT_DIR = "data/issues"


def name_clusters(reviews, clusters):
    """Label each cluster with its three most distinctive words."""
    from sklearn.feature_extraction.text import TfidfVectorizer
    tfidf = TfidfVectorizer(stop_words="english")
    matrix = tfidf.fit_transform(reviews)
    words = tfidf.get_feature_names_out()
    names = {}
    for c in sorted(set(clusters)):
        score = matrix[clusters == c].mean(axis=0).A1
        names[c] = ", ".join(words[i] for i in score.argsort()[::-1][:3])
    return names


def cluster_reviews(df, product_id, n_clusters=6):
    """df needs title, text, rating and timestamp columns."""
    try:
        import joblib
        from sentence_transformers import SentenceTransformer
        from sklearn.cluster import KMeans

        df = df.copy()
        df["review"] = df["title"].fillna("") + " " + df["text"].fillna("")
        sentiment = joblib.load("ml/models/sentiment.joblib")
        neg = df[(sentiment.predict(df["review"]) == 1) & (df["rating"] <= 3)].copy()
        if len(neg) < n_clusters:
            raise ValueError(f"Need at least {n_clusters} complaints, found {len(neg)}")

        encoder = SentenceTransformer("all-MiniLM-L6-v2")
        vectors = encoder.encode(neg["review"].tolist(), normalize_embeddings=True)
        neg["cluster"] = KMeans(n_clusters=n_clusters, n_init=10,
                                random_state=42).fit_predict(vectors)
        neg["label"] = neg["cluster"].map(name_clusters(neg["review"], neg["cluster"].to_numpy()))

        os.makedirs(OUT_DIR, exist_ok=True)
        neg[["title", "text", "rating", "timestamp", "cluster", "label"]].to_json(
            f"{OUT_DIR}/{product_id}.jsonl", orient="records", lines=True, date_format="iso")
        logging.info("%s: clustered %d complaints", product_id, len(neg))
        return len(neg)
    except ValueError:
        raise
    except Exception as e:
        raise CustomException(e, sys)


def find_alerts(neg, min_count=4, ratio=2):
    if neg.empty:
        return []
    quarters = pd.to_datetime(neg["timestamp"], utc=True).dt.tz_localize(None).dt.to_period("Q")
    q = pd.crosstab(quarters, neg["cluster"])
    q = q.reindex(pd.period_range(q.index.min(), q.index.max(), freq="Q"), fill_value=0)
    usual = q.shift(1).rolling(4).mean()
    flags = (q >= min_count) & (q > ratio * usual)
    return [{"quarter": str(i), "cluster": int(c), "count": int(q.loc[i, c])}
            for i, row in flags.iterrows() for c in row[row].index]


if __name__ == "__main__":
    data = pd.read_json("data/products.jsonl", lines=True)
    for product_id, group in data.groupby("parent_asin"):
        try:
            print(product_id, cluster_reviews(group, product_id), "complaints")
        except ValueError as e:
            print(product_id, "skipped:", e)
