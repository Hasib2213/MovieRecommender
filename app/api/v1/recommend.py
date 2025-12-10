from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app import crud, schemas
from app.database import get_db
import logging

router = APIRouter()

# Set up logging for debugging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@router.post("/query")
def query_recommendations(
    request: schemas.QueryRequest,
    db: Session = Depends(get_db)
):
    try:
        # Analyze mood with error handling
        mood_info = {"mood": "neutral", "confidence": 0.0}
        try:
            mood_info = crud.analyze_mood(request.query)
            logger.info(f"Mood detected: {mood_info['mood']} with confidence {mood_info['confidence']:.4f}")
        except Exception as e:
            logger.error(f"Mood analysis failed: {e}")

        # Save mood with commit
        try:
            crud.save_user_mood(db, request.user_id, mood_info['mood'], mood_info['confidence'])
            db.commit()  # <-- ADD THIS LINE
            logger.info(f"Mood saved successfully for user {request.user_id}")
        except Exception as e:
            logger.error(f"Failed to save mood: {e}")
            db.rollback()  # Rollback on error

        # Get recommendations
        try:
            recommendations = crud.hybrid_recommend(
                db=db,
                user_id=request.user_id,
                query=request.query
            )
            if not recommendations:
                logger.warning("No recommendations, using fallback")
                recommendations = crud.hybrid_recommend(db=db, user_id=request.user_id)
            return recommendations or []
        except Exception as e:
            logger.error(f"Recommendation generation failed: {e}")
            # Fallback to basic recommendations
            movies = db.query(crud.Movie).all()
            return [
                {
                    "title": m.title or "Unknown",
                    "score": 0.5,
                    "why": "Fallback recommendation",
                    "genres": m.genre or [],
                    "poster": m.poster_url or ""
                } for m in movies
            ]

    except Exception as e:
        logger.error(f"Unexpected error in /query: {e}")
        return []
@router.get("/recommend/{user_id}")
def recommend_for_user(user_id: int, db: Session = Depends(get_db)):
    try:
        recommendations = crud.hybrid_recommend(db, user_id)
        if not recommendations:
            logger.warning("No recommendations for user, returning fallback")
            recommendations = crud.get_recommendations(db, user_id, None)
        return recommendations
    except Exception as e:
        logger.error(f"Unexpected error in recommend_for_user: {e}")
        return []  # Fallback