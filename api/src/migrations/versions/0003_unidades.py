from alembic import op
import sqlalchemy as sa
revision="0003_unidades"
down_revision="0002_cadastros"
def upgrade():
    t=op.create_table("unidade_medida",sa.Column("sigla",sa.String(20),primary_key=True),sa.Column("descricao",sa.String(200),nullable=False),sa.Column("dt_inclusao",sa.DateTime(timezone=True),server_default=sa.func.now(),nullable=False),sa.Column("dt_modificacao",sa.DateTime(timezone=True),server_default=sa.func.now(),nullable=False),sa.Column("usr_inclusao",sa.String(),nullable=False),sa.Column("usr_modificacao",sa.String(),nullable=False),sa.Column("fl_delete",sa.String(),nullable=False),sa.Column("dt_delete",sa.DateTime(timezone=True)),sa.Column("usr_delete",sa.String()))
    units={"UN":"Unidade","M":"Metro linear","M²":"Metro quadrado","M³":"Metro cúbico","CM":"Centímetro","MM":"Milímetro","KG":"Quilograma","G":"Grama","L":"Litro","ML":"Mililitro","H":"Hora","DIA":"Diária","SV":"Serviço","VB":"Verba","CX":"Caixa","PCT":"Pacote","SC":"Saco","LT":"Lata","GL":"Galão","RL":"Rolo","KIT":"Kit","PAR":"Par","BR":"Barra","BD":"Balde"}
    op.bulk_insert(t,[dict(sigla=k,descricao=v,usr_inclusao="SEED",usr_modificacao="SEED",fl_delete="0") for k,v in units.items()])
    op.execute("UPDATE cadastro SET unidade=upper(trim(unidade)) WHERE categoria IN ('produtos','servicos') AND upper(trim(unidade)) IN (SELECT sigla FROM unidade_medida)")
def downgrade():
    op.drop_table("unidade_medida")
