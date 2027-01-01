import os
import mysql.connector
from dotenv import load_dotenv
from fastapi import APIRouter
from pydantic import BaseModel, Field

load_dotenv()
router = APIRouter()

class Correction(BaseModel):
    review: str
    old_cluster: int = Field(ge=0, le=5)
    new_cluster: int = Field(ge=0, le=5)

@router.post("/corrections")
def save(c: Correction):
    db = mysql.connector.connect(user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"), database="defect_radar")
    db.cursor().execute(
        "INSERT INTO corrections (review, old_cluster, new_cluster) VALUES (%s, %s, %s)",
        (c.review, c.old_cluster, c.new_cluster))
    db.commit()
    db.close()
    return {"saved": True}