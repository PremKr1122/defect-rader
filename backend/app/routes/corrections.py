import os
import mysql.connector
from dotenv import load_dotenv
from fastapi import APIRouter
from pydantic import BaseModel, Field

load_dotenv()
router = APIRouter()


def get_db():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"), user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"), database="defect_radar")


class Correction(BaseModel):
    product_id: str = Field(pattern=r"^[A-Za-z0-9_]+$", max_length=40)
    review: str
    old_cluster: int = Field(ge=0, le=5)
    new_cluster: int = Field(ge=0, le=5)


@router.post("/corrections")
def save(c: Correction):
    db = get_db()
    try:
        db.cursor().execute(
            "INSERT INTO corrections (product_id, review, old_cluster, new_cluster) "
            "VALUES (%s, %s, %s, %s)",
            (c.product_id, c.review, c.old_cluster, c.new_cluster))
        db.commit()
    finally:
        db.close()
    return {"saved": True}
