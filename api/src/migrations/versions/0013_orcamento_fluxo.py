from alembic import op
import sqlalchemy as sa
revision="0013_orcamento_fluxo"
down_revision="0012_orcamento"
branch_labels=None
depends_on=None

def upgrade():
    op.create_check_constraint("ck_orcamento_status","orcamento","status IN ('RASCUNHO','ENVIADO','APROVADO','REJEITADO','SUBSTITUIDO','CANCELADO')")
    for status,nome in (("APROVADO","aprovado"),("ENVIADO","enviado")):
        op.create_index("uq_orcamento_"+nome+"_os","orcamento",["os_id"],unique=True,postgresql_where=sa.text(f"status = '{status}' AND fl_delete = '0'"))
    op.create_table("orcamento_historico",
        sa.Column("id",sa.Integer(),primary_key=True),
        sa.Column("orcamento_id",sa.Integer(),sa.ForeignKey("orcamento.id"),nullable=False),
        sa.Column("usuario_id",sa.Integer(),sa.ForeignKey("usuario.id"),nullable=False),
        sa.Column("usuario_nome",sa.String(200),nullable=False),
        sa.Column("status_anterior",sa.String(20),nullable=False),
        sa.Column("status_novo",sa.String(20),nullable=False),
        sa.Column("ocorrido_em",sa.DateTime(timezone=True),server_default=sa.func.now(),nullable=False),
        sa.Column("observacao",sa.Text(),nullable=True))
    op.create_index("ix_orcamento_historico_orcamento_id","orcamento_historico",["orcamento_id"])

def downgrade():
    # Refuse destructive downgrade once commercial decisions exist.
    bind=op.get_bind()
    if bind.execute(sa.text("SELECT EXISTS (SELECT 1 FROM orcamento_historico) OR EXISTS (SELECT 1 FROM orcamento WHERE status <> 'RASCUNHO')")).scalar():
        raise RuntimeError("Downgrade bloqueado: existem decisões comerciais.")
    op.drop_table("orcamento_historico")
    op.drop_index("uq_orcamento_enviado_os",table_name="orcamento")
    op.drop_index("uq_orcamento_aprovado_os",table_name="orcamento")
    op.drop_constraint("ck_orcamento_status","orcamento",type_="check")
