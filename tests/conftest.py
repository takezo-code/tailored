import os
import tempfile
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from tailored.database import get_engine, get_session
from tailored.main import create_app
from tailored.migrate import upgrade_database

TEST_DATABASE = Path(tempfile.mkdtemp(prefix="tailored-tests-")) / "tailored.db"
os.environ["TAILORED_DATABASE_URL"] = f"sqlite:///{TEST_DATABASE.as_posix()}"


@pytest.fixture(scope="session")
def engine() -> Engine:
    upgrade_database()
    return get_engine()


@pytest.fixture
def session(engine: Engine) -> Iterator[Session]:
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, join_transaction_mode="create_savepoint", expire_on_commit=False)
    yield session
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(session: Session) -> Iterator[TestClient]:
    app = create_app()
    app.dependency_overrides[get_session] = lambda: session
    with TestClient(app) as test_client:
        yield test_client
