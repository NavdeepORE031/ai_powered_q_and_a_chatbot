"""
Unit tests for authentication functionality.
"""
import pytest
from fastapi import status
from app.models import User
from app.lib.password import hash_password, verify_password
from app.lib.jwt import create_access_token, decode_token, verify_token
from app.schemas import UserCreate, UserLogin


class TestPasswordUtilities:
    """Test password hashing and verification utilities."""
    
    def test_hash_password(self):
        """Test password hashing."""
        password = "TestPassword123"
        hashed = hash_password(password)
        
        assert hashed != password
        assert len(hashed) > 0
        assert hashed.startswith("$2b$")  # bcrypt hash format
    
    def test_verify_password_correct(self):
        """Test password verification with correct password."""
        password = "TestPassword123"
        hashed = hash_password(password)
        
        assert verify_password(password, hashed) is True
    
    def test_verify_password_incorrect(self):
        """Test password verification with incorrect password."""
        password = "TestPassword123"
        wrong_password = "WrongPassword123"
        hashed = hash_password(password)
        
        assert verify_password(wrong_password, hashed) is False
    
    def test_hash_password_different_hashes(self):
        """Test that same password produces different hashes (salt)."""
        password = "TestPassword123"
        hashed1 = hash_password(password)
        hashed2 = hash_password(password)
        
        # Hashes should be different due to salt
        assert hashed1 != hashed2
        # But both should verify correctly
        assert verify_password(password, hashed1) is True
        assert verify_password(password, hashed2) is True


class TestJWTUtilities:
    """Test JWT token encoding, decoding, and verification."""
    
    def test_create_access_token(self):
        """Test JWT token creation."""
        data = {"sub": 1, "email": "test@example.com"}
        token = create_access_token(data)
        
        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 0
    
    def test_decode_token_valid(self):
        """Test decoding a valid token."""
        data = {"sub": 1, "email": "test@example.com"}
        token = create_access_token(data)
        token_data = decode_token(token)
        
        assert token_data is not None
        assert token_data.user_id == 1
        assert token_data.email == "test@example.com"
    
    def test_decode_token_invalid(self):
        """Test decoding an invalid token."""
        invalid_token = "invalid.token.here"
        token_data = decode_token(invalid_token)
        
        assert token_data is None
    
    def test_verify_token_valid(self):
        """Test verifying a valid token."""
        data = {"sub": 1, "email": "test@example.com"}
        token = create_access_token(data)
        
        assert verify_token(token) is True
    
    def test_verify_token_invalid(self):
        """Test verifying an invalid token."""
        invalid_token = "invalid.token.here"
        
        assert verify_token(invalid_token) is False


class TestAuthSchemas:
    """Test authentication Pydantic schemas."""
    
    def test_user_create_valid(self):
        """Test valid user creation schema."""
        user_data = UserCreate(
            name="Test User",
            email="test@example.com",
            password="TestPass123"
        )
        
        assert user_data.name == "Test User"
        assert user_data.email == "test@example.com"
        assert user_data.password == "TestPass123"
    
    def test_user_create_invalid_password_short(self):
        """Test user creation with password too short."""
        with pytest.raises(ValueError, match="Password must be at least 8 characters"):
            UserCreate(
                name="Test User",
                email="test@example.com",
                password="Short1"
            )
    
    def test_user_create_invalid_password_no_uppercase(self):
        """Test user creation with password missing uppercase."""
        with pytest.raises(ValueError, match="uppercase"):
            UserCreate(
                name="Test User",
                email="test@example.com",
                password="testpass123"
            )
    
    def test_user_create_invalid_password_no_lowercase(self):
        """Test user creation with password missing lowercase."""
        with pytest.raises(ValueError, match="lowercase"):
            UserCreate(
                name="Test User",
                email="test@example.com",
                password="TESTPASS123"
            )
    
    def test_user_create_invalid_password_no_digit(self):
        """Test user creation with password missing digit."""
        with pytest.raises(ValueError, match="digit"):
            UserCreate(
                name="Test User",
                email="test@example.com",
                password="TestPass"
            )
    
    def test_user_login_valid(self):
        """Test valid user login schema."""
        login_data = UserLogin(
            email="test@example.com",
            password="TestPass123"
        )
        
        assert login_data.email == "test@example.com"
        assert login_data.password == "TestPass123"


class TestAuthEndpoints:
    """Test authentication API endpoints."""
    
    def test_signup_success(self, client, db_session):
        """Test successful user signup."""
        response = client.post(
            "/api/auth/signup",
            json={
                "name": "New User",
                "email": "newuser@example.com",
                "password": "NewPass123"
            }
        )
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["name"] == "New User"
        assert data["email"] == "newuser@example.com"
        assert "password" not in data
        assert "password_hash" not in data
        assert "id" in data
        assert "created_at" in data
    
    def test_signup_duplicate_email(self, client, test_user):
        """Test signup with duplicate email."""
        response = client.post(
            "/api/auth/signup",
            json={
                "name": "Another User",
                "email": test_user.email,
                "password": "AnotherPass123"
            }
        )
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "already registered" in response.json()["detail"].lower()
    
    def test_signup_invalid_password(self, client):
        """Test signup with invalid password."""
        response = client.post(
            "/api/auth/signup",
            json={
                "name": "Test User",
                "email": "test@example.com",
                "password": "short"
            }
        )
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_login_success(self, client, test_user, test_user_data):
        """Test successful user login."""
        response = client.post(
            "/api/auth/login",
            json={
                "email": test_user_data["email"],
                "password": test_user_data["password"]
            }
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert len(data["access_token"]) > 0
    
    def test_login_invalid_email(self, client, test_user):
        """Test login with invalid email."""
        response = client.post(
            "/api/auth/login",
            json={
                "email": "nonexistent@example.com",
                "password": "TestPass123"
            }
        )
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert "incorrect" in response.json()["detail"].lower()
    
    def test_login_invalid_password(self, client, test_user, test_user_data):
        """Test login with invalid password."""
        response = client.post(
            "/api/auth/login",
            json={
                "email": test_user_data["email"],
                "password": "WrongPassword123"
            }
        )
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert "incorrect" in response.json()["detail"].lower()
    
    def test_login_token_validity(self, client, test_user, test_user_data):
        """Test that login token is valid and can be decoded."""
        response = client.post(
            "/api/auth/login",
            json={
                "email": test_user_data["email"],
                "password": test_user_data["password"]
            }
        )
        
        assert response.status_code == status.HTTP_200_OK
        token = response.json()["access_token"]
        
        token_data = decode_token(token)
        assert token_data is not None
        assert token_data.user_id == test_user.id
        assert token_data.email == test_user.email


class TestAuthDependency:
    """Test authentication dependency for protected routes."""
    
    def test_get_current_user_valid_token(self, client, test_user, test_user_data):
        """Test getting current user with valid token."""
        # Login to get token
        login_response = client.post(
            "/api/auth/login",
            json={
                "email": test_user_data["email"],
                "password": test_user_data["password"]
            }
        )
        token = login_response.json()["access_token"]
        
        # Use token to access protected route (example: get user)
        response = client.get(
            f"/api/users/{test_user.id}",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == status.HTTP_200_OK
    
    def test_get_current_user_invalid_token(self, client):
        """Test getting current user with invalid token."""
        response = client.get(
            "/api/users/1",
            headers={"Authorization": "Bearer invalid.token.here"}
        )
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_get_current_user_no_token(self, client):
        """Test getting current user without token."""
        response = client.get("/api/users/1")
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

