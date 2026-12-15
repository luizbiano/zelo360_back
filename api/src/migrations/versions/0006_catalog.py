from alembic import op
from sqlalchemy.orm import Session
from app.seed.catalog import seed_catalog
revision="0006_catalog"
down_revision="0005_recovery"
def upgrade():
    with Session(bind=op.get_bind()) as db:
        seed_catalog(db)
        db.flush()
def downgrade():
    pass
