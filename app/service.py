from decimal import Decimal
from app.models import Order


def create_order(user_repo, order_repo, user_id: int, amount: Decimal) -> Order:
    if amount <= 0:
        raise ValueError("Сумма заказа должна быть положительной")

    user = user_repo.get_by_id(user_id)
    if user is None:
        raise LookupError("Пользователь не найден")

    if user.balance < amount:
        raise ValueError("Недостаточно средств")

    user.balance -= amount
    order = Order(user_id=user.id, amount=amount, status="pending")
    order_repo.add(order)
    return order
