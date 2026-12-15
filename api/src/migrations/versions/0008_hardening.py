from alembic import op
import sqlalchemy as sa
revision="0008_hardening"
down_revision="0007_catalog_completion"
def upgrade():
    op.create_table("recovery_attempt",sa.Column("id",sa.BigInteger(),primary_key=True),sa.Column("origem",sa.String(64),nullable=False),sa.Column("criado_em",sa.DateTime(timezone=True),server_default=sa.func.now(),nullable=False))
    op.create_index("ix_recovery_attempt_origem","recovery_attempt",["origem"])
    op.create_index("ix_recovery_attempt_data","recovery_attempt",["criado_em"])
def downgrade(): op.drop_table("recovery_attempt")
