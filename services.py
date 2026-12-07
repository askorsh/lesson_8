from decimal import Decimal
from sqlalchemy.orm import Session
from models import Order
from repositories import UserRepository, OrderRepository


class OrderService:
    def __init__(self, session: Session):
        self.session = session
        self.user_repo = UserRepository(session)
        self.order_repo = OrderRepository(session)

    def create_order(self, user_id: int, amount: Decimal) -> Order:
        if amount <= 0:
            raise ValueError("Сумма заказа должна быть положительной")

        user = self.user_repo.get_by_id(user_id)
        if user is None:
            raise LookupError("Пользователь не найден")

        if user.balance < amount:
            raise ValueError("Недостаточно средств")

        user.balance -= amount
        order = Order(user_id=user.id, amount=amount, status="pending")
        self.order_repo.add(order)

        try:
            self.session.commit()
        except Exception:
            self.session.rollback()
            raise

        return order