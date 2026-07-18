from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import sys
import os

# Add Backend folder to path 
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DATABASE_URL

# Create Database Engine 
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}  # Needed for SQLite
)

# create session 
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# base class for all models
Base = declarative_base()

# get db
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# create tables
def init_db():
    from database.models import Prediction, BlockchainBlock, ModelPerformance
    Base.metadata.create_all(bind=engine)
    print(" Database tables created successfully")

# test connection
if __name__ == "__main__":
    try:
        init_db()
        print(" Database connection working perfectly")
    except Exception as e:
        print(f" Database connection failed: {e}")