"""Check three unique columns at commit instead of on each row.

The loader inserts new rows before it deletes old ones. If an entry's id changes but its name or
address doesn't, both rows exist for a moment. Checking at commit allows that, and still refuses a
real duplicate. Written by hand: Alembic doesn't notice a change to DEFERRABLE.
"""

from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None

COLUMNS = (("organisations", "name"), ("sources", "url"), ("institutions", "organisation_id"))


def upgrade() -> None:
    for table, column in COLUMNS:
        name = f"uq_{table}_{column}"
        op.drop_constraint(name, table)
        op.create_unique_constraint(name, table, [column], deferrable=True, initially="DEFERRED")


def downgrade() -> None:
    for table, column in COLUMNS:
        name = f"uq_{table}_{column}"
        op.drop_constraint(name, table)
        op.create_unique_constraint(name, table, [column])
