import os
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

from ml.src.components.model_evaluation import evaluate
from ml.src.utils import join_review, read_jsonl


def prepare(df):
    df = df[df["rating"] != 3].copy()
    df["negative"] = (df["rating"] <= 2).astype(int)
    df["review"] = join_review(df)
    return df


def train():
    sample = read_jsonl("data/sample.jsonl")
    test = read_jsonl("data/products.jsonl")
    train_df = prepare(sample[~sample["parent_asin"].isin(test["parent_asin"])])
    test = prepare(test)
    model = make_pipeline(
        TfidfVectorizer(ngram_range=(1, 2), min_df=3, max_features=50_000),
        LogisticRegression(class_weight="balanced", max_iter=1000))
    model.fit(train_df["review"], train_df["negative"])
    evaluate(model, test["review"], test["negative"])
    os.makedirs("ml/models", exist_ok=True)
    joblib.dump(model, "ml/models/sentiment.joblib")


if __name__ == "__main__":
    train()
