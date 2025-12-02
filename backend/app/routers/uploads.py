"""
File upload routes for handling PDF document uploads.
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import Optional
from app.dependencies import get_db, get_current_user
from app.models import User, Document
from app.schemas import UploadResponse
from app.lib.file_storage import (
    validate_pdf_file,
    validate_file_size,
    save_uploaded_file,
    cleanup_failed_upload
)

router = APIRouter(prefix="/api/uploads", tags=["file-uploads"])


@router.post("/pdf", response_model=UploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_pdf(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Upload a PDF file.
    
    Validates the file (PDF format, size limits), saves it to disk,
    and creates a database record.
    
    Args:
        file: PDF file to upload
        current_user: Authenticated user (from JWT token)
        db: Database session
        
    Returns:
        Upload response with file details
        
    Raises:
        HTTPException: If validation fails or upload error occurs
    """
    file_path: Optional[str] = None
    
    try:
        # Step 1: Validate PDF format
        is_valid, error_message = validate_pdf_file(file)
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_message or "Invalid file format"
            )
        
        # Step 2: Validate file size
        is_valid_size, size_error = validate_file_size(file)
        if not is_valid_size:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=size_error or "File size validation failed"
            )
        
        # Step 3: Save file to disk
        try:
            file_path, unique_filename = save_uploaded_file(file, user_id=current_user.id)
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to save file: {str(e)}"
            )
        
        # Step 4: Create database record
        try:
            new_document = Document(
                user_id=current_user.id,
                filename=file.filename or unique_filename,
                file_path=file_path,
                status="uploaded"
            )
            db.add(new_document)
            db.commit()
            db.refresh(new_document)
        except Exception as e:
            # Rollback database transaction
            db.rollback()
            # Cleanup saved file
            cleanup_failed_upload(file_path)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create document record: {str(e)}"
            )
        
        # Step 5: Return success response
        return UploadResponse(
            message="File uploaded successfully",
            document_id=new_document.id,
            filename=new_document.filename,
            file_path=new_document.file_path,
            status=new_document.status
        )
        
    except HTTPException:
        # Re-raise HTTP exceptions (validation errors, etc.)
        raise
    except Exception as e:
        # Cleanup on any unexpected error
        cleanup_failed_upload(file_path)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Unexpected error during upload: {str(e)}"
        )


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_uploaded_file(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete an uploaded file and its database record.
    
    Args:
        document_id: ID of the document to delete
        current_user: Authenticated user (from JWT token)
        db: Database session
        
    Raises:
        HTTPException: If document not found or user doesn't own it
    """
    # Find document
    document = db.query(Document).filter(
        Document.id == document_id,
        Document.user_id == current_user.id
    ).first()
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found or you don't have permission to delete it"
        )
    
    # Delete file from filesystem
    cleanup_failed_upload(document.file_path)
    
    # Delete database record (cascade will handle chunks)
    try:
        db.delete(document)
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete document record: {str(e)}"
        )

