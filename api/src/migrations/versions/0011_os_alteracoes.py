from alembic import op
import sqlalchemy as sa
revision="0011_os_alteracoes"
down_revision="0010_os_permissions"
branch_labels=None
depends_on=None
def upgrade():
    op.create_table("os_alteracao",
        sa.Column("id",sa.Integer(),primary_key=True),
        sa.Column("os_id",sa.Integer(),sa.ForeignKey("ordem_servico.id"),nullable=False),
        sa.Column("usuario_id",sa.Integer(),sa.ForeignKey("usuario.id"),nullable=False),
        sa.Column("usuario_nome",sa.String(200),nullable=False),
        sa.Column("ocorrido_em",sa.DateTime(timezone=True),nullable=False),
        sa.Column("campo",sa.String(60),nullable=False),
        sa.Column("anterior",sa.JSON(),nullable=False),
        sa.Column("novo",sa.JSON(),nullable=False))
    op.create_index("ix_os_alteracao_os_id","os_alteracao",["os_id"])
def downgrade():
    op.drop_table("os_alteracao")
