"""Allow an amount that is for the whole award, not for each year.

Without it, a €1,000 prize could only be recorded as "€1,000 a year". Written by hand: Alembic
doesn't notice a change inside a CHECK constraint.
"""

from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None

NAME = "ck_amount_schedule_frequency_allowed"
BEFORE = "frequency IN ('per_tax_year', 'per_academic_year')"
AFTER = "frequency IN ('per_tax_year', 'per_academic_year', 'one_off')"


def upgrade() -> None:
    op.drop_constraint(op.f(NAME), "amount_schedule")
    op.create_check_constraint(op.f(NAME), "amount_schedule", AFTER)


def downgrade() -> None:
    """Fails if a one-off amount is still loaded, instead of quietly calling it yearly."""
    op.drop_constraint(op.f(NAME), "amount_schedule")
    op.create_check_constraint(op.f(NAME), "amount_schedule", BEFORE)
