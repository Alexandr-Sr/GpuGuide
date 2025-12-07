# app/extensions.py

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session

from config import Config
from .models import Base   # все модели наследуют Base

# Создаем движок SQLAlchemy
engine = create_engine(
    Config.SQLALCHEMY_DATABASE_URI,
    future=True,
    echo=False,           # можешь включить True если хочешь видеть SQL-запросы
    pool_pre_ping=True,   # чинит отваливающиеся коннекты
    pool_size=5,
    max_overflow=10,
    pool_timeout=30,
    pool_recycle=1800     # переподключение раз в 30 минут
)

# Создаем thread-safe сессию
SessionLocal = scoped_session(
    sessionmaker(
        bind=engine,
        autocommit=False,
        autoflush=False,
        expire_on_commit=False
    )
)

def init_db():
    """Создание всех таблиц в БД по моделям."""
    Base.metadata.create_all(bind=engine)
