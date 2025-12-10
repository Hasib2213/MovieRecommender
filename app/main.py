from fastapi import FastAPI
from app.api.v1 import mood, recommend, rating
from app.models import Base
from app.database import engine

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Mood-Aware Movie Recommender",
    description="RAG + Mood + Hybrid Recommendations",
    version="1.0.0"
)

app.include_router(mood.router, prefix="/api/v1")
app.include_router(recommend.router, prefix="/api/v1")
app.include_router(rating.router, prefix="/api/v1")

@app.get("/")
def root():
    return {"message": "Mood Movie Recommender API - /docs for Swagger"}