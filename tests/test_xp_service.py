from __future__ import annotations

import pytest

from app.database.connection import SessionLocal
from app.database.models import User, XPTransaction
from app.services.xp_service import award_xp, calculate_level_from_xp


def test_user_starts_at_level_one_with_zero_xp() -> None:
    with SessionLocal() as session:
        user = User(name="XP Test User", level=1, total_xp=0)
        session.add(user)
        session.commit()
        session.refresh(user)

        assert user.level == 1
        assert user.total_xp == 0


def test_award_xp_increments_total_xp_and_level() -> None:
    with SessionLocal() as session:
        user = User(name="XP Test User 2", level=1, total_xp=0)
        session.add(user)
        session.commit()
        session.refresh(user)

        award_xp(user.id, 50, "First test award")
        session.expire_all()
        session.refresh(user)

        assert user.total_xp == 50
        assert user.level == 1

        award_xp(user.id, 50, "Second test award")
        session.expire_all()
        session.refresh(user)

        assert user.total_xp == 100
        assert user.level == 2

        award_xp(user.id, 200, "Third test award")
        session.expire_all()
        session.refresh(user)

        assert user.total_xp == 300
        assert user.level == 3


def test_xp_transactions_are_created_with_amount_and_reason() -> None:
    with SessionLocal() as session:
        user = User(name="XP Transaction User", level=1, total_xp=0)
        session.add(user)
        session.commit()
        session.refresh(user)

        award_xp(user.id, 75, "Transaction reason")

        transaction = (
            session.query(XPTransaction)
            .filter(XPTransaction.user_id == user.id)
            .order_by(XPTransaction.id.desc())
            .first()
        )
        assert transaction is not None
        assert transaction.xp_amount == 75
        assert transaction.reason == "Transaction reason"


def test_invalid_xp_amount_does_not_change_user_state() -> None:
    with SessionLocal() as session:
        user = User(name="XP Validation User", level=1, total_xp=0)
        session.add(user)
        session.commit()
        session.refresh(user)

        with pytest.raises(ValueError):
            award_xp(user.id, 0, "Invalid award")

        session.expire_all()
        session.refresh(user)
        assert user.total_xp == 0
        assert user.level == 1


def test_level_calculation_matches_phase_1_rule() -> None:
    assert calculate_level_from_xp(0) == 1
    assert calculate_level_from_xp(50) == 1
    assert calculate_level_from_xp(100) == 2
    assert calculate_level_from_xp(300) == 3
    assert calculate_level_from_xp(600) == 4
    assert calculate_level_from_xp(650) == 4
