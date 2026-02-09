-- schema.sql
-- DB-first schema for admissions workflow
-- Target: PostgreSQL

BEGIN;

CREATE SCHEMA IF NOT EXISTS admissions;
SET search_path TO admissions;

-- ---------------------------------------------------------------------
-- Enums (keeps status values consistent without relying on application code)
-- ---------------------------------------------------------------------
DO $$ BEGIN
    CREATE TYPE process_status AS ENUM ('DRAFT', 'OPEN', 'CLOSED');
EXCEPTION WHEN duplicate_object THEN NULL;
END $$;

DO $$ BEGIN
    CREATE TYPE vacancy_status AS ENUM ('DRAFT', 'OPEN', 'CLOSED');
EXCEPTION WHEN duplicate_object THEN NULL;
END $$;

DO $$ BEGIN
    CREATE TYPE application_status AS ENUM ('DRAFT', 'SUBMITTED', 'WITHDRAWN');
EXCEPTION WHEN duplicate_object THEN NULL;
END $$;

-- ---------------------------------------------------------------------
-- Core entities
-- ---------------------------------------------------------------------

-- Candidate/person (minimal on purpose)
CREATE TABLE IF NOT EXISTS person (
    id              BIGSERIAL PRIMARY KEY,
    full_name       VARCHAR(255) NOT NULL,
    email           VARCHAR(254) NOT NULL,
    created_at      TIMESTAMPTZ  NOT NULL DEFAULT now(),

    CONSTRAINT uq_person_email UNIQUE (email)
);

-- Selection process
CREATE TABLE IF NOT EXISTS selection_process (
    id              BIGSERIAL PRIMARY KEY,
    title           VARCHAR(255) NOT NULL,
    status          process_status NOT NULL DEFAULT 'DRAFT',
    starts_at       TIMESTAMPTZ,
    ends_at         TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),

    CONSTRAINT ck_process_dates
        CHECK (starts_at IS NULL OR ends_at IS NULL OR starts_at < ends_at)
);

-- Vacancies inside a process
CREATE TABLE IF NOT EXISTS selection_process_vacancy (
    id                  BIGSERIAL PRIMARY KEY,
    selection_process_id BIGINT NOT NULL REFERENCES selection_process(id) ON DELETE RESTRICT,
    title               VARCHAR(255) NOT NULL,
    slots               INTEGER NOT NULL DEFAULT 1,
    status              vacancy_status NOT NULL DEFAULT 'DRAFT',
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now(),

    CONSTRAINT ck_vacancy_slots CHECK (slots > 0)
);

CREATE INDEX IF NOT EXISTS ix_selection_process_vacancy_process
    ON selection_process_vacancy(selection_process_id);

-- ---------------------------------------------------------------------
-- Scoring model
-- ---------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS vacancy_scoring_criterion (
    id                  BIGSERIAL PRIMARY KEY,
    selection_process_vacancy_id   BIGINT NOT NULL REFERENCES selection_process_vacancy(id) ON DELETE RESTRICT,
    label               VARCHAR(255) NOT NULL,
    max_points          NUMERIC(7,2) NOT NULL DEFAULT 0,
    display_order       INTEGER NOT NULL DEFAULT 1,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now(),

    CONSTRAINT ck_criterion_points CHECK (max_points >= 0),
    CONSTRAINT uq_criterion_order UNIQUE (selection_process_vacancy_id, display_order)
);

CREATE INDEX IF NOT EXISTS ix_criterion_vacancy
    ON vacancy_scoring_criterion(selection_process_vacancy_id);

-- ---------------------------------------------------------------------
-- Applications
-- ---------------------------------------------------------------------

-- Person applies to a vacancy
CREATE TABLE IF NOT EXISTS person_vacancy_application (
    id                  BIGSERIAL PRIMARY KEY,
    person_id            BIGINT NOT NULL REFERENCES person(id) ON DELETE RESTRICT,
    selection_process_vacancy_id   BIGINT NOT NULL REFERENCES selection_process_vacancy(id) ON DELETE RESTRICT,
    status              application_status NOT NULL DEFAULT 'DRAFT',
    submitted_at        TIMESTAMPTZ,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now(),

    CONSTRAINT uq_application UNIQUE (person_id, selection_process_vacancy_id),

    -- submitted_at must exist if status == SUBMITTED
    CONSTRAINT ck_submitted_at
        CHECK (
            (status <> 'SUBMITTED' AND submitted_at IS NULL)
            OR
            (status = 'SUBMITTED' AND submitted_at IS NOT NULL)
        )
);

CREATE INDEX IF NOT EXISTS ix_application_person
    ON person_vacancy_application(person_id);

CREATE INDEX IF NOT EXISTS ix_application_vacancy
    ON person_vacancy_application(selection_process_vacancy_id);

-- Candidate evidence for a given criterion within an application
CREATE TABLE IF NOT EXISTS application_criterion_evidence (
    id                          BIGSERIAL PRIMARY KEY,
    person_vacancy_application_id BIGINT NOT NULL REFERENCES person_vacancy_application(id) ON DELETE CASCADE,
    vacancy_scoring_criterion_id BIGINT NOT NULL REFERENCES vacancy_scoring_criterion(id) ON DELETE RESTRICT,
    payload                     TEXT,
    created_at                  TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at                  TIMESTAMPTZ NOT NULL DEFAULT now(),

    CONSTRAINT uq_evidence UNIQUE (person_vacancy_application_id, vacancy_scoring_criterion_id)
);

CREATE INDEX IF NOT EXISTS ix_evidence_application
    ON application_criterion_evidence(person_vacancy_application_id);

CREATE INDEX IF NOT EXISTS ix_evidence_criterion
    ON application_criterion_evidence(vacancy_scoring_criterion_id);

-- Evidence evaluation (1:1 in the MVP)
CREATE TABLE IF NOT EXISTS evidence_evaluation (
    id                          BIGSERIAL PRIMARY KEY,
    application_criterion_evidence_id BIGINT NOT NULL
        REFERENCES application_criterion_evidence(id) ON DELETE CASCADE,
    approved                    BOOLEAN NOT NULL DEFAULT TRUE,
    points_awarded              NUMERIC(7,2) NOT NULL DEFAULT 0,
    justification               TEXT,
    evaluated_by                VARCHAR(255),
    evaluated_at                TIMESTAMPTZ NOT NULL DEFAULT now(),

    CONSTRAINT uq_eval_evidence UNIQUE (application_criterion_evidence_id),
    CONSTRAINT ck_eval_points CHECK (points_awarded >= 0)
);

CREATE INDEX IF NOT EXISTS ix_eval_evidence
    ON evidence_evaluation(application_criterion_evidence_id);

-- ---------------------------------------------------------------------
-- Result snapshot (freezes results at closing time)
-- ---------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS vacancy_result_snapshot (
    id                  BIGSERIAL PRIMARY KEY,
    selection_process_vacancy_id   BIGINT NOT NULL REFERENCES selection_process_vacancy(id) ON DELETE RESTRICT,
    generated_at         TIMESTAMPTZ NOT NULL DEFAULT now(),
    checksum             CHAR(64) NOT NULL,
    result_json          JSONB NOT NULL,

    CONSTRAINT uq_snapshot UNIQUE (selection_process_vacancy_id, checksum)
);

CREATE INDEX IF NOT EXISTS ix_snapshot_vacancy
    ON vacancy_result_snapshot(selection_process_vacancy_id);

COMMIT;
