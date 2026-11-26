
"""add users and incident assignment

Revision ID: c8eb0660f595
Revises: 0afdbe79c929
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = 'c8eb0660f595'
down_revision: Union[str, Sequence[str], None] = '0afdbe79c929'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('username', sa.String(length=50), nullable=False),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('role', sa.String(length=50), nullable=False),
        sa.Column(
            'created_at',
            sa.DateTime(timezone=True),
            server_default=sa.text('now()'),
            nullable=False
        ),
        sa.PrimaryKeyConstraint('id')
    )

    op.create_index(
        op.f('ix_users_id'),
        'users',
        ['id'],
        unique=False
    )

    op.create_index(
        op.f('ix_users_username'),
        'users',
        ['username'],
        unique=True
    )

    op.add_column(
        'incidents',
        sa.Column('assigned_to_user_id', sa.Integer(), nullable=True)
    )

    op.create_foreign_key(
        'fk_incidents_assigned_to_user_id_users',
        'incidents',
        'users',
        ['assigned_to_user_id'],
        ['id']
    )

    op.drop_column('incidents', 'assigned_to')


def downgrade() -> None:

    op.add_column(
        'incidents',
        sa.Column('assigned_to', sa.String(length=100), nullable=True)
    )

    op.drop_constraint(
        'fk_incidents_assigned_to_user_id_users',
        'incidents',
        type_='foreignkey'
    )

    op.drop_column('incidents', 'assigned_to_user_id')

    op.drop_index(
        op.f('ix_users_username'),
        table_name='users'
    )

    op.drop_index(
        op.f('ix_users_id'),
        table_name='users'
    )

    op.drop_table('users')
