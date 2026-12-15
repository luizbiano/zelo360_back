import os
from sqlalchemy import create_engine, URL
from sqlalchemy.orm import DeclarativeBase, sessionmaker
class Base(DeclarativeBase): pass
engine = create_engine(URL.create("postgresql+psycopg", username=os.environ["POSTGRES_USER"], password=os.environ["POSTGRES_PASSWORD"], host="db", database=os.environ["POSTGRES_DB"]), pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)
def get_db():
    with SessionLocal() as db:
        yield db
