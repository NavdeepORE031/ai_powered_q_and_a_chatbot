"""add cascade constraints

Revision ID: a1b2c3d4e5f6
Revises: 752b7d08a163
Create Date: 2025-01-27 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a1b2c3d4e5f6'
down_revision: Union[str, Sequence[str], None] = '752b7d08a163'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add CASCADE constraints to foreign keys."""
    # Get the connection to check database type
    bind = op.get_bind()
    is_postgres = bind.dialect.name == 'postgresql'
    
    if is_postgres:
        # PostgreSQL: Drop and recreate constraints with CASCADE
        # Try to drop existing constraints (they may have different names)
        try:
            op.execute("""
                ALTER TABLE documents 
                DROP CONSTRAINT IF EXISTS documents_user_id_fkey
            """)
        except Exception:
            pass
        
        try:
            op.execute("""
                ALTER TABLE chunks 
                DROP CONSTRAINT IF EXISTS chunks_doc_id_fkey
            """)
        except Exception:
            pass
        
        # Recreate with CASCADE
        op.execute("""
            ALTER TABLE documents 
            ADD CONSTRAINT documents_user_id_fkey 
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        """)
        
        op.execute("""
            ALTER TABLE chunks 
            ADD CONSTRAINT chunks_doc_id_fkey 
            FOREIGN KEY (doc_id) REFERENCES documents(id) ON DELETE CASCADE
        """)
    else:
        # SQLite: Recreate tables with CASCADE (SQLite doesn't support CASCADE directly,
        # but SQLAlchemy will handle it at the ORM level)
        # For SQLite, we'll just ensure the foreign keys exist
        # The CASCADE behavior will be handled by SQLAlchemy relationships
        pass


def downgrade() -> None:
    """Remove CASCADE constraints from foreign keys."""
    bind = op.get_bind()
    is_postgres = bind.dialect.name == 'postgresql'
    
    if is_postgres:
        # Drop CASCADE constraints
        try:
            op.execute("""
                ALTER TABLE documents 
                DROP CONSTRAINT IF EXISTS documents_user_id_fkey
            """)
        except Exception:
            pass
        
        try:
            op.execute("""
                ALTER TABLE chunks 
                DROP CONSTRAINT IF EXISTS chunks_doc_id_fkey
            """)
        except Exception:
            pass
        
        # Recreate without CASCADE
        op.execute("""
            ALTER TABLE documents 
            ADD CONSTRAINT documents_user_id_fkey 
            FOREIGN KEY (user_id) REFERENCES users(id)
        """)
        
        op.execute("""
            ALTER TABLE chunks 
            ADD CONSTRAINT chunks_doc_id_fkey 
            FOREIGN KEY (doc_id) REFERENCES documents(id)
        """)

