from pydantic import BaseModel
from typing import List, Optional

class MoodAnalyzeRequest(BaseModel):
    text: str

class MoodAnalyzeResponse(BaseModel):
    mood: str
    confidence: float

class RecommendationItem(BaseModel):
    title: str
    score: float
    why: str
    genres: List[str]
    poster: Optional[str] = None

class QueryRequest(BaseModel):
    query: str
    user_id: Optional[int] = 1

class RateRequest(BaseModel):
    movie_id: int
    rating: float
    user_id: int = 1