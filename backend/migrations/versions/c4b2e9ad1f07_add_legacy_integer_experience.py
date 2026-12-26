
"""Reconcile the legacy experience migration branch.

Revision ID: c4b2e9ad1f07
Revises: 73f8f49819bf

The experience column is created as JSON by migration
5d4c2a8f1b90. This legacy branch must not create it as INTEGER.
"""

revision = "c4b2e9ad1f07"
down_revision = "73f8f49819bf"
branch_labels = None
depends_on = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
