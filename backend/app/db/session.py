from functools import lru_cache
from typing import Annotated

from fastapi import Depends
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from app.core.config import DatabaseSettings, settings


def connect(config: DatabaseSettings):
    return create_engine(
        config.database_url.get_secret_value(), pool_pre_ping=True, hide_parameters=True,
        connect_args={"options": "-c timezone=UTC"},
    )


@lru_cache
def engine():
    return connect(settings())


def transaction():
    with Session(engine(), expire_on_commit=False) as session, session.begin():
        yield session


DB = Annotated[Session, Depends(transaction, scope="function")]


if __name__ == "__main__":
    with connect(DatabaseSettings()).connect() as connection:
        assert connection.scalar(text("SELECT 1")) == 1
        print("PostgreSQL connection verified")
