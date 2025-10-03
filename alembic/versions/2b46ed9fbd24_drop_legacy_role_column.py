"""drop legacy role column

Revision ID: 2b46ed9fbd24
Revises: ed704f2a35ba
Create Date: 2025-10-03 23:43:39.008871

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '2b46ed9fbd24'
down_revision: Union[str, Sequence[str], None] = 'ed704f2a35ba'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    with op.batch_alter_table("users") as batch_op:
        batch_op.drop_column("role")  # удаляем старую строковую колонку

def downgrade():
    with op.batch_alter_table("users") as batch_op:
        batch_op.add_column(sa.Column("role", sa.String(), nullable=False))
