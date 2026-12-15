from alembic import op
import sqlalchemy as sa
revision="0005_recovery"
down_revision="0004_permissoes"
def upgrade():
    op.create_table("senha_recuperacao",sa.Column("token_hash",sa.String(64),primary_key=True),sa.Column("usuario_id",sa.Integer(),sa.ForeignKey("usuario.id"),nullable=False),sa.Column("versao",sa.Integer(),nullable=False),sa.Column("criado_em",sa.DateTime(timezone=True),nullable=False),sa.Column("expira_em",sa.DateTime(timezone=True),nullable=False),sa.Column("usado",sa.Boolean(),server_default=sa.false(),nullable=False))
    op.create_index("ix_recuperacao_usuario","senha_recuperacao",["usuario_id"])
def downgrade(): op.drop_table("senha_recuperacao")
