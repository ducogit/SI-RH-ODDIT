
"""creation table documents

Revision ID: 36aedc4df2e8
Revises: 6479097a0a6b
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '36aedc4df2e8'
down_revision: Union[str, Sequence[str], None] = '6479097a0a6b'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'documents',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('nom_fichier', sa.String(length=255), nullable=False),
        sa.Column('chemin_fichier', sa.String(length=500), nullable=False),
        sa.Column('type_mime', sa.String(length=100), nullable=False),
        sa.Column('taille', sa.Integer(), nullable=False),
        sa.Column('categorie', sa.String(length=100), nullable=False),
        sa.Column('employe_id', sa.Integer(), nullable=False),
        sa.Column(
            'date_creation',
            sa.DateTime(),
            server_default=sa.text('now()'),
            nullable=False
        ),
        sa.ForeignKeyConstraint(
            ['employe_id'],
            ['employes.id'],
            ondelete='CASCADE'
        ),
        sa.PrimaryKeyConstraint('id')
    )

    op.create_index(
        op.f('ix_documents_id'),
        'documents',
        ['id'],
        unique=False
    )


def downgrade() -> None:
    op.drop_index(
        op.f('ix_documents_id'),
        table_name='documents'
    )
    op.drop_table('documents')
