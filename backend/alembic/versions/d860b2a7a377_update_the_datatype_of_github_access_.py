"""Update the datatype of github access and refresh token expiry

Revision ID: d860b2a7a377
Revises: 7f7d55f42535
Create Date: 2026-12-17 22:33:06.674481

"""

from typing import Sequence, Union

import sqlalchemy as sa
import sqlmodel

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "d860b2a7a377"
down_revision: Union[str, Sequence[str], None] = "7f7d55f42535"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.alter_column(
        "users",
        "github_access_token_expiry",
        existing_type=sa.INTEGER(),
        type_=sqlmodel.sql.sqltypes.UTCDateTime(),
        existing_nullable=True,
        postgresql_using="to_timestamp(github_access_token_expiry)",
    )
    op.alter_column(
        "users",
        "github_refresh_token_expiry",
        existing_type=sa.INTEGER(),
        type_=sqlmodel.sql.sqltypes.UTCDateTime(),
        existing_nullable=True,
        postgresql_using="to_timestamp(github_refresh_token_expiry)",
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.alter_column(
        "users",
        "github_refresh_token_expiry",
        existing_type=sqlmodel.sql.sqltypes.UTCDateTime(),
        type_=sa.INTEGER(),
        existing_nullable=True,
        postgresql_using="EXTRACT(EPOCH FROM github_refresh_token_expiry)::integer",
    )
    op.alter_column(
        "users",
        "github_access_token_expiry",
        existing_type=sqlmodel.sql.sqltypes.UTCDateTime(),
        type_=sa.INTEGER(),
        existing_nullable=True,
        postgresql_using="EXTRACT(EPOCH FROM github_access_token_expiry)::integer",
    )

    # ### end Alembic commands ###
