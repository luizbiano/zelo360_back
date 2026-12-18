from alembic import context
from app.core.database import Base,engine
from app.model import usuario_model, cadastro_model, unidade_model, os_model, orcamento_model, estoque_model
with engine.connect() as connection:
    context.configure(connection=connection,target_metadata=Base.metadata)
    with context.begin_transaction(): context.run_migrations()

