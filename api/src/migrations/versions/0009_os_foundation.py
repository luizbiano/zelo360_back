from alembic import op
import sqlalchemy as sa

revision = "0009_os_foundation"
down_revision = "0008_hardening"

def audit():
    return [
        sa.Column("dt_inclusao", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("dt_modificacao", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("usr_inclusao", sa.String(), nullable=False),
        sa.Column("usr_modificacao", sa.String(), nullable=False),
        sa.Column("fl_delete", sa.String(), server_default="0", nullable=False),
        sa.Column("dt_delete", sa.DateTime(timezone=True)),
        sa.Column("usr_delete", sa.String()),
    ]

def upgrade():
    op.create_table("cliente_endereco",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("cliente_id", sa.Integer(), sa.ForeignKey("cadastro.id"), nullable=False),
        sa.Column("nome", sa.String(100), nullable=False),
        sa.Column("endereco", sa.String(300), nullable=False),
        sa.UniqueConstraint("id", "cliente_id"), *audit())
    op.create_index("ix_cliente_endereco_cliente_id", "cliente_endereco", ["cliente_id"])
    op.execute("""INSERT INTO cliente_endereco (cliente_id,nome,endereco,usr_inclusao,usr_modificacao)
        SELECT id,'Principal',endereco,'MIGRATION','MIGRATION' FROM cadastro
        WHERE categoria='clientes' AND fl_delete='0' AND endereco IS NOT NULL AND trim(endereco)<>''""")
    op.create_table("os_sequencia", sa.Column("ano", sa.Integer(), primary_key=True, autoincrement=False), sa.Column("ultimo", sa.Integer(), nullable=False))
    op.create_table("ordem_servico",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("numero", sa.String(24), nullable=False, unique=True),
        sa.Column("cliente_id", sa.Integer(), sa.ForeignKey("cadastro.id"), nullable=False),
        sa.Column("endereco_id", sa.Integer(), nullable=False),
        sa.Column("endereco_execucao", sa.String(300), nullable=False),
        sa.Column("responsavel_id", sa.Integer(), sa.ForeignKey("usuario.id")),
        sa.Column("descricao", sa.Text(), nullable=False),
        sa.Column("prioridade", sa.String(12), nullable=False),
        sa.Column("status", sa.String(30), nullable=False),
        sa.Column("exige_orcamento", sa.Boolean(), nullable=False),
        sa.Column("prazo_previsto", sa.DateTime(timezone=True)),
        sa.ForeignKeyConstraint(["endereco_id","cliente_id"], ["cliente_endereco.id","cliente_endereco.cliente_id"]),
        sa.CheckConstraint("prioridade IN ('BAIXA','NORMAL','ALTA','URGENTE')"),
        sa.CheckConstraint("status IN ('ABERTA','EM_AVALIACAO','AGUARDANDO_APROVACAO','APROVADA','EM_EXECUCAO','CONCLUIDA','ENCERRADA','CANCELADA')"), *audit())
    op.create_index("ix_ordem_servico_cliente_id", "ordem_servico", ["cliente_id"])
    op.create_index("ix_ordem_servico_status", "ordem_servico", ["status"])
    op.create_table("os_executor",
        sa.Column("os_id", sa.Integer(), sa.ForeignKey("ordem_servico.id"), primary_key=True),
        sa.Column("usuario_id", sa.Integer(), sa.ForeignKey("usuario.id"), primary_key=True), *audit())
    op.create_table("os_historico",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("os_id", sa.Integer(), sa.ForeignKey("ordem_servico.id"), nullable=False),
        sa.Column("status_anterior", sa.String(30)),
        sa.Column("status_novo", sa.String(30), nullable=False),
        sa.Column("usuario_id", sa.Integer(), sa.ForeignKey("usuario.id"), nullable=False),
        sa.Column("ocorrido_em", sa.DateTime(timezone=True), nullable=False),
        sa.Column("observacao", sa.Text()))
    op.create_index("ix_os_historico_os_id", "os_historico", ["os_id"])

def downgrade():
    for table in ("os_historico","os_executor","ordem_servico","os_sequencia","cliente_endereco"):
        op.drop_table(table)
