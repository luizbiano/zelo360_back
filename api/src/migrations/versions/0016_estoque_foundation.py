from alembic import op
import sqlalchemy as sa

revision = "0016_estoque_foundation"
down_revision = "0015_os_liberacao"
branch_labels = None
depends_on = None


def audit():
    return [
        sa.Column("dt_inclusao", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("dt_modificacao", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("usr_inclusao", sa.String(), nullable=False),
        sa.Column("usr_modificacao", sa.String(), nullable=False),
        sa.Column("fl_delete", sa.String(), nullable=False, server_default="0"),
        sa.Column("dt_delete", sa.DateTime(timezone=True)),
        sa.Column("usr_delete", sa.String()),
    ]


def upgrade():
    op.create_table("almoxarifado",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("codigo", sa.String(30), nullable=False, unique=True),
        sa.Column("nome", sa.String(120), nullable=False),
        sa.Column("endereco", sa.String(300)), *audit())
    op.create_table("estoque_localizacao",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("almoxarifado_id", sa.Integer(), sa.ForeignKey("almoxarifado.id"), nullable=False),
        sa.Column("codigo", sa.String(40), nullable=False),
        sa.Column("descricao", sa.String(120), nullable=False),
        sa.UniqueConstraint("almoxarifado_id", "codigo"),
        sa.UniqueConstraint("id", "almoxarifado_id"), *audit())
    op.create_table("estoque_produto",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("produto_id", sa.Integer(), sa.ForeignKey("cadastro.id"), nullable=False),
        sa.Column("almoxarifado_id", sa.Integer(), sa.ForeignKey("almoxarifado.id"), nullable=False),
        sa.Column("minimo", sa.Numeric(15, 3), nullable=False, server_default="0"),
        sa.Column("maximo", sa.Numeric(15, 3)),
        sa.Column("custo_medio", sa.Numeric(18, 6), nullable=False, server_default="0"),
        sa.UniqueConstraint("produto_id", "almoxarifado_id"),
        sa.UniqueConstraint("id", "almoxarifado_id"),
        sa.CheckConstraint("minimo >= 0 AND (maximo IS NULL OR maximo >= minimo)", name="ck_estoque_limites"),
        sa.CheckConstraint("custo_medio >= 0", name="ck_estoque_custo"), *audit())
    op.create_table("estoque_saldo",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("produto_estoque_id", sa.Integer(), nullable=False),
        sa.Column("almoxarifado_id", sa.Integer(), nullable=False),
        sa.Column("localizacao_id", sa.Integer(), nullable=False),
        sa.Column("fisico", sa.Numeric(15, 3), nullable=False, server_default="0"),
        sa.Column("reservado", sa.Numeric(15, 3), nullable=False, server_default="0"),
        sa.ForeignKeyConstraint(["produto_estoque_id","almoxarifado_id"], ["estoque_produto.id","estoque_produto.almoxarifado_id"]),
        sa.ForeignKeyConstraint(["localizacao_id","almoxarifado_id"], ["estoque_localizacao.id","estoque_localizacao.almoxarifado_id"]),
        sa.UniqueConstraint("produto_estoque_id","localizacao_id"),
        sa.CheckConstraint("fisico >= 0 AND reservado >= 0 AND reservado <= fisico", name="ck_estoque_saldo"), *audit())
    for table, columns in (
        ("estoque_localizacao", ("almoxarifado_id",)),
        ("estoque_produto", ("produto_id", "almoxarifado_id")),
        ("estoque_saldo", ("produto_estoque_id", "localizacao_id")),
    ):
        for col in columns:
            op.create_index(f"ix_{table}_{col}", table, [col])
    for module in ("almoxarifados", "estoque_localizacoes", "estoque_parametros", "estoque_saldos"):
        for role in ("GESTOR", "ESTOQUE", "TECNICO"):
            operations = ("consultar",) if module == "estoque_saldos" or role == "TECNICO" else (
                ("consultar", "incluir", "editar", "excluir") if role == "GESTOR" else ("consultar", "incluir", "editar"))
            for operation in operations:
                op.execute(sa.text("INSERT INTO perfil_permissao (perfil_id,modulo,operacao) SELECT id,:m,:o FROM perfil WHERE id=:p AND fl_delete='0' ON CONFLICT DO NOTHING").bindparams(m=module,o=operation,p=role))


def downgrade():
    op.execute("DELETE FROM perfil_permissao WHERE modulo IN ('almoxarifados','estoque_localizacoes','estoque_parametros','estoque_saldos')")
    for table in ("estoque_saldo","estoque_produto","estoque_localizacao","almoxarifado"):
        op.drop_table(table)
