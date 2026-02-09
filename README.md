# Recruitment & Selection Engine (Admissions API)

A recruitment system built with **Python** and **Django REST Framework**, specifically designed for complex, multi-step application journeys. This project focuses on domain-driven design, data integrity, and strict architectural standards.

## 🚀 Architectural Highlights

- **Service Layer Pattern**: All business logic is decoupled from views into pure Python services, ensuring the "Screaming Architecture" principle and high testability.
- **Stateful Candidate Wizard**: A secure, session-based application funnel that prevents step-skipping (Select Vacancy → Identify → Evidence Submission → Final Submit).
- **Data Integrity & Auditability**:
    - **SHA256 Checksums**: Every final ranking generates an immutable snapshot with a checksum to detect tampering.
    - **Idempotency**: "Find or Create" logic for candidate profiles and robust "Upsert" logic for application drafts.
- **Expert Database Management**: Implementation of `managed = False` models, handling manual timestamping, constraints, and relational integrity for pre-existing database schemas.

## 🛠 Tech Stack

- **OS**: FreeBSD 14.3 (Unix-based environment)
- **Language**: Python 3.12
- **Framework**: Django 5.2 + DRF
- **Database**: PostgreSQL 17
- **Linter**: Pylint (Strictly enforced with custom `.pylintrc`)
- **Process Management**: Manual session namespace handling for stateful flows.

## ⚙️ Setup & Installation

This project is environment-agnostic. Since it uses `managed = False` models, the database must be initialized manually using the provided SQL scripts.

### 1. Database Initialization

Use the helper script to set up the database schema and initial state:

```bash
cd db/
chmod +x init.sh
./init.sh
cd ..
```

> **Do not forget to migrate Django data!**

2. Python Environment

Create a virtual environment and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate  # Or 'source .venv/bin/activate.csh' for tcsh
pip install -r requirements.txt
```

3. Run the Server

```bash
python src/manage.py runserver
```

## 🏗 Core Modules

### 1. The Application Wizard

To ensure high-quality data, candidates follow a stateful flow managed by the `ApplicationFlowMixin`. This ensures that criteria are only fetched and evidence is only submitted once a valid session context (Vacancy + Person) is established.

### 2. Evidence-Based Evaluation

Instead of simple form submissions, this engine supports scoring criteria. Candidates submit **Evidence** for specific criteria, which are then graded by administrators. Business rules prevent awarded points from exceeding the defined maximum.

### 3. Immutable Ranking Snapshots

The `VacancyResultSnapshot` service aggregates all evaluations into a final ranking. This data is serialized and stored with a SHA256 hash, creating a permanent, auditable record of the selection result.

## 🚦 Running the Integration Flow

The system includes an End-to-End (E2E) integration script that simulates the entire lifecycle from vacancy creation to final ranking.
