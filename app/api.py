from decimal import Decimal
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.repositories import UserRepository, OrderRepository
from app.service import create_order
from app.notifications import notify_user

app = FastAPI()


def get_session():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


class OrderIn(BaseModel):
    user_id: int
    amount: Decimal


@app.post("/orders", status_code=201)
def post_order(payload: OrderIn, session: Session = Depends(get_session)):
    user_repo = UserRepository(session)
    order_repo = OrderRepository(session)
    try:
        order = create_order(user_repo, order_repo, payload.user_id, payload.amount)
        session.commit()
    except LookupError:
        session.rollback()
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    except ValueError as e:
        session.rollback()
        raise HTTPException(status_code=400, detail=str(e))

    user = user_repo.get_by_id(payload.user_id)
    notify_user(user.email, f"Заказ на {order.amount} создан")
    return {"id": order.id, "user_id": order.user_id, "amount": str(order.amount), "status": order.status}
