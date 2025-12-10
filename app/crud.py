# app/crud.py — FINAL SAFE VERSION
from sqlalchemy.orm import Session
from sqlalchemy import func
from .models import Movie, Rating, UserMood
from .utils import MOOD_GENRE_MAP
from sentence_transformers import SentenceTransformer
from transformers import pipeline
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)

# Load models with fallback
embedding_model = None
mood_classifier = None

try:
    embedding_model = SentenceTransformer("BAAI/bge-small-en-v1.5")
except Exception as e:
    logger.error(f"Embedding model failed: {e}")

try:
    mood_classifier = pipeline("text-classification", model="j-hartmann/emotion-english-distilroberta-base", top_k=None)
except Exception as e:
    logger.error(f"Mood classifier failed: {e}")

def analyze_mood(text: str) -> Dict:
    if not mood_classifier:
        return {"mood": "neutral", "confidence": 0.0}
    try:
        results = mood_classifier(text)[0]
        top = max(results, key=lambda x: x["score"])
        return {"mood": top["label"].lower(), "confidence": top["score"]}
    except Exception as e:
        logger.error(f"Mood analysis error: {e}")
        return {"mood": "neutral", "confidence": 0.0}

def embed(text: str) -> np.ndarray:
    if not embedding_model:
        return np.zeros(384)
    try:
        return embedding_model.encode(text)
    except Exception as e:
        logger.error(f"Embedding error: {e}")
        return np.zeros(384)

def rag_search(db: Session, query_emb: np.ndarray, limit: int = 20) -> List[Movie]:
    try:
        return db.query(Movie).order_by(Movie.embedding.cosine_distance(query_emb)).limit(limit).all()
    except Exception as e:
        logger.error(f"RAG search error: {e}")
        return db.query(Movie).limit(limit).all()

def get_latest_mood(db: Session, user_id: int) -> str:
    try:
        mood_row = db.query(UserMood.mood)\
            .filter(UserMood.user_id == user_id)\
            .order_by(UserMood.timestamp.desc())\
            .first()
        if mood_row and mood_row[0]:
            return mood_row[0].lower()  # Ensure lowercase
        return "neutral"
    except Exception as e:
        logger.error(f"Get mood error: {e}")
        return "neutral"
def mood_match_score(mood: str, genres: List[str]) -> float:
    if not genres:
        return 0.0
    target = MOOD_GENRE_MAP.get(mood, [])
    return len(set(target) & set(genres)) / len(genres)

def avg_rating_score(db: Session, movie_id: int) -> float:
    try:
        avg = db.query(func.avg(Rating.rating)).filter(Rating.movie_id == movie_id).scalar()
        return (avg or 3.0) / 5.0
    except Exception as e:
        return 0.5

def hybrid_recommend(db: Session, user_id: int, query: str = None, top_k: int = 10) -> List[dict]:
    mood = get_latest_mood(db, user_id)
    candidates = db.query(Movie).all()  # Fallback to all movies

    if query:
        try:
            query_emb = embed(query)
            candidates = rag_search(db, query_emb, 30)
        except Exception as e:
            logger.error(f"Query processing error: {e}")

    results = []
    query_emb = embed(query) if query else None

    for movie in candidates:
        try:
            # Safe RAG score
            rag_score = 0.5
            if query_emb is not None and movie.embedding:
                movie_emb = np.frombuffer(movie.embedding, dtype=np.float32)
                if len(movie_emb) == len(query_emb):
                    rag_score = max(0.0, cosine_similarity([query_emb], [movie_emb])[0][0])

            collab_score = avg_rating_score(db, movie.id)
            mood_score = mood_match_score(mood, movie.genre or [])

            final_score = 0.35 * rag_score + 0.35 * collab_score + 0.30 * mood_score

            results.append({
                "title": movie.title or "Unknown",
                "score": round(final_score, 4),
                "why": f"Matches mood '{mood}' • Semantic relevance",
                "genres": movie.genre or [],
                "poster": movie.poster_url or ""
            })
        except Exception as e:
            logger.error(f"Scoring movie error: {e}")
            continue

    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:top_k]

def save_user_mood(db: Session, user_id: int, mood: str, confidence: float):
    try:
        new_mood = UserMood(
            user_id=user_id,
            mood=mood,
            confidence=confidence
        )
        db.add(new_mood)
        db.commit()  # Critical!
        db.refresh(new_mood)
        logger.info(f"Mood '{mood}' saved for user {user_id}")
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to save mood for user {user_id}: {e}")
        raise  # Re-raise so endpoint can handle it