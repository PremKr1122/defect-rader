import os
import re
import pandas as pd
from fastapi import APIRouter, HTTPException

from ml.src.components.issue_clustering import OUT_DIR, find_alerts
from backend.app.routes.corrections import get_db

router = APIRouter()


def load_issues(product_id):
    path = f"{OUT_DIR}/{product_id}.jsonl"
    if not re.fullmatch(r"[A-Za-z0-9_]+", product_id) or not os.path.exists(path):
        raise HTTPException(404, "Unknown product")
    df = pd.read_json(path, lines=True)
    names = dict(zip(df["cluster"], df["label"]))

    db = get_db()
    try:
        cur = db.cursor()
        cur.execute("SELECT review, new_cluster FROM corrections "
                    "WHERE product_id = %s ORDER BY id", (product_id,))
        latest = dict(cur.fetchall())
    finally:
        db.close()
    df["cluster"] = df["text"].map(latest).fillna(df["cluster"]).astype(int)
    return df, {int(k): v for k, v in names.items()}


@router.get("/products")
def products():
    if not os.path.isdir(OUT_DIR):
        return []
    return sorted(f[:-6] for f in os.listdir(OUT_DIR) if f.endswith(".jsonl"))


@router.get("/products/{product_id}")
def summary(product_id: str):
    df, names = load_issues(product_id)
    return {"complaints": len(df), "issues": names,
            "alerts": [{**a, "issue": names[a["cluster"]]} for a in find_alerts(df)]}


@router.get("/products/{product_id}/issues/{cluster}")
def reviews(product_id: str, cluster: int, limit: int = 10):
    df, _ = load_issues(product_id)
    rows = df[df["cluster"] == cluster].sort_values("timestamp", ascending=False)
    rows = rows.head(max(1, min(limit, 50)))[["rating", "title", "text", "timestamp"]]
    return rows.fillna("").astype({"timestamp": str}).to_dict(orient="records")
