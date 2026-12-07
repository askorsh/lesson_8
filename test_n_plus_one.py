from decimal import Decimal
from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import Session, selectinload
from models import Base, User, Order


engine = create_engine("sqlite:///:memory:")
Base.metadata.create_all(engine)

query_count = 0


@event.listens_for(engine, "before_cursor_execute")
def count_queries(conn, cursor, statement, parameters, context, executemany):
    global query_count
    query_count += 1


with Session(engine) as session:
    for i in range(5):
        user = User(email=f"user{i}@example.com", balance=Decimal("100.00"))
        session.add(user)
        session.flush()
        for _ in range(3):
            session.add(
                Order(user_id=user.id, amount=Decimal("10.00"), status="pending")
            )
    session.commit()


query_count = 0
with Session(engine) as session:
    users = session.scalars(select(User)).all()
    for user in users:
        _ = [o.amount for o in user.orders]
print("Naive queries:", query_count)

query_count = 0
with Session(engine) as session:
    users = session.scalars(
        select(User).options(selectinload(User.orders))
    ).all()
    for user in users:
        _ = [o.amount for o in user.orders]
print("selectinload queries:", query_count)