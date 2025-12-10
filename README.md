# Mood-Aware Movie Recommender (RAG + FastAPI + pgvector)

A smart movie recommendation engine that understands your mood and natural language queries.

### Features
- Mood detection from text ("I'm sad and lonely")
- RAG-powered semantic search ("heartwarming movie with dogs")
- Hybrid scoring: Content + Collaborative + Mood + RAG
- pgvector + sentence-transformers for blazing-fast similarity
- Production-ready structure

### Run (Docker - Recommended)

```bash
# 1. Copy env template (if not done)
cp .env.example .env

# 2. Start PostgreSQL + FastAPI
docker-compose up -d

# 3. Seed the database with movies and embeddings (run once)
docker-compose run --rm api python scripts/init_db.py

# 4. Open the interactive API docs
open http://localhost:8000/docs
# or visit: http://localhost:8000/docs in your browser


if Run local development:

# 1. Activate virtual environment
venv\Scripts\activate   # Windows
# source venv/bin/activate  # macOS/Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set DATABASE_URL in .env to your local PostgreSQL
# Example: DATABASE_URL=postgresql://user:password@localhost:5432/mood_movies

# 4. Seed the database
set PYTHONPATH=. && python scripts/init_db.py

# 5. Start the server
uvicorn app.main:app --reload

# 6. Open http://localhost:8000/docs