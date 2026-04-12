"""Set defaults enums

Revision ID: 14d8f4a584e5
Revises: 3a8bd79e2dc0
Create Date: 2026-04-12 19:00:29.379712

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '14d8f4a584e5'
down_revision: Union[str, Sequence[str], None] = '3a8bd79e2dc0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Добавляем дефолтные ENUMS"""
    op.execute(
        """INSERT INTO news_type (news_id, name)
           VALUES 
           ('1', 'TRUTH'),
           ('2', 'FAKE'),
           ('3', 'MISCONCEPTION'),
           ('4', 'PARTIAL_TRUTH'),
           ('5', 'NO_DATA'),
           ('6', 'ERROR')"""
    )


def downgrade() -> None:
    """Удаляем дефолтные ENUMS"""
    op.execute(
        """DELETE FROM news_type
           WHERE news_id IN ('1', '2', '3', '4', '5', '6')   
        """
    )