"""
Database initialization script.
Creates database tables if they don't exist.
Run this script to initialize the database schema.
"""
import sys
from pathlib import Path

# Add parent directory to path to import app modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.database import engine, Base
from app import models  # Import models to register them with Base.metadata


def init_database():
    """Initialize database by creating all tables."""
    print("Initializing database...")
    print(f"Database URL: {engine.url}")
    
    try:
        # Create all tables defined in models
        Base.metadata.create_all(bind=engine)
        print("✓ Database tables created successfully")
        print(f"✓ Created tables: {list(Base.metadata.tables.keys())}")
        return True
    except Exception as e:
        print(f"✗ Error creating database tables: {str(e)}")
        return False


if __name__ == "__main__":
    success = init_database()
    sys.exit(0 if success else 1)

