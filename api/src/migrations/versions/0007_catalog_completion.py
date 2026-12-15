from alembic import op
from sqlalchemy.orm import Session
from app.seed.catalog import seed_catalog
revision="0007_catalog_completion"
down_revision="0006_catalog"
def upgrade():
    with Session(bind=op.get_bind()) as db:
        seed_catalog(db)
        db.commit()
def downgrade(): pass
