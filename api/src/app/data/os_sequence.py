from sqlalchemy.dialects.postgresql import insert
from app.model.os_model import OSSequencia

def next_number(db, ano: int) -> str:
    stmt = insert(OSSequencia).values(ano=ano, ultimo=1)
    stmt = stmt.on_conflict_do_update(index_elements=[OSSequencia.ano], set_={"ultimo": OSSequencia.ultimo + 1}).returning(OSSequencia.ultimo)
    return f"OS-{ano}-{db.execute(stmt).scalar_one():06d}"
