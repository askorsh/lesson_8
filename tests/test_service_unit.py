from decimal import Decimal

import pytest

from app.service import create_order


@pytest.mark.unit
def test_successful_purchase_decreases_balance_and_adds_order(
    user_with_balance, fake_user_repo, fake_order_repo
):
    create_order(fake_user_repo, fake_order_repo, user_with_balance.id, Decimal("30.00"))

    assert user_with_balance.balance == Decimal("70.00")
    assert len(fake_order_repo.orders) == 1
    assert fake_order_repo.orders[0].amount == Decimal("30.00")


@pytest.mark.unit
def test_amount_above_balance_raises_value_error(
    user_with_balance, fake_user_repo, fake_order_repo
):
    with pytest.raises(ValueError, match="Недостаточно средств"):
        create_order(fake_user_repo, fake_order_repo, user_with_balance.id, Decimal("200.00"))

    assert user_with_balance.balance == Decimal("100.00")
    assert len(fake_order_repo.orders) == 0


@pytest.mark.unit
@pytest.mark.parametrize("amount", [Decimal("0.00"), Decimal("-5.00")])
def test_non_positive_amount_raises_value_error(
    amount, user_with_balance, fake_user_repo, fake_order_repo
):
    with pytest.raises(ValueError, match="Сумма заказа должна быть положительной"):
        create_order(fake_user_repo, fake_order_repo, user_with_balance.id, amount)

    assert user_with_balance.balance == Decimal("100.00")
    assert len(fake_order_repo.orders) == 0


@pytest.mark.unit
def test_missing_user_raises_lookup_error_and_leaves_state_unchanged(
    fake_user_repo, fake_order_repo
):
    original_users = dict(fake_user_repo._users)

    with pytest.raises(LookupError):
        create_order(fake_user_repo, fake_order_repo, 999, Decimal("10.00"))

    assert fake_user_repo._users == original_users
    assert len(fake_order_repo.orders) == 0


@pytest.mark.unit
@pytest.mark.parametrize(
    "amount, expected_balance",
    [
        (Decimal("30.00"), Decimal("70.00")),
        (Decimal("100.00"), Decimal("0.00")),
        (Decimal("0.01"), Decimal("99.99")),
    ],
)
def test_boundary_amounts(
    amount, expected_balance, user_with_balance, fake_user_repo, fake_order_repo
):
    create_order(fake_user_repo, fake_order_repo, user_with_balance.id, amount)

    assert user_with_balance.balance == expected_balance
    assert len(fake_order_repo.orders) == 1
