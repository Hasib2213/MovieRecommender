# Mood-Aware Movie Recommender (RAG + FastAPI + pgvector)

A smart movie recommendation engine that understands your mood and natural language queries.

### Features
- Mood detection from text ("I'm sad and lonely")
- RAG-powered semantic search ("heartwarming movie with dogs")
- Hybrid scoring: Content + Collaborative + Mood + RAG
- pgvector + sentence-transformers for blazing-fast similarity
- Production-ready structure

### Run
```bash
cp .env.example .env
docker-compose up --build
python scripts/init_db.py   # Seed movies + embeddings
# Open http://localhost:8000/docs