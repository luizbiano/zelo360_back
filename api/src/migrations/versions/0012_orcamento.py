from alembic import op
import sqlalchemy as sa
revision="0012_orcamento"
down_revision="0011_os_alteracoes"
branch_labels=None
depends_on=None
def upgrade():
    op.create_table("orcamento",
        sa.Column("id",sa.Integer(),primary_key=True),
        sa.Column("os_id",sa.Integer(),sa.ForeignKey("ordem_servico.id"),nullable=False),
        sa.Column("versao",sa.Integer(),nullable=False),
        sa.Column("status",sa.String(20),nullable=False),
        sa.Column("itens",sa.JSON(),nullable=False),
        sa.Column("desconto_global",sa.Numeric(5,2),nullable=False),
        sa.Column("subtotal",sa.Numeric(18,2),nullable=False),
        sa.Column("total",sa.Numeric(18,2),nullable=False),
        sa.Column("dt_inclusao",sa.DateTime(timezone=True),server_default=sa.func.now(),nullable=False),
        sa.Column("dt_modificacao",sa.DateTime(timezone=True),server_default=sa.func.now(),nullable=False),
        sa.Column("usr_inclusao",sa.String(),nullable=False),
        sa.Column("usr_modificacao",sa.String(),nullable=False),
        sa.Column("fl_delete",sa.String(),server_default="0",nullable=False),
        sa.Column("dt_delete",sa.DateTime(timezone=True)),
        sa.Column("usr_delete",sa.String()),
        sa.UniqueConstraint("os_id","versao"))
    op.create_index("ix_orcamento_os_id","orcamento",["os_id"])
    for modulo in ("orcamentos","orcamento_precos","orcamento_descontos"):
        roles=("GESTOR","ATENDENTE","TECNICO") if modulo=="orcamentos" else ("GESTOR",)
        for role in roles:
            for operacao in ("consultar","incluir","editar"):
                op.execute(sa.text("INSERT INTO perfil_permissao (perfil_id,modulo,operacao) SELECT id,:m,:o FROM perfil WHERE id=:p AND fl_delete='0' ON CONFLICT DO NOTHING").bindparams(m=modulo,o=operacao,p=role))
def downgrade():
    op.execute("DELETE FROM perfil_permissao WHERE modulo IN ('orcamentos','orcamento_precos','orcamento_descontos')")
    op.drop_table("orcamento")
