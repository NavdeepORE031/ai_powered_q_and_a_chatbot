# Database Schema Design

## Overview

This document describes the database schema for the AI-Powered Q&A Document Chatbot application.

## Database Technology

- **Primary Database**: PostgreSQL (production) or SQLite (development)
- **ORM**: SQLAlchemy 2.0
- **Migrations**: Alembic

## Entity Relationship Diagram

```
┌─────────────┐
│    Users    │
├─────────────┤
│ id (PK)     │
│ name        │
│ email (UK)  │
│ password_   │
│   hash      │
│ created_at  │
└──────┬──────┘
       │
       │ 1:N
       │
       ▼
┌─────────────┐
│  Documents  │
├─────────────┤
│ id (PK)     │
│ user_id(FK) │──┐
│ filename    │  │
│ file_path   │  │
│ status      │  │
│ created_at  │  │
└──────┬──────┘  │
       │         │
       │ 1:N     │
       │         │
       ▼         │
┌─────────────┐  │
│   Chunks    │  │
├─────────────┤  │
│ id (PK)     │  │
│ doc_id (FK) │──┘
│ page_number │
│ text        │
│ embedding_  │
│   id        │
└─────────────┘
```

## Tables

### 1. Users Table

Stores user account information.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | Primary Key, Index | Unique user identifier |
| name | String(255) | Not Null | User's full name |
| email | String(255) | Unique, Index, Not Null | User's email address |
| password_hash | String(255) | Not Null | Hashed password (bcrypt) |
| created_at | DateTime | Not Null, Default: UTC now | Account creation timestamp |

**Indexes:**
- Primary key on `id`
- Unique index on `email`
- Index on `id` for faster lookups

**Relationships:**
- One-to-Many with `documents` (one user can have many documents)

### 2. Documents Table

Stores metadata about uploaded documents.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | Primary Key, Index | Unique document identifier |
| user_id | Integer | Foreign Key → users.id, Index | Owner of the document |
| filename | String | Not Null | Original filename |
| file_path | String | Not Null | Path to stored file |
| status | String | Nullable | Processing status (e.g., "pending", "processed", "error") |
| created_at | DateTime | Not Null, Default: UTC now | Upload timestamp |

**Indexes:**
- Primary key on `id`
- Index on `user_id` for faster user document queries
- Index on `id` for faster lookups

**Relationships:**
- Many-to-One with `users` (many documents belong to one user)
- One-to-Many with `chunks` (one document can have many chunks)

**Foreign Key Constraints:**
- `user_id` references `users.id` (CASCADE on delete)

### 3. Chunks Table

Stores text chunks extracted from documents for embedding and retrieval.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | Integer | Primary Key, Index | Unique chunk identifier |
| doc_id | Integer | Foreign Key → documents.id, Index, Nullable | Parent document |
| page_number | Integer | Nullable | Page number in original document |
| text | String | Not Null | Chunk text content |
| embedding_id | Integer | Nullable | Reference to embedding in vector database |

**Indexes:**
- Primary key on `id`
- Index on `doc_id` for faster document chunk queries
- Index on `id` for faster lookups

**Relationships:**
- Many-to-One with `documents` (many chunks belong to one document)

**Foreign Key Constraints:**
- `doc_id` references `documents.id` (CASCADE on delete)

## Migration Strategy

Database schema changes are managed using Alembic migrations:

1. **Initial Migration**: `29be28f132c7_create_tables.py` - Creates users table
2. **Document Migration**: `214ba7ed58b2_add_table_document.py` - Creates documents table
3. **Chunk Migration**: `752b7d08a163_add_column_chunks.py` - Creates chunks table

## Data Types

- **Integer**: Used for IDs and numeric values
- **String**: Variable-length text (with length limits where specified)
- **DateTime**: Timestamp values (stored in UTC)

## Constraints

### Primary Keys
- All tables have an auto-incrementing integer primary key (`id`)

### Foreign Keys
- `documents.user_id` → `users.id`
- `chunks.doc_id` → `documents.id`

### Unique Constraints
- `users.email` must be unique

### Not Null Constraints
- Critical fields are marked as NOT NULL to ensure data integrity

## Indexes

Indexes are created on:
- All primary keys
- Foreign keys for faster joins
- `users.email` for faster authentication lookups

## Future Considerations

Potential additions for future versions:
- `sessions` table for chat sessions
- `messages` table for chat history
- `embeddings` table for local embedding storage (alternative to vector DB)
- Soft delete support (add `deleted_at` column)
- Audit trail columns (`updated_at`, `updated_by`)

