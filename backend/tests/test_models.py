"""
Unit tests for database models.
"""
import pytest
from datetime import datetime
from app.models import User, Document, Chunk
from app.lib.password import hash_password


def test_user_model_creation(db_session):
    """Test creating a User model."""
    user = User(
        name="John Doe",
        email="john@example.com",
        password_hash=hash_password("SecurePass123")
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    
    assert user.id is not None
    assert user.name == "John Doe"
    assert user.email == "john@example.com"
    assert user.password_hash is not None
    assert isinstance(user.created_at, datetime)


def test_user_model_unique_email(db_session):
    """Test that email must be unique."""
    user1 = User(
        name="User One",
        email="duplicate@example.com",
        password_hash=hash_password("Pass123")
    )
    db_session.add(user1)
    db_session.commit()
    
    user2 = User(
        name="User Two",
        email="duplicate@example.com",
        password_hash=hash_password("Pass456")
    )
    db_session.add(user2)
    
    with pytest.raises(Exception):  # IntegrityError or similar
        db_session.commit()


def test_document_model_creation(db_session, test_user):
    """Test creating a Document model."""
    document = Document(
        user_id=test_user.id,
        filename="test.pdf",
        file_path="/uploads/test.pdf",
        status="processed"
    )
    db_session.add(document)
    db_session.commit()
    db_session.refresh(document)
    
    assert document.id is not None
    assert document.user_id == test_user.id
    assert document.filename == "test.pdf"
    assert document.file_path == "/uploads/test.pdf"
    assert document.status == "processed"
    assert isinstance(document.created_at, datetime)
    assert document.user == test_user


def test_document_cascade_delete(db_session, test_user):
    """Test that documents are deleted when user is deleted."""
    document = Document(
        user_id=test_user.id,
        filename="test.pdf",
        file_path="/uploads/test.pdf"
    )
    db_session.add(document)
    db_session.commit()
    
    document_id = document.id
    db_session.delete(test_user)
    db_session.commit()
    
    deleted_document = db_session.query(Document).filter(Document.id == document_id).first()
    assert deleted_document is None


def test_chunk_model_creation(db_session, test_user):
    """Test creating a Chunk model."""
    document = Document(
        user_id=test_user.id,
        filename="test.pdf",
        file_path="/uploads/test.pdf"
    )
    db_session.add(document)
    db_session.commit()
    db_session.refresh(document)
    
    chunk = Chunk(
        doc_id=document.id,
        page_number=1,
        text="Sample chunk text",
        embedding_id=123
    )
    db_session.add(chunk)
    db_session.commit()
    db_session.refresh(chunk)
    
    assert chunk.id is not None
    assert chunk.doc_id == document.id
    assert chunk.page_number == 1
    assert chunk.text == "Sample chunk text"
    assert chunk.embedding_id == 123
    assert chunk.document == document


def test_chunk_cascade_delete(db_session, test_user):
    """Test that chunks are deleted when document is deleted."""
    document = Document(
        user_id=test_user.id,
        filename="test.pdf",
        file_path="/uploads/test.pdf"
    )
    db_session.add(document)
    db_session.commit()
    db_session.refresh(document)
    
    chunk = Chunk(
        doc_id=document.id,
        text="Test chunk"
    )
    db_session.add(chunk)
    db_session.commit()
    
    chunk_id = chunk.id
    db_session.delete(document)
    db_session.commit()
    
    deleted_chunk = db_session.query(Chunk).filter(Chunk.id == chunk_id).first()
    assert deleted_chunk is None


def test_user_relationships(db_session, test_user):
    """Test User model relationships."""
    document1 = Document(
        user_id=test_user.id,
        filename="doc1.pdf",
        file_path="/uploads/doc1.pdf"
    )
    document2 = Document(
        user_id=test_user.id,
        filename="doc2.pdf",
        file_path="/uploads/doc2.pdf"
    )
    db_session.add_all([document1, document2])
    db_session.commit()
    db_session.refresh(test_user)
    
    assert len(test_user.documents) == 2
    assert document1 in test_user.documents
    assert document2 in test_user.documents

