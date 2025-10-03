"""create content in text model

Revision ID: 367be561a5f6
Revises: 2b46ed9fbd24
Create Date: 2025-10-04 00:09:26.766000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '367be561a5f6'
down_revision: Union[str, Sequence[str], None] = '2b46ed9fbd24'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
