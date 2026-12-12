from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
engine = create_engine(settings.database_url, connect_args=args, pool_pre_ping=True)
Session = sessionmaker(engine)