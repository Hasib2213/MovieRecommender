from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app import crud, schemas
from app.database import get_db

router = APIRouter()

@router.post("/mood/analyze", response_model=schemas.MoodAnalyzeResponse)
def analyze_mood(request: schemas.MoodAnalyzeRequest):
    result = crud.analyze_mood(request.text)
    return result