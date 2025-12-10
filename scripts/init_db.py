import sys
import os

# Fix Python path for Docker (adds /app to sys.path)
script_dir = os.path.dirname(os.path.abspath(__file__))  # /app/scripts
project_root = os.path.dirname(script_dir)  # /app
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Now imports will work
from app.database import SessionLocal, engine
from app.models import Base, Movie, User
from app.crud import embed
import pandas as pd

# Create tables
Base.metadata.create_all(bind=engine)

# Start session
db = SessionLocal()

# Create test user if not exists
if not db.query(User).first():
    db.add(User(username="demo", password_hash="xxx", preferred_genres=["Drama"]))
    db.commit()
    print("Test user created")

# Load movies from CSV
csv_path = os.path.join(project_root, "data", "sample_movies.csv")
if not os.path.exists(csv_path):
    print(f"CSV file not found at {csv_path}")
else:
    df = pd.read_csv(csv_path)
    print("CSV loaded successfully. Columns:", list(df.columns))
    print("First row sample:", df.iloc[0].to_dict())

    added_count = 0
    for _, row in df.iterrows():
        if row["title"] in ("title", None):  # Skip header row if accidentally duplicated
            continue

        existing = db.query(Movie).filter(Movie.title == row["title"]).first()
        if not existing:
            try:
                embedding = embed(row["description"])

                # Safe conversion for release_year
                release_year = None
                if pd.notna(row.get("release_year")):
                    year_str = str(row["release_year"]).strip()
                    if year_str.isdigit():
                        release_year = int(year_str)

                movie = Movie(
                    title=row["title"],
                    genre=str(row["genre"]).split("|") if pd.notna(row["genre"]) else [],
                    description=row["description"] if pd.notna(row["description"]) else "",
                    mood_tags=str(row.get("mood_tags", "")).split("|") if pd.notna(row.get("mood_tags")) else [],
                    release_year=release_year,
                    poster_url=row["poster_url"] if pd.notna(row["poster_url"]) else "",
                    embedding=embedding
                )
                db.add(movie)
                added_count += 1
            except Exception as e:
                print(f"Error adding movie '{row['title']}': {e}")
    db.commit()
    print(f"Database seeded with {added_count} movies + embeddings!")

db.close()