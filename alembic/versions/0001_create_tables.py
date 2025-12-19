"""create initial tables

Revision ID: 0001
Revises: 
Create Date: 2025-12-19 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('user', sa.Column('id', sa.Integer(), primary_key=True), sa.Column('username', sa.String(), nullable=False), sa.Column('hashed_password', sa.String(), nullable=False))
    op.create_table('auction', sa.Column('id', sa.Integer(), primary_key=True), sa.Column('title', sa.String(), nullable=False), sa.Column('description', sa.String()), sa.Column('start_time', sa.DateTime(), nullable=False), sa.Column('end_time', sa.DateTime(), nullable=False), sa.Column('reserve_price', sa.Float(), nullable=False, server_default='0'), sa.Column('status', sa.String(), nullable=False))
    op.create_table('bid', sa.Column('id', sa.Integer(), primary_key=True), sa.Column('amount', sa.Float(), nullable=False), sa.Column('timestamp', sa.DateTime(), nullable=False), sa.Column('user_id', sa.Integer(), sa.ForeignKey('user.id')), sa.Column('auction_id', sa.Integer(), sa.ForeignKey('auction.id')))


def downgrade():
    op.drop_table('bid')
    op.drop_table('auction')
    op.drop_table('user')
