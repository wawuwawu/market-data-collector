import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base

# By default, use PostgreSQL (TimescaleDB) for TB-level time-series data.
DB_URL = os.getenv("DB_URL", "postgresql://postgres:postgres@localhost:5432/market_data")

engine = create_engine(DB_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)
    
    # Optionally, we can convert the table into a TimescaleDB hypertable if using TimescaleDB
    # Note: Requires connecting directly or executing raw SQL
    try:
        from sqlalchemy import text
        with engine.connect() as conn:
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS timescaledb CASCADE;"))
            conn.execute(text("SELECT create_hypertable('market_data', 'timestamp', if_not_exists => TRUE);"))
            conn.commit()
    except Exception as e:
        print("Note: TimescaleDB extension not active or hypertable already exists.", e)

def get_session():
    return SessionLocal()
