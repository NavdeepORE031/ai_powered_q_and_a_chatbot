from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from sqlalchemy import text
from app.config import settings
from .database import engine, Base
from . import models  # make sure models are imported so metadata is available
from .routers import users, auth, uploads
from .dependencies import get_db


def check_database_connection():
    """Check if database connection is working."""
    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            result.fetchone()
        return True, "Database connected successfully"
    except Exception as e:
        return False, f"Database connection failed: {str(e)}"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events."""
    # Startup: Check database connection
    is_connected, message = check_database_connection()
    if is_connected:
        print(f"✓ {message}")
        # Create tables if they don't exist
        Base.metadata.create_all(bind=engine)
        print("✓ Database tables created/verified")
    else:
        print(f"✗ {message}")
        print("⚠ Warning: Database connection failed. Some features may not work.")
    
    yield
    
    # Shutdown: Close database connections
    engine.dispose()
    print("✓ Database connections closed")


app = FastAPI(
    title="AI-Powered Q&A Document Chatbot API",
    description="Backend API for document-based Q&A chatbot",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware (frontend communication)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {
        "message": "Backend running successfully!",
        "status": "healthy",
        "version": "1.0.0",
        "authentication": {
            "type": "Bearer Token (JWT)",
            "how_to_use": "Add header: Authorization: Bearer <your_token>",
            "get_token": "POST /api/auth/login",
            "protected_routes": [
                "GET /api/auth/me - Get current user info",
                "POST /api/uploads/pdf - Upload PDF file",
                "DELETE /api/uploads/{document_id} - Delete uploaded file"
            ],
            "public_routes": [
                "POST /api/auth/signup - Register new user",
                "POST /api/auth/login - Login and get token",
                "GET /api/users/ - Get all users",
                "GET /api/users/{user_id} - Get user by ID"
            ]
        }
    }

@app.get("/health")
def health_check():
    """Health check endpoint."""
    is_connected, message = check_database_connection()
    return {
        "status": "healthy" if is_connected else "degraded",
        "database": {
            "connected": is_connected,
            "message": message
        }
    }

@app.get("/health/db")
def database_health_check():
    """Dedicated database connection check endpoint."""
    is_connected, message = check_database_connection()
    if not is_connected:
        raise HTTPException(status_code=503, detail=message)
    return {
        "status": "connected",
        "message": message,
        "database_url": str(engine.url).split("@")[-1] if "@" in str(engine.url) else "hidden"
    }

app.include_router(users.router)
app.include_router(auth.router)
app.include_router(uploads.router)