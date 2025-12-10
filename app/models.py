from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, ARRAY, text
from pgvector.sqlalchemy import Vector
from sqlalchemy.sql import func
from .database import engine
from sqlalchemy import event
from sqlalchemy.engine import Engine
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, index=True)
    password_hash = Column(String)
    preferred_genres = Column(ARRAY(String), default=list)

class Movie(Base):
    __tablename__ = "movies"
    id = Column(Integer, primary_key=True)
    title = Column(String, index=True)
    genre = Column(ARRAY(String))
    description = Column(String)
    mood_tags = Column(ARRAY(String))
    release_year = Column(Integer)
    poster_url = Column(String)
    embedding = Column(Vector(384))  # bge-small-en-v1.5

class Rating(Base):
    __tablename__ = "ratings"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    movie_id = Column(Integer, ForeignKey("movies.id"))
    rating = Column(Float)
    timestamp = Column(DateTime, server_default=func.now())

class UserMood(Base):
    __tablename__ = "user_moods"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    mood = Column(String)
    confidence = Column(Float)
    timestamp = Column(DateTime, server_default=func.now())

@event.listens_for(Engine, "connect")
def enable_vector_extension(dbapi_connection, connection_record):
    # psycopg2 কানেকশনের জন্য isolation level 0 করতে হয় CREATE EXTENSION এর জন্য
    dbapi_connection.autocommit = True
    cursor = dbapi_connection.cursor()
    try:
        cursor.execute("CREATE EXTENSION IF NOT EXISTS vector;")
    except Exception as e:
        print(f"Extension already exists or error: {e}")
    finally:
        cursor.close()