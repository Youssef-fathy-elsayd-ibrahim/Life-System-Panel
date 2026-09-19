# Life System — Project Specification

## 1. Project Overview

Life System is a real-life RPG-inspired personal development system.

The purpose of the system is to help the user improve their real-life abilities, career, productivity, discipline, fitness, learning, and personal development through an RPG-style progression system.

The application is NOT a game.

It is a productivity and personal-development system that uses concepts inspired by RPG systems, such as:

- Quests
- XP
- Levels
- Skills
- Missions
- Progression
- Achievements
- Titles

The system should feel like a personal "System Panel" that guides the user toward their long-term goals.

---

# 2. Main Objective

The user's current long-term career objective is:

> Become a Data Scientist.

The intended career progression is:

Data Analyst
    ↓
Data Engineer
    ↓
Data Scientist
    ↓
Data Scientist Specialist
    ↓
Senior Data Scientist Specialist

The system should support this progression but must NOT hard-code the progression in a way that prevents future customization.

The user should eventually be able to modify their main mission and career path.

---

# 3. Life Areas

The system should support multiple areas of real life.

Initial areas:

- Career
- Learning
- Fitness
- Personal Development
- Spiritual
- Health

The Career area is currently the primary focus because the user's main mission is career development.

However, the system must be designed so that other areas can become equally important in the future.

---

# 4. Phase 1 Scope

Phase 1 is the foundation of the entire system.

Phase 1 must implement:

1. User profile
2. Main mission
3. Skills
4. Quests
5. Quest completion
6. XP system
7. Level system
8. Skill XP
9. Basic dashboard
10. PostgreSQL database
11. Basic application architecture

Phase 1 must NOT implement:

- AI
- AI-generated quests
- Hidden quests
- AI assistant
- Advanced achievements
- Advanced titles
- Notifications
- Mobile application
- React frontend
- FastAPI
- Cloud deployment
- Complex authentication
- Machine learning

These features belong to future phases.

---

# 5. Technology Stack

Phase 1 should use:

- Python
- Streamlit
- PostgreSQL
- SQLAlchemy
- Docker
- python-dotenv
- Git
- GitHub

The application should be developed locally first.

The database should run inside Docker.

Streamlit will be used as the initial user interface.

React and FastAPI should NOT be introduced during Phase 1.

---

# 6. Architecture

The application should follow this basic architecture:

Streamlit Dashboard
        ↓
Service Layer
        ↓
SQLAlchemy
        ↓
PostgreSQL

The application should separate:

- UI
- Database connection
- Database models
- Business logic

The Streamlit dashboard should not contain all business logic directly.

---

# 7. Project Structure

The intended project structure is:

life-system/
│
├── PROJECT_SPEC.md
│
├── app/
│   ├── __init__.py
│   ├── dashboard.py
│   ├── config.py
│   │
│   ├── database/
│   │   ├── __init__.py
│   │   ├── connection.py
│   │   └── models.py
│   │
│   └── services/
│       ├── __init__.py
│       ├── quest_service.py
│       ├── xp_service.py
│       └── skill_service.py
│
├── tests/
│
├── .env
├── .gitignore
├── docker-compose.yml
├── requirements.txt
└── README.md

The structure may be adjusted slightly if there is a strong technical reason, but unnecessary complexity should be avoided.

---

# 8. User

Phase 1 supports one primary user.

The initial user profile should contain:

- ID
- Name
- Level
- Total XP
- Creation date

The architecture should not prevent supporting multiple users in the future.

Example:

Name:
Youssef

Starting Level:
1

Starting XP:
0

---

# 9. Main Mission

The user should have a main mission.

Initial value:

> Become a Data Scientist

The mission should contain:

- ID
- User ID
- Title
- Description
- Status
- Creation date

Example:

Title:
Become a Data Scientist

Status:
ACTIVE

The system should allow the mission to be changed in the future.

---

# 10. Skills

Skills represent abilities that the user is developing.

Initial Data Analyst skills:

- Excel
- SQL
- Power BI
- Statistics
- Data Visualization

Initial Data Engineering skills:

- Python
- ETL
- PostgreSQL
- Docker
- Data Warehousing

Initial Data Science skills:

- Python
- Statistics
- Data Analysis
- Machine Learning
- Deep Learning

Skills should contain:

- ID
- Name
- Category

The user's progress for each skill should be stored separately.

User skill progress should contain:

- User ID
- Skill ID
- Skill XP
- Skill Level

---

# 11. Quests

Quests are actionable real-life tasks.

Initial quest types:

- Daily
- Side
- Urgent
- Challenge

Each quest should contain:

- ID
- User ID
- Title
- Description
- Quest type
- Difficulty
- XP reward
- Related skill
- Status
- Creation date
- Completion date

Quest statuses should include at minimum:

- PENDING
- COMPLETED

The system should allow future statuses such as:

- FAILED
- EXPIRED
- CANCELLED

but they are not required for Phase 1.

---

# 12. Quest Difficulty

Initial difficulty levels:

- Easy
- Medium
- Hard
- Epic

Default XP rewards:

Easy:
10 XP

Medium:
50 XP

Hard:
100 XP

Epic:
250 XP

The system should allow these values to be changed later.

---

# 13. XP System

The user receives XP when completing quests.

Example:

Complete a Medium quest:

+50 XP

The user's total XP should increase.

The system should also record XP transactions.

An XP transaction should contain:

- ID
- User ID
- Quest ID
- XP amount
- Reason
- Creation date

This allows the system to maintain an XP history.

---

# 14. Skill XP

Quests may reward both general XP and Skill XP.

Example:

Quest:

"Complete SQL Window Functions Practice"

Reward:

+50 Character XP
+20 SQL Skill XP

Completing the quest should:

1. Mark the quest as completed.
2. Add 50 XP to the user's total XP.
3. Add 20 XP to SQL.
4. Create an XP transaction.
5. Update the dashboard.

---

# 15. Level System

The initial level system should remain simple.

XP required for the next level:

100 × current level

Examples:

Level 1 → 100 XP
Level 2 → 200 XP
Level 3 → 300 XP
Level 4 → 400 XP

When the user reaches the required XP:

- Increase the user's level.
- Preserve accumulated XP.
- Display a level-up notification/message.

The level system should be implemented in a way that can be changed later.

---

# 16. Quest Completion Flow

The main system flow is:

Create Quest
    ↓
Quest appears on Dashboard
    ↓
User clicks Complete
    ↓
Quest status becomes COMPLETED
    ↓
Completion timestamp is recorded
    ↓
Character XP is awarded
    ↓
Skill XP is awarded if applicable
    ↓
XP transaction is recorded
    ↓
User level is checked
    ↓
Dashboard updates

This flow is one of the most important requirements of Phase 1.

---

# 17. Dashboard

The initial dashboard should display:

## User Information

- Name
- Current level
- Current XP
- XP required for next level
- XP progress bar

## Main Mission

Display:

> Become a Data Scientist

## Daily Quests

Display pending daily quests.

Each quest should show:

- Title
- Description
- Difficulty
- XP reward
- Related skill
- Complete button

## Side Quests

Display pending side quests.

## Urgent Quests

Display pending urgent quests.

## Challenge Quests

Display pending challenge quests.

## Skills

Display the user's current skills and their progress.

Example:

SQL
██████░░░░
60 XP

Python
████░░░░░░
40 XP

Power BI
█████░░░░░
50 XP

---

# 18. Quest Creation

Phase 1 should NOT use AI to create quests.

The user should be able to create quests manually.

The application should provide a basic quest creation interface containing:

- Title
- Description
- Type
- Difficulty
- XP reward
- Related skill

The system should validate the input.

---

# 19. Database

PostgreSQL should be the primary database.

Initial tables:

users

missions

skills

user_skills

quests

xp_transactions

Relationships should use foreign keys.

The database should maintain data integrity.

---

# 20. Environment Configuration

Database credentials must NOT be hard-coded in Python files.

Use environment variables.

Example:

DATABASE_URL=postgresql://...

The `.env` file should not be committed to Git.

`.env` must be included in `.gitignore`.

A `.env.example` file may be added later.

---

# 21. Docker

PostgreSQL should run using Docker Compose.

The application should be able to connect to the PostgreSQL container locally.

The database should use a persistent Docker volume so data is not lost when the container is restarted.

---

# 22. Error Handling

The application should handle common errors gracefully.

Examples:

- Database unavailable
- Invalid quest input
- Quest already completed
- Missing skill
- Invalid XP value

The application should show useful error messages instead of crashing whenever possible.

---

# 23. Testing

Phase 1 should include basic tests for:

- XP calculation
- Level calculation
- Quest completion
- Skill XP updates

The goal is not to achieve complete test coverage.

The goal is to verify the core business logic.

---

# 24. Design Principles

The project should follow these principles:

1. Keep the MVP simple.
2. Avoid unnecessary technologies.
3. Keep business logic separate from UI code.
4. Use PostgreSQL for persistent data.
5. Use SQLAlchemy for database access.
6. Keep configuration outside the source code.
7. Write readable and maintainable Python.
8. Build incrementally.
9. Do not implement future features prematurely.
10. Prefer working functionality over visual complexity.

---

# 25. Future Phases

These are NOT part of Phase 1.

## Phase 2 — AI Quest Generator

AI will generate personalized quests based on:

- Main mission
- Skills
- XP
- Previous quests
- Completed quests
- Weak areas
- Recent activity

The AI must avoid repetitive quests.

---

## Phase 3 — Advanced RPG System

Possible features:

- Skill trees
- Titles
- Achievements
- Streaks
- Hidden quests
- Quest rarity
- Milestones
- Better progression system

---

## Phase 4 — Adaptive System

The system analyzes user progress and dynamically adapts quests.

Possible features:

- Weekly reviews
- Progress analysis
- Personalized recommendations
- Difficulty adaptation
- Goal adjustment
- Life-area balancing

---

## Phase 5 — Full System

Possible features:

- AI personal assistant
- Notifications
- Mobile application
- Web application
- Advanced analytics
- Cloud deployment
- Authentication
- Multiple users
- Integrations with external services

---

# 26. Phase 1 Definition of Done

Phase 1 is complete when the following scenario works:

1. Application starts successfully.
2. PostgreSQL database is running.
3. User profile exists.
4. Main mission exists.
5. Skills exist.
6. User can create a quest.
7. Quest appears on the dashboard.
8. User can complete the quest.
9. Quest becomes COMPLETED.
10. Character XP increases.
11. Skill XP increases when applicable.
12. XP transaction is recorded.
13. User level updates when enough XP is earned.
14. Dashboard reflects the updated progress.
15. Core functionality has basic tests.
16. No AI functionality is required.

---

# 27. Important Development Rule

Do NOT build the entire project at once.

Implement the project incrementally.

Recommended order:

1. Project structure
2. Environment configuration
3. Docker PostgreSQL
4. Database connection
5. Database models
6. Database initialization
7. Quest service
8. XP service
9. Skill service
10. Streamlit dashboard
11. Quest creation
12. Quest completion
13. Level system
14. Tests
15. Documentation

After each step, verify that the application still works before moving to the next step.

Do not implement future phases unless explicitly requested.