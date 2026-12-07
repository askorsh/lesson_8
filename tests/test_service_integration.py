from decimal import Decimal

import pytest

from app.models import User, Order
from app.repositories import UserRepository, OrderRepository
from app.service import create_order


@pytest.mark.integration
def test_create_order_persists_order_and_updates_balance(db_session):
    user = User(email="integration@example.com", balance=Decimal("100.00"))
    db_session.add(user)
    db_session.flush()

    user_repo = UserRepository(db_session)
    order_repo = OrderRepository(db_session)

    create_order(user_repo, order_repo, user.id, Decimal("25.00"))
    db_session.flush()

    saved = db_session.query(Order).filter_by(user_id=user.id).one()
    assert saved.amount == Decimal("25.00")
    assert saved.status == "pending"

    db_session.refresh(user)
    assert user.balance == Decimal("75.00")
