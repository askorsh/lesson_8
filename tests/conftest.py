import os
from decimal import Decimal

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models import Base, User


class FakeUserRepository:
    def __init__(self, users=None):
        self._users = users or {}

    def get_by_id(self, user_id):
        return self._users.get(user_id)

    def add(self, user):
        self._users[user.id] = user

    def get_by_email(self, email):
        for u in self._users.values():
            if u.email == email:
                return u
        return None


class FakeOrderRepository:
    def __init__(self):
        self.orders = []

    def add(self, order):
        self.orders.append(order)


@pytest.fixture
def user_with_balance():
    return User(id=1, email="test@example.com", balance=Decimal("100.00"))


@pytest.fixture
def fake_user_repo(user_with_balance):
    return FakeUserRepository({user_with_balance.id: user_with_balance})


@pytest.fixture
def fake_order_repo():
    return FakeOrderRepository()


TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL")
if not TEST_DATABASE_URL:
    raise RuntimeError("TEST_DATABASE_URL не задан")


@pytest.fixture(scope="session")
def engine():
    eng = create_engine(TEST_DATABASE_URL)
    Base.metadata.create_all(eng)
    yield eng
    Base.metadata.drop_all(eng)
    eng.dispose()


@pytest.fixture
def db_session(engine):
    connection = engine.connect()
    transaction = connection.begin()
    Session = sessionmaker(bind=connection)
    session = Session()
    yield session
    session.close()
    transaction.rollback()
    connection.close()
