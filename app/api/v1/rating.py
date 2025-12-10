from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app import schemas, models
from app.database import get_db

router = APIRouter()

@router.post("/rate")
def rate_movie(request: schemas.RateRequest, db: Session = Depends(get_db)):
    rating = models.Rating(
        user_id=request.user_id,
        movie_id=request.movie_id,
        rating=request.rating
    )
    db.add(rating)
    db.commit()
    return {"status": "rated"}