from decimal import Decimal
import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from models import Base, User, Order
from services import OrderService


engine = create_engine("sqlite:///:memory:")


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(engine)
    yield
    Base.metadata.drop_all(engine)


def test_atomicity_on_failure():
    with Session(engine) as session:
        user = User(email="test@example.com", balance=Decimal("100.00"))
        session.add(user)
        session.commit()
        user_id = user.id

    with Session(engine) as session:
        service = OrderService(session)

        def failing_add(order):
            raise RuntimeError("Injected failure between debit and order insert")

        service.order_repo.add = failing_add

        with pytest.raises(RuntimeError):
            service.create_order(user_id, Decimal("30.00"))

    with Session(engine) as new_session:
        user = new_session.get(User, user_id)
        assert user.balance == Decimal("100.00")
        orders = new_session.scalars(
            select(Order).where(Order.user_id == user_id)
        ).all()
        assert len(orders) == 0