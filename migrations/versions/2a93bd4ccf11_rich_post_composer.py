"""add titles and media to posts

Revision ID: 2a93bd4ccf11
Revises: 60b375e9c649
Create Date: 2026-11-29 15:35:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '2a93bd4ccf11'
down_revision = '60b375e9c649'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('post', schema=None) as batch_op:
        batch_op.add_column(sa.Column('title', sa.String(length=300), nullable=True))
        batch_op.add_column(sa.Column('media_path', sa.String(length=255), nullable=True))
        batch_op.add_column(sa.Column('media_type', sa.String(length=10), nullable=True))
        batch_op.alter_column(
            'body',
            existing_type=sa.String(length=120),
            type_=sa.Text(),
            existing_nullable=False,
        )


def downgrade():
    with op.batch_alter_table('post', schema=None) as batch_op:
        batch_op.alter_column(
            'body',
            existing_type=sa.Text(),
            type_=sa.String(length=120),
            existing_nullable=False,
        )
        batch_op.drop_column('media_type')
        batch_op.drop_column('media_path')
        batch_op.drop_column('title')
