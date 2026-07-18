from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker,declarative_base

from app.core.config import settings

engine=create_engine(settings.DATABASE_URL,echo=True)


SessionLocal=sessionmaker(autocommit=False,autoflush=False,bind=engine)

Base=declarative_base()


def get_db():
    """
    FastAPI dependency — yields a DB session per-request and guarantees
    it's closed afterward, even if an exception happens mid-request.
    Equivalent idea to a Spring @Transactional-scoped EntityManager,
    but explicit rather than annotation-driven.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()