from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Postgres:
DATABASE_URL = "postgresql+psycopg2://lesson7_user:password@localhost:5432/lesson7"
# Или SQLite (если нет Postgres):
# DATABASE_URL = "sqlite:///./lesson7.db"

engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)