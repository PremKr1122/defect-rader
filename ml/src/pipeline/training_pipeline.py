"""Builds everything from data/Appliances.jsonl and data/sample.jsonl."""
from ml.src.components.data_cleaning import build_product_data
from ml.src.components.issue_clustering import cluster_reviews
from ml.src.components.sentiment_model import train


def run():
    products = build_product_data()
    train()
    for product_id, group in products.groupby("parent_asin"):
        try:
            cluster_reviews(group, product_id)
        except ValueError as e:
            print(product_id, "skipped:", e)


if __name__ == "__main__":
    run()
