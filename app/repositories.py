from typing import Optional
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models import User, Order


class UserRepository:
    def __init__(self, session: Session):
        self.session = session

    def add(self, user: User) -> None:
        self.session.add(user)

    def get_by_email(self, email: str) -> Optional[User]:
        return self.session.scalar(select(User).where(User.email == email))

    def get_by_id(self, user_id: int) -> Optional[User]:
        return self.session.get(User, user_id)


class OrderRepository:
    def __init__(self, session: Session):
        self.session = session

    def add(self, order: Order) -> None:
        self.session.add(order)
