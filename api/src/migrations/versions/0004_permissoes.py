from alembic import op
import sqlalchemy as sa
revision="0004_permissoes"
down_revision="0003_unidades"
def upgrade():
    t=op.create_table("perfil_permissao",sa.Column("perfil_id",sa.String(30),sa.ForeignKey("perfil.id"),primary_key=True),sa.Column("modulo",sa.String(30),primary_key=True),sa.Column("operacao",sa.String(20),primary_key=True))
    op.execute(sa.text("INSERT INTO perfil (id,descricao,usr_inclusao,usr_modificacao,fl_delete) VALUES "+",".join("("+",".join("'"+v+"'" for v in [p,p,"SEED","SEED","0"])+")" for p in ["ADMIN","GESTOR","ATENDENTE","TECNICO","ESTOQUE"])+" ON CONFLICT (id) DO NOTHING"))
    op.bulk_insert(t,[dict(perfil_id=p,modulo=m,operacao=o) for p in ["GESTOR","ATENDENTE","TECNICO","ESTOQUE"] for m in ["clientes","fornecedores","grupos","tipos","servicos","produtos","unidades"] for o in (["consultar","incluir","editar","excluir"] if p=="GESTOR" else ["consultar"])])
def downgrade():
    op.drop_table("perfil_permissao")
