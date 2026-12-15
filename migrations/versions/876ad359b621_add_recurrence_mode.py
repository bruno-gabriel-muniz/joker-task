"""Store the recurrence mode for each task."""

import sqlalchemy as sa
from alembic import op

revision = '876ad359b621'
down_revision = '9dd536c51e80'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        'tasks',
        sa.Column(
            'recurrence_mode', sa.String(), nullable=False,
            server_default='scheduled',
        ),
    )


def downgrade() -> None:
    op.drop_column('tasks', 'recurrence_mode')
