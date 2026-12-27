from app import dashboard
from app.config import APP_USER_NAME
from app.database.connection import SessionLocal
from app.database.models import Skill, User, UserSkill
from app.services.skill_service import get_user_skills
from scripts.seed_data import seed_initial_data


def test_dashboard_module_exports_core_data_loader() -> None:
    assert hasattr(dashboard, "get_dashboard_data")
    assert callable(dashboard.get_dashboard_data)


def test_get_dashboard_data_initializes_and_loads_seeded_state() -> None:
    data = dashboard.get_dashboard_data()

    assert data["user"].name == APP_USER_NAME
    assert data["mission"] is not None
    assert len(data["user_skills"]) >= 1


def test_get_user_skills_eager_loads_skill_relationship() -> None:
    seed_initial_data()

    with SessionLocal() as session:
        user = session.query(User).filter(User.name == APP_USER_NAME).first()
        assert user is not None

        user_skill_rows = get_user_skills(user.id, session=session)
        assert user_skill_rows
        skill_names = {row.skill.name for row in user_skill_rows if row.skill is not None}
        assert "SQL" in skill_names

    reloaded = get_user_skills(user.id)
    assert any(row.skill is not None and row.skill.name for row in reloaded)
