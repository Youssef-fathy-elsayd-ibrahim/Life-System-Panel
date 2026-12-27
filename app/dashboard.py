"""System Panel Streamlit dashboard for the Phase 1 life system."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import streamlit as st

from app.ai.quest_generator import QuestGenerationInput, suggest_quest
from app.config import APP_USER_NAME, CAREER_PATH, LIFE_AREAS
from app.database.connection import SessionLocal, check_database_connection, init_db
from app.database.models import (
    Mission,
    Quest,
    QuestDifficulty,
    QuestStatus,
    QuestType,
    Skill,
    User,
    UserSkill,
)
from app.services.ai_quest_service import approve_quest_suggestion, reject_quest_suggestion
from app.services.quest_service import (
    complete_quest,
    create_quest,
    get_default_xp_reward,
    get_user_quests,
)
from app.services.skill_service import get_all_skills, get_user_skills
from app.services.xp_service import get_level_progress
from scripts.seed_data import seed_initial_data


def get_dashboard_data() -> dict[str, Any]:
    """Load the seeded user, mission, skill rows, and quests for the main dashboard."""
    init_db()

    with SessionLocal() as session:
        user = session.query(User).filter(User.name == APP_USER_NAME).first()
        if user is None:
            seed_initial_data()
            user = session.query(User).filter(User.name == APP_USER_NAME).first()

        if user is None:
            raise ValueError(f"User '{APP_USER_NAME}' was not found after seeding.")

        mission = (
            session.query(Mission)
            .filter(Mission.user_id == user.id, Mission.title == "Become a Data Scientist")
            .order_by(Mission.id.desc())
            .first()
        )

        user_skills = get_user_skills(user.id, session=session)
        pending_quests = get_user_quests(user.id, status=QuestStatus.PENDING, session=session)
        completed_quests = get_user_quests(user.id, status=QuestStatus.COMPLETED, session=session)
        all_skills = get_all_skills(session=session)

        return {
            "user": user,
            "mission": mission,
            "user_skills": user_skills,
            "pending_quests": pending_quests,
            "completed_quests": completed_quests,
            "all_skills": all_skills,
        }


def _render_player_status(user: User) -> None:
    """Render the top-level player card and XP progress status."""
    level, progress_in_level, next_level_threshold = get_level_progress(user.total_xp)
    progress_ratio = min(progress_in_level / next_level_threshold, 1.0) if next_level_threshold else 0.0

    st.header("SYSTEM PANEL")
    st.markdown("---")
    st.subheader("Player Status")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Player", user.name)
    col2.metric("Level", level)
    col3.metric("Total XP", f"{user.total_xp} XP")
    col4.metric("Progress", f"{progress_in_level} / {next_level_threshold} XP")

    st.progress(progress_ratio)


def _render_main_mission(mission: Mission | None) -> None:
    """Display the active career mission for the user."""
    st.subheader("Main Mission")
    if mission is None:
        st.warning("No main mission found for the current user.")
        return

    st.markdown(f"### {mission.title}")
    st.write(mission.description or "No description available.")
    st.write(f"Status: {mission.status.value}")
    st.markdown("---")


def _render_career_path() -> None:
    """Display the configured career path."""
    st.subheader("Career Path")
    st.markdown(" → ".join(CAREER_PATH))
    st.markdown("---")


def _render_skills(user_skills: list[UserSkill]) -> None:
    """Render the user skill cards."""
    st.subheader("Skills")
    if not user_skills:
        st.info("No skills found for this user yet.")
        return

    cols = st.columns(3)
    for index, user_skill in enumerate(user_skills):
        skill_name = user_skill.skill.name if user_skill.skill is not None else "Unknown Skill"
        category = user_skill.skill.category if user_skill.skill is not None else "Uncategorized"
        with cols[index % 3]:
            st.markdown(f"### {skill_name}")
            st.caption(f"Category: {category}")
            st.write(f"Level: {user_skill.skill_level}")
            st.write(f"XP: {user_skill.skill_xp}")

    st.markdown("---")


def _render_pending_quests(user: User, pending_quests: list[Quest], skill_lookup: dict[int, str]) -> None:
    """Show pending quests with completion actions and optional filters."""
    st.subheader("Pending Quests")

    if not pending_quests:
        st.info("No pending quests.")
        return

    with st.expander("Filter pending quests", expanded=False):
        type_filter = st.selectbox(
            "Quest type",
            ["All", *[quest_type.value for quest_type in QuestType]],
            index=0,
            key="pending_type_filter",
        )
        difficulty_filter = st.selectbox(
            "Difficulty",
            ["All", *[difficulty.value for difficulty in QuestDifficulty]],
            index=0,
            key="pending_difficulty_filter",
        )

        filtered = []
        for quest in pending_quests:
            matches_type = type_filter == "All" or quest.quest_type.value == type_filter
            matches_difficulty = difficulty_filter == "All" or quest.difficulty.value == difficulty_filter
            if matches_type and matches_difficulty:
                filtered.append(quest)
    quest_list = filtered if "filtered" in locals() else pending_quests

    for quest in quest_list:
        skill_name = skill_lookup.get(quest.skill_id) or "No related skill"
        st.markdown(f"### {quest.title}")
        st.write(quest.description or "No description provided.")
        st.write(f"Type: {quest.quest_type.value}")
        st.write(f"Difficulty: {quest.difficulty.value}")
        st.write(f"Reward: {quest.xp_reward} XP")
        st.write(f"Skill: {skill_name}")
        if st.button("Complete Quest", key=f"complete_{quest.id}", use_container_width=True):
            try:
                complete_quest(user.id, quest.id)
                st.success(f"Quest completed: {quest.title}")
                st.rerun()
            except ValueError as exc:
                st.warning(str(exc))
            except Exception:
                st.error("Unable to complete the quest at the moment. Please try again.")
        st.markdown("---")


def _render_completed_quests(completed_quests: list[Quest]) -> None:
    """Display completed quests and their completion metadata."""
    st.subheader("Completed Quests")
    if not completed_quests:
        st.info("No completed quests yet.")
        return

    for quest in completed_quests:
        st.markdown(f"### {quest.title}")
        st.write(f"Type: {quest.quest_type.value}")
        st.write(f"Difficulty: {quest.difficulty.value}")
        st.write(f"Reward: {quest.xp_reward} XP")
        st.write(f"Completed: {quest.completed_at.strftime('%Y-%m-%d %H:%M') if quest.completed_at else 'Unknown'}")
        st.markdown("---")


def _render_create_quest(user: User, skills: list[Skill]) -> None:
    """Render the quest creation form."""
    st.subheader("Create Quest")
    with st.form("create_quest_form"):
        title = st.text_input("Quest title")
        description = st.text_area("Description")
        quest_type = st.selectbox("Quest type", [quest_type.value for quest_type in QuestType])
        difficulty = st.selectbox("Difficulty", [difficulty.value for difficulty in QuestDifficulty])
        selected_skill_id = st.selectbox(
            "Related skill (optional)",
            [0] + [skill.id for skill in skills],
            format_func=lambda value: "No related skill" if value == 0 else next(skill.name for skill in skills if skill.id == value),
        )

        difficulty_enum = QuestDifficulty(difficulty)
        xp_reward = get_default_xp_reward(difficulty_enum)
        st.write(f"Selected difficulty: {difficulty}")
        st.write(f"XP Reward: {xp_reward} XP")

        submitted = st.form_submit_button("Create Quest")
        if submitted:
            if not title.strip():
                st.warning("Quest title is required.")
            else:
                skill_id = None if selected_skill_id == 0 else selected_skill_id
                try:
                    create_quest(
                        user_id=user.id,
                        title=title,
                        description=description or None,
                        quest_type=QuestType(quest_type),
                        difficulty=difficulty_enum,
                        skill_id=skill_id,
                    )
                    st.success(f"Quest created successfully! Reward: {xp_reward} XP")
                    st.rerun()
                except ValueError as exc:
                    st.warning(str(exc))
                except Exception:
                    st.error("Unable to create the quest right now. Please check the form and try again.")


def _render_ai_quest_generator(user: User, mission: Mission | None, user_skills: list[UserSkill]) -> None:
    """Render the AI quest suggestion flow without writing to the database until approval."""
    st.subheader("AI Quest Generator")

    user_skill_names = [user_skill.skill.name for user_skill in user_skills if user_skill.skill is not None]
    selected_skill_default = user_skill_names[0] if user_skill_names else "No specific skill"

    with st.form("ai_quest_generator_form"):
        mission_title = st.text_input("Main mission", value=mission.title if mission and mission.title else "")
        career_path_focus = st.selectbox("Career path focus", CAREER_PATH, index=0)
        current_level = st.number_input("Current level", min_value=1, value=user.level, step=1)
        current_xp = st.number_input("Current total XP", min_value=0, value=user.total_xp, step=10)
        relevant_skills = st.multiselect(
            "Relevant skills",
            user_skill_names,
            default=user_skill_names,
        )
        selected_skill = st.selectbox(
            "Selected skill (optional)",
            ["No specific skill", *user_skill_names],
            index=0 if user_skill_names and user_skill_names[0] == selected_skill_default else 0,
        )
        available_time = st.text_input("Available time (optional)", placeholder="e.g. 45 minutes")
        user_context = st.text_area("Current focus / context (optional)", placeholder="Optional note about the current priority.")

        submitted = st.form_submit_button("Generate Suggestion")
        if submitted:
            try:
                context = QuestGenerationInput(
                    main_mission=mission_title or (mission.title if mission else "Personal growth and career development"),
                    career_path=[career_path_focus],
                    current_level=int(current_level),
                    current_total_xp=int(current_xp),
                    relevant_skills=relevant_skills or user_skill_names or ["General Growth"],
                    selected_skill=None if selected_skill == "No specific skill" else selected_skill,
                    available_time=available_time.strip() or None,
                    user_context=user_context.strip() or None,
                )
                suggestion = suggest_quest(context)
                st.session_state["ai_quest_suggestion"] = suggestion
                st.success("AI quest suggestion generated.")
            except Exception as exc:
                st.error(f"Unable to generate an AI quest suggestion: {exc}")

    suggestion = st.session_state.get("ai_quest_suggestion")
    if suggestion is not None:
        st.markdown("### Suggested Quest")
        st.markdown(f"**Title:** {suggestion.title}")
        st.write(suggestion.description)
        st.write(f"Type: {suggestion.quest_type}")
        st.write(f"Difficulty: {suggestion.difficulty}")
        st.write(f"Suggested skill: {suggestion.suggested_skill}")
        st.write(f"Reasoning: {suggestion.reasoning}")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("Approve Quest", use_container_width=True):
                try:
                    approved_quest = approve_quest_suggestion(user.id, suggestion)
                    st.session_state.pop("ai_quest_suggestion", None)
                    st.success(f"Quest approved and created: {approved_quest.title}")
                    st.rerun()
                except ValueError as exc:
                    st.error(f"Approval failed: {exc}")
                except Exception:
                    st.error("Approval failed. The quest was not created.")
        with col2:
            if st.button("Reject Suggestion", use_container_width=True):
                reject_quest_suggestion(suggestion)
                st.session_state.pop("ai_quest_suggestion", None)
                st.info("Suggestion rejected. No quest was created.")

    st.markdown("---")


def _render_life_areas() -> None:
    """Display the configured system life areas."""
    st.subheader("Life Areas / System Information")
    st.write(" | ".join(LIFE_AREAS))
    st.markdown("---")


def main() -> None:
    """Run the Streamlit System Panel."""
    st.set_page_config(page_title="Life System Panel", page_icon="🎯", layout="wide")

    if not check_database_connection():
        st.error("Unable to connect to PostgreSQL. Please ensure Docker is running and the database is available.")
        return

    try:
        dashboard_data = get_dashboard_data()
    except ValueError as exc:
        st.error(str(exc))
        return
    except Exception:
        st.error("The dashboard could not load the system data. Please check the database connection and try again.")
        return

    user = dashboard_data["user"]
    mission = dashboard_data["mission"]
    user_skills = dashboard_data["user_skills"]
    pending_quests = dashboard_data["pending_quests"]
    completed_quests = dashboard_data["completed_quests"]
    all_skills = dashboard_data["all_skills"]

    skill_lookup = {user_skill.skill_id: user_skill.skill.name for user_skill in user_skills if user_skill.skill is not None}

    _render_player_status(user)
    _render_main_mission(mission)
    _render_career_path()
    _render_skills(user_skills)
    _render_ai_quest_generator(user, mission, user_skills)
    _render_pending_quests(user, pending_quests, skill_lookup)
    _render_completed_quests(completed_quests)
    _render_create_quest(user, all_skills)
    _render_life_areas()


if __name__ == "__main__":
    main()
