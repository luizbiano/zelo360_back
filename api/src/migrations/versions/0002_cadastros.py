from alembic import op
import sqlalchemy as sa
revision="0002_cadastros"
down_revision="0001_initial"
def upgrade():
    op.create_table("cadastro",sa.Column("id",sa.Integer(),primary_key=True),sa.Column("categoria",sa.String(30),nullable=False),sa.Column("nome",sa.String(200),nullable=False),sa.Column("documento",sa.String(30)),sa.Column("email",sa.String(254)),sa.Column("telefone",sa.String(40)),sa.Column("endereco",sa.String(300)),sa.Column("unidade",sa.String(20)),sa.Column("preco",sa.Numeric(14,2)),sa.Column("pai_id",sa.Integer(),sa.ForeignKey("cadastro.id")),sa.Column("dt_inclusao",sa.DateTime(timezone=True),server_default=sa.func.now(),nullable=False),sa.Column("dt_modificacao",sa.DateTime(timezone=True),server_default=sa.func.now(),nullable=False),sa.Column("usr_inclusao",sa.String(),nullable=False),sa.Column("usr_modificacao",sa.String(),nullable=False),sa.Column("fl_delete",sa.String(),nullable=False),sa.Column("dt_delete",sa.DateTime(timezone=True)),sa.Column("usr_delete",sa.String()))
    op.create_index("ix_cadastro_categoria","cadastro",["categoria"])
def downgrade():
    op.drop_table("cadastro")
