from sqlalchemy import create_engine
from src.database.models import Base
from src.config.settings import settings


def init_db():
    engine = create_engine(settings.DATABASE_URL, echo=True)
    Base.metadata.create_all(engine)
    engine.dispose()
    print("Database tables created successfully")


if __name__ == "__main__":
    init_db()