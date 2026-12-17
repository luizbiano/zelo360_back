from alembic import op
import sqlalchemy as sa
revision="0015_os_liberacao"
down_revision="0014_orcamento_comercial"
branch_labels=None
depends_on=None
def upgrade():
    for module,roles in (("os_liberacao",("GESTOR","ATENDENTE")),("os_execucao",("TECNICO",))):
        for role in roles:
            for operation in ("consultar","editar"):
                op.execute(sa.text("INSERT INTO perfil_permissao (perfil_id,modulo,operacao) SELECT id,:m,:o FROM perfil WHERE id=:p AND fl_delete='0' ON CONFLICT DO NOTHING").bindparams(m=module,o=operation,p=role))
def downgrade():
    op.execute("DELETE FROM perfil_permissao WHERE modulo IN ('os_liberacao','os_execucao')")
