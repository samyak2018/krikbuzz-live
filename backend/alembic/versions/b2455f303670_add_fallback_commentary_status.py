"""add fallback commentary status

Revision ID: b2455f303670
Revises: 46798c7b690e
"""

from alembic import op


revision = "b2455f303670"
down_revision = "46798c7b690e"
branch_labels = None
depends_on = None


def upgrade() -> None:

    op.drop_constraint(
        "ck_ball_commentary_status",
        "balls",
        type_="check",
    )

    op.create_check_constraint(
        "ck_ball_commentary_status",
        "balls",
        "commentary_status IN "
        "('pending', 'generated', 'fallback', 'failed')",
    )


def downgrade() -> None:

    # Convert fallback records before restoring
    # the previous database constraint.

    op.execute(
        """
        UPDATE balls
        SET commentary_status = 'failed'
        WHERE commentary_status = 'fallback'
        """
    )

    op.drop_constraint(
        "ck_ball_commentary_status",
        "balls",
        type_="check",
    )

    op.create_check_constraint(
        "ck_ball_commentary_status",
        "balls",
        "commentary_status IN "
        "('pending', 'generated', 'failed')",
    )