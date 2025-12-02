# app/dependencies.py
from typing import Generator, Annotated
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from .database import SessionLocal
from .models import User
from .lib.jwt import decode_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/token")

def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """
    Authentication dependency for protected routes.
    Validates JWT token and returns the current authenticated user.
    
    Args:
        token: JWT token from Authorization header (extracted by OAuth2PasswordBearer)
        db: Database session
        
    Returns:
        Authenticated User object
        
    Raises:
        HTTPException: If token is invalid or user not found
    """
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token not provided",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Decode and validate token with detailed error messages
    from jose import jwt, JWTError
    from app.config import settings
    from datetime import datetime, timezone
    import base64
    import json
    
    try:
        # First, manually decode payload without any validation to check token structure
        # This allows us to handle both string and integer 'sub' values
        try:
            # JWT format: header.payload.signature
            parts = token.split('.')
            if len(parts) != 3:
                raise ValueError("Invalid JWT format: must have 3 parts")
            
            # Decode payload (second part)
            payload_encoded = parts[1]
            # Add padding if needed for base64 decoding
            padding = 4 - len(payload_encoded) % 4
            if padding != 4:
                payload_encoded += '=' * padding
            
            payload_bytes = base64.urlsafe_b64decode(payload_encoded)
            unverified = json.loads(payload_bytes.decode('utf-8'))
        except (ValueError, TypeError, json.JSONDecodeError, UnicodeDecodeError) as e:
            # Token is malformed or invalid structure
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Invalid token format: {str(e)}. Please login again to get a new token.",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        exp_timestamp = unverified.get("exp")
        user_id_raw = unverified.get("sub")
        
        if not user_id_raw:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token: missing user ID",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Check if token is expired
        if exp_timestamp:
            current_timestamp = datetime.now(timezone.utc).timestamp()
            if exp_timestamp < current_timestamp:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Token has expired. Please login again to get a new token.",
                    headers={"WWW-Authenticate": "Bearer"},
                )
        
        # If token structure is valid and not expired, try verified decode
        # Note: We use user_id_raw from unverified decode to handle both string/int 'sub' values
        try:
            verified = jwt.decode(
                token,
                settings.secret_key,
                algorithms=[settings.algorithm],
                options={"verify_exp": True}
            )
            # If verified decode succeeds, use verified payload's sub (should be string in new tokens)
            verified_sub = verified.get("sub")
            if verified_sub is not None:
                user_id_raw = verified_sub
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has expired. Please login again to get a new token.",
                headers={"WWW-Authenticate": "Bearer"},
            )
        except jwt.JWTClaimsError as e:
            # Claim validation failed (e.g., 'sub' is integer instead of string)
            # But signature is valid, so we can still use the unverified user_id_raw
            # This handles old tokens with integer 'sub' values
            pass
        except jwt.JWTError as e:
            # Signature verification failed - SECRET_KEY mismatch
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Invalid token signature. The token was created with a different SECRET_KEY. Error: {str(e)}. Please login again to get a new token.",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Extract user_id (handle both string and integer 'sub' values)
        user_id = int(user_id_raw) if isinstance(user_id_raw, str) else user_id_raw
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        # Token is malformed or invalid - catch any other unexpected errors
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token format: {str(e)}. Please login again to get a new token.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Find user in database using the verified user_id
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"User with ID {user_id} not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user


current_user_dependency = Annotated[User, Depends(get_current_user)]
