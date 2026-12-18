"""correction cle etrangere documents

Revision ID: ffec68b9eb34
Revises: 36aedc4df2e8
Create Date: 2026-12-06 05:57:19.607401

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'ffec68b9eb34'
down_revision: Union[str, Sequence[str], None] = '36aedc4df2e8'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Supprimer l'ancienne clé étrangère avec CASCADE
    op.drop_constraint(
        "documents_ibfk_1",
        "documents",
        type_="foreignkey"
    )

    # Recréer la clé étrangère sans CASCADE
    op.create_foreign_key(
        "fk_documents_employe_id_employes",
        "documents",
        "employes",
        ["employe_id"],
        ["id"]
    )


def downgrade() -> None:
    # Supprimer la nouvelle clé étrangère
    op.drop_constraint(
        "fk_documents_employe_id_employes",
        "documents",
        type_="foreignkey"
    )

    # Restaurer l'ancienne clé étrangère avec CASCADE
    op.create_foreign_key(
        "documents_ibfk_1",
        "documents",
        "employes",
        ["employe_id"],
        ["id"],
        ondelete="CASCADE"
    )
