import uuid
import pandas as pd
from fastapi import APIRouter, HTTPException, UploadFile

from ml.src.components.issue_clustering import cluster_reviews

router = APIRouter()
NEEDED = {"title", "text", "rating", "timestamp"}


@router.post("/upload")
def upload(file: UploadFile):
    if file.size and file.size > 5_000_000:
        raise HTTPException(413, "File must be under 5 MB")
    try:
        df = pd.read_csv(file.file)
        if not NEEDED <= set(df.columns):
            raise ValueError("CSV needs columns: title, text, rating, timestamp")
        df["rating"] = pd.to_numeric(df["rating"])
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        df = df.dropna(subset=["text", "rating", "timestamp"])
        product_id = f"upload_{uuid.uuid4().hex[:8]}"
        cluster_reviews(df, product_id)
    except ValueError as e:
        raise HTTPException(400, str(e))
    return {"product_id": product_id}
