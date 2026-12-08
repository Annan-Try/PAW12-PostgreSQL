"""tambah kolom deskripsi

Revision ID: f992a25c9467
Revises: 1256689b5455
Create Date: 2026-12-08 21:56:17.369517

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f992a25c9467'
down_revision: Union[str, Sequence[str], None] = '1256689b5455'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('matkul', sa.Column('deskripsi', sa.Text(), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('matkul', 'deskripsi')