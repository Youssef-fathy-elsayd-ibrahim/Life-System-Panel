"""SQLAlchemy ORM models for the Life System Phase 1 database layer."""

from __future__ import annotations

from datetime import datetime
from enum import Enum

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Enum as SAEnum,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models."""


class MissionStatus(str, Enum):
    ACTIVE = "ACTIVE"
    COMPLETED = "COMPLETED"
    ARCHIVED = "ARCHIVED"


class QuestType(str, Enum):
    DAILY = "Daily"
    SIDE = "Side"
    URGENT = "Urgent"
    CHALLENGE = "Challenge"


class QuestDifficulty(str, Enum):
    EASY = "Easy"
    MEDIUM = "Medium"
    HARD = "Hard"
    EPIC = "Epic"


class QuestStatus(str, Enum):
    PENDING = "PENDING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    EXPIRED = "EXPIRED"
    CANCELLED = "CANCELLED"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    level: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    total_xp: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
    )

    missions: Mapped[list["Mission"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )
    user_skills: Mapped[list["UserSkill"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )
    quests: Mapped[list["Quest"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )
    xp_transactions: Mapped[list["XPTransaction"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )

    __table_args__ = (
        CheckConstraint("level >= 1", name="ck_users_level_min_1"),
        CheckConstraint("total_xp >= 0", name="ck_users_total_xp_non_negative"),
    )


class Mission(Base):
    __tablename__ = "missions"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[MissionStatus] = mapped_column(
        SAEnum(MissionStatus, native_enum=False),
        nullable=False,
        default=MissionStatus.ACTIVE,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
    )

    user: Mapped[User] = relationship(back_populates="missions")


class Skill(Base):
    __tablename__ = "skills"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False, unique=True)
    category: Mapped[str] = mapped_column(String(150), nullable=False)

    user_skills: Mapped[list["UserSkill"]] = relationship(
        back_populates="skill",
        cascade="all, delete-orphan",
    )
    quests: Mapped[list["Quest"]] = relationship(
        back_populates="skill",
    )


class UserSkill(Base):
    __tablename__ = "user_skills"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    skill_id: Mapped[int] = mapped_column(
        ForeignKey("skills.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    skill_xp: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    skill_level: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    user: Mapped[User] = relationship(back_populates="user_skills")
    skill: Mapped[Skill] = relationship(back_populates="user_skills")

    __table_args__ = (
        UniqueConstraint("user_id", "skill_id", name="uq_user_skill"),
        CheckConstraint("skill_xp >= 0", name="ck_user_skills_skill_xp_non_negative"),
        CheckConstraint("skill_level >= 1", name="ck_user_skills_skill_level_min_1"),
    )


class Quest(Base):
    __tablename__ = "quests"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    skill_id: Mapped[int | None] = mapped_column(
        ForeignKey("skills.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    quest_type: Mapped[QuestType] = mapped_column(
        SAEnum(QuestType, native_enum=False),
        nullable=False,
    )
    difficulty: Mapped[QuestDifficulty] = mapped_column(
        SAEnum(QuestDifficulty, native_enum=False),
        nullable=False,
    )
    xp_reward: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    status: Mapped[QuestStatus] = mapped_column(
        SAEnum(QuestStatus, native_enum=False),
        nullable=False,
        default=QuestStatus.PENDING,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    user: Mapped[User] = relationship(back_populates="quests")
    skill: Mapped[Skill] = relationship(back_populates="quests")
    xp_transactions: Mapped[list["XPTransaction"]] = relationship(
        back_populates="quest",
        cascade="all, delete-orphan",
    )

    __table_args__ = (
        Index("ix_quests_user_status", "user_id", "status"),
        CheckConstraint("xp_reward >= 0", name="ck_quests_xp_reward_non_negative"),
    )


class XPTransaction(Base):
    __tablename__ = "xp_transactions"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    quest_id: Mapped[int | None] = mapped_column(
        ForeignKey("quests.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    xp_amount: Mapped[int] = mapped_column(Integer, nullable=False)
    reason: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
    )

    user: Mapped[User] = relationship(back_populates="xp_transactions")
    quest: Mapped[Quest | None] = relationship(back_populates="xp_transactions")

    __table_args__ = (
        CheckConstraint("xp_amount != 0", name="ck_xp_transactions_xp_amount_non_zero"),
    )
