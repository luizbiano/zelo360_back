from alembic import op
revision="0010_os_permissions"
down_revision="0009_os_foundation"
def upgrade():
    op.execute("""INSERT INTO perfil_permissao (perfil_id,modulo,operacao)
    SELECT p.id,'ordens_servico',o.operacao FROM perfil p
    CROSS JOIN (VALUES ('consultar'),('incluir'),('editar'),('excluir')) o(operacao)
    WHERE p.fl_delete='0' AND (p.id='GESTOR' OR (p.id='ATENDENTE' AND o.operacao<>'excluir') OR (p.id IN ('TECNICO','ESTOQUE') AND o.operacao='consultar'))
    ON CONFLICT DO NOTHING""")
def downgrade():
    op.execute("DELETE FROM perfil_permissao WHERE modulo='ordens_servico'")
