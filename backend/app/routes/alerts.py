import pandas as pd
from fastapi import APIRouter, HTTPException

from ml.src.components.issue_clustering import find_alerts

router = APIRouter()

# check these against your printed examples
NAMES = {0: "Packaging / missing items", 1: "Size and fit",
         2: "Quality / water flow", 3: "Rust and residue",
         4: "Doesn't fit or work", 5: "Taste / filtering"}


def load_issues():
    try:
        return pd.read_json("data/issues.jsonl", lines=True)
    except FileNotFoundError:
        raise HTTPException(503, "Run issue_clustering first")


@router.get("/alerts")
def alerts():
    return [{**a, "issue": NAMES[a["cluster"]]} for a in find_alerts(load_issues())]


@router.get("/issues/{cluster}/reviews")
def reviews(cluster: int, limit: int = 10):
    df = load_issues()
    rows = df[df["cluster"] == cluster].sort_values("timestamp", ascending=False)
    rows = rows.head(limit)[["rating", "title", "text", "timestamp"]]
    return rows.astype({"timestamp": str}).to_dict(orient="records")