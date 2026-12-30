"""Add the page where each college tells its own students about money.

The results point there, so a student who matches nothing still has somewhere to go. Colleges that
are already loaded get `not_researched` until the research is loaded again.
"""

import sqlalchemy as sa
from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None

COLUMNS = "ck_institutions_missing_values_columns"
BEFORE = "missing_values - ARRAY['publicly_funded', 'official_website'] = '{}'::jsonb"
AFTER = "missing_values - ARRAY['publicly_funded', 'official_website', 'money_page'] = '{}'::jsonb"


def upgrade() -> None:
    op.add_column("institutions", sa.Column("money_page", sa.Text(), nullable=True))
    op.drop_constraint(op.f(COLUMNS), "institutions")
    op.create_check_constraint(op.f(COLUMNS), "institutions", AFTER)
    op.execute(
        "UPDATE institutions SET missing_values = "
        """missing_values || '{"money_page": "not_researched"}'::jsonb"""
    )
    op.create_check_constraint(
        op.f("ck_institutions_money_page_reason"),
        "institutions",
        "(money_page IS NULL) = (missing_values ? 'money_page')",
    )


def downgrade() -> None:
    op.drop_constraint(op.f("ck_institutions_money_page_reason"), "institutions")
    op.drop_constraint(op.f(COLUMNS), "institutions")
    op.execute("UPDATE institutions SET missing_values = missing_values - 'money_page'")
    op.create_check_constraint(op.f(COLUMNS), "institutions", BEFORE)
    op.drop_column("institutions", "money_page")
