from alembic import op
import sqlalchemy as sa
revision="0001_initial"
down_revision=None
def audit():
    return [sa.Column("dt_inclusao",sa.DateTime(timezone=True),server_default=sa.func.now(),nullable=False),sa.Column("dt_modificacao",sa.DateTime(timezone=True),server_default=sa.func.now(),nullable=False),sa.Column("usr_inclusao",sa.String(),nullable=False),sa.Column("usr_modificacao",sa.String(),nullable=False),sa.Column("fl_delete",sa.String(),nullable=False),sa.Column("dt_delete",sa.DateTime(timezone=True)),sa.Column("usr_delete",sa.String())]
def upgrade():
    op.create_table("perfil",sa.Column("id",sa.String(30),primary_key=True),sa.Column("descricao",sa.String(),nullable=False),*audit())
    op.create_table("usuario",sa.Column("id",sa.Integer(),primary_key=True),sa.Column("nome",sa.String(),nullable=False),sa.Column("email",sa.String(),unique=True,nullable=False),sa.Column("senha",sa.String(),nullable=False),sa.Column("perfil_id",sa.String(30),sa.ForeignKey("perfil.id"),nullable=False),sa.Column("alterar_senha",sa.Boolean(),nullable=False),sa.Column("token_version",sa.Integer(),nullable=False),*audit())
def downgrade():
    op.drop_table("usuario")
    op.drop_table("perfil")
