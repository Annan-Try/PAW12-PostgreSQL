"""membuat tabel kategori dan item

Revision ID: 8ef6bb74de8a
Revises: f992a25c9467
Create Date: 2026-12-08 22:23:22.291584

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '8ef6bb74de8a'
down_revision: Union[str, Sequence[str], None] = 'f992a25c9467'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table('kategori',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('nama', sa.String(length=50), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('nama')
    )
    op.create_table('item',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('judul', sa.String(length=100), nullable=False),
    sa.Column('kategori_id', sa.Integer(), nullable=False),
    sa.Column('daerah_asal', sa.String(length=100), nullable=False),
    sa.Column('waktu_masak', sa.Integer(), nullable=False),
    sa.Column('tingkat_kesulitan', sa.String(length=10), nullable=False),
    sa.CheckConstraint("tingkat_kesulitan IN ('Mudah', 'Sedang', 'Sulit')", name='item_kesulitan_valid'),
    sa.CheckConstraint('waktu_masak > 0', name='item_waktu_masak_positif'),
    sa.ForeignKeyConstraint(['kategori_id'], ['kategori.id'], ),
    sa.PrimaryKeyConstraint('id')
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table('item')
    op.drop_table('kategori')