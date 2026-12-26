"""Add the experience field from the previously applied migration branch.

Revision ID: c4b2e9ad1f07
Revises: 73f8f49819bf
"""
import sqlalchemy as sa
from alembic import op


revision = "c4b2e9ad1f07"
down_revision = "73f8f49819bf"
branch_labels = None
depends_on = None


def upgrade() -> None:
    columns = sa.inspect(op.get_bind()).get_columns("candidate_profiles")
    if not any(column["name"] == "experience" for column in columns):
        op.add_column(
            "candidate_profiles",
            sa.Column("experience", sa.Integer(), nullable=True),
        )


def downgrade() -> None:
    column = next(
        (
            column
            for column in sa.inspect(op.get_bind()).get_columns("candidate_profiles")
            if column["name"] == "experience"
        ),
        None,
    )
    if column is not None and isinstance(column["type"], sa.Integer):
        op.drop_column("candidate_profiles", "experience")
