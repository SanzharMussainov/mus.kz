"""First-party visit counter of the public site (replaces Yandex Metrica). No IP or User-Agent is stored."""
from alembic import op
import sqlalchemy as sa
import app.db

revision = 'c7e2d9'
down_revision = 'b3a410'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('page_hits',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', app.db.UTCDateTime(timezone=True), nullable=False),
        sa.Column('day', sa.Date(), nullable=False),
        sa.Column('kind', sa.String(length=10), nullable=False),
        sa.Column('path', sa.String(length=200), nullable=False),
        sa.Column('goal', sa.String(length=30), nullable=True),
        sa.Column('ref_host', sa.String(length=100), nullable=True),
        sa.Column('device', sa.String(length=10), nullable=False),
        sa.Column('visitor', sa.String(length=16), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_page_hits_day_kind', 'page_hits', ['day', 'kind'], unique=False)
    op.create_index('ix_page_hits_day_visitor', 'page_hits', ['day', 'visitor'], unique=False)


def downgrade():
    op.drop_index('ix_page_hits_day_visitor', table_name='page_hits')
    op.drop_index('ix_page_hits_day_kind', table_name='page_hits')
    op.drop_table('page_hits')
