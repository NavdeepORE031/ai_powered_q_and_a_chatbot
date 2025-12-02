"""add table Document

Revision ID: 214ba7ed58b2
Revises: 29be28f132c7
Create Date: 2025-11-25 18:03:03.668077

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '214ba7ed58b2'
down_revision: Union[str, Sequence[str], None] = '29be28f132c7'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        'documents',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('user_id', sa.Integer, sa.ForeignKey('users.id')),
        sa.Column('filename', sa.String, nullable=False),
        sa.Column('file_path', sa.String, nullable=False),
        sa.Column('status', sa.String, nullable=True),
        sa.Column('created_at', sa.DateTime, nullable=True),
    )

    op.create_index('ix_documents_id', 'documents', ['id'])
    op.create_index('ix_documents_user_id', 'documents', ['user_id'])
    op.execute("UPDATE documents SET created_at = CURRENT_TIMESTAMP WHERE created_at IS NULL")
    op.alter_column('documents', 'created_at', nullable=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table('documents')
    op.drop_index('ix_documents_id')
    op.drop_index('ix_documents_user_id')