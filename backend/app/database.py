from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy_utils import database_exists, create_database
from app.config import settings

def get_engine(database_url: str):
    """Create database engine from connection URL."""
    if not database_exists(database_url):
        create_database(database_url)
    
    engine = create_engine(database_url, echo=False, future=True)
    return engine

# Get database URL from settings, fallback to local_settings if not set
if settings.database_url:
    database_url = settings.database_url
else:
    # Fallback to local_settings for backward compatibility
    from app.routers.local_settings import postgresql
    database_url = f"postgresql://{postgresql['pguser']}:{postgresql['pgpassword']}@{postgresql['pghost']}:{postgresql['pgport']}/{postgresql['pgdb']}"

engine = get_engine(database_url)

# SQLAlchemy declarative base for models
Base = declarative_base()

# Session factory for database sessions
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
 