"""Initial SAKSHAM 24-entity explicit reversible relational schema.

Revision ID: 0001_initial_saksham
Revises:
Create Date: 2026-12-10

Phase 2B.0 Migration Architecture Notes:
- Replaces dynamic `Base.metadata.create_all` / `drop_all` with explicit, frozen,
  reversible `op.create_table` and `op.create_index` operations in topological FK order.
- Preserves 100% schema parity with the existing SQLite baseline (`0001_initial_saksham`).
- Supports offline SQL emission (`alembic upgrade head --sql`) across SQLite and PostgreSQL dialects.
- PostgreSQL `pgvector` extension, configurable-dimension vector storage, and HNSW index DDL
  are intentionally isolated to the pending Phase 2B.1 PostgreSQL migration (untested until
  Docker/PostgreSQL with `pgvector` is provisioned).
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0001_initial_saksham"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # --- Tier 0: Independent root tables ---
    op.create_table(
        "audit_logs",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("actor_user_id", sa.String(length=36), nullable=True),
        sa.Column("actor_role", sa.String(length=30), nullable=False),
        sa.Column("action", sa.String(length=100), nullable=False),
        sa.Column("resource_type", sa.String(length=60), nullable=False),
        sa.Column("resource_id", sa.String(length=64), nullable=True),
        sa.Column("case_id", sa.String(length=36), nullable=True),
        sa.Column("outcome", sa.String(length=30), nullable=False),
        sa.Column("safe_metadata_json", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_audit_logs_action"), "audit_logs", ["action"], unique=False)
    op.create_index(op.f("ix_audit_logs_actor_user_id"), "audit_logs", ["actor_user_id"], unique=False)
    op.create_index(op.f("ix_audit_logs_case_id"), "audit_logs", ["case_id"], unique=False)

    op.create_table(
        "legal_sources",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("source_code", sa.String(length=80), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("source_type", sa.String(length=50), nullable=False),
        sa.Column("authority_tier", sa.String(length=50), nullable=False),
        sa.Column("jurisdiction", sa.String(length=100), nullable=False),
        sa.Column("year", sa.Integer(), nullable=False),
        sa.Column("version_or_amendment_note", sa.String(length=255), nullable=False),
        sa.Column("official_reference_url", sa.String(length=400), nullable=True),
        sa.Column("provenance_and_license", sa.String(length=300), nullable=False),
        sa.Column("is_authoritative", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_legal_sources_source_code"), "legal_sources", ["source_code"], unique=True)
    op.create_index(op.f("ix_legal_sources_source_type"), "legal_sources", ["source_type"], unique=False)

    op.create_table(
        "users",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("full_name", sa.String(length=200), nullable=False),
        sa.Column("phone", sa.String(length=30), nullable=True),
        sa.Column("role", sa.String(length=30), nullable=False),
        sa.Column("preferred_language", sa.String(length=10), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("is_demo", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_users_email"), "users", ["email"], unique=True)
    op.create_index(op.f("ix_users_role"), "users", ["role"], unique=False)

    # --- Tier 1: Direct dependents on users & legal_sources ---
    op.create_table(
        "cases",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("case_number", sa.String(length=40), nullable=False),
        sa.Column("client_user_id", sa.String(length=36), nullable=False),
        sa.Column("assigned_lawyer_user_id", sa.String(length=36), nullable=True),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("domain_category", sa.String(length=100), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("state_jurisdiction", sa.String(length=80), nullable=False),
        sa.Column("district", sa.String(length=100), nullable=True),
        sa.Column("personal_law_context", sa.String(length=120), nullable=True),
        sa.Column("property_type_context", sa.String(length=120), nullable=True),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column("urgency", sa.String(length=40), nullable=False),
        sa.Column("intake_conversation_json", sa.JSON(), nullable=False),
        sa.Column("missing_info_items_json", sa.JSON(), nullable=False),
        sa.Column("is_demo", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["assigned_lawyer_user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["client_user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_cases_assigned_lawyer_user_id"), "cases", ["assigned_lawyer_user_id"], unique=False)
    op.create_index(op.f("ix_cases_case_number"), "cases", ["case_number"], unique=True)
    op.create_index(op.f("ix_cases_client_user_id"), "cases", ["client_user_id"], unique=False)
    op.create_index(op.f("ix_cases_domain_category"), "cases", ["domain_category"], unique=False)
    op.create_index(op.f("ix_cases_status"), "cases", ["status"], unique=False)

    op.create_table(
        "client_profiles",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("user_id", sa.String(length=36), nullable=False),
        sa.Column("state", sa.String(length=80), nullable=False),
        sa.Column("district", sa.String(length=100), nullable=True),
        sa.Column("taluk_or_city", sa.String(length=120), nullable=True),
        sa.Column("age_group", sa.String(length=40), nullable=True),
        sa.Column("marital_status", sa.String(length=50), nullable=True),
        sa.Column("preferred_contact_mode", sa.String(length=40), nullable=False),
        sa.Column("legal_aid_interest", sa.Boolean(), nullable=False),
        sa.Column("safety_quick_exit_enabled", sa.Boolean(), nullable=False),
        sa.Column("onboarding_completed", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id"),
    )

    op.create_table(
        "lawyer_profiles",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("user_id", sa.String(length=36), nullable=False),
        sa.Column("bar_council_number", sa.String(length=100), nullable=False),
        sa.Column("state_bar_council", sa.String(length=120), nullable=False),
        sa.Column("enrollment_year", sa.Integer(), nullable=True),
        sa.Column("years_experience", sa.Integer(), nullable=False),
        sa.Column("practice_districts", sa.JSON(), nullable=False),
        sa.Column("practice_courts", sa.JSON(), nullable=False),
        sa.Column("specialisations", sa.JSON(), nullable=False),
        sa.Column("languages", sa.JSON(), nullable=False),
        sa.Column("office_city", sa.String(length=100), nullable=False),
        sa.Column("bio", sa.Text(), nullable=True),
        sa.Column("consultation_mode", sa.String(length=80), nullable=False),
        sa.Column("fee_structure_note", sa.String(length=200), nullable=False),
        sa.Column("accepts_legal_aid_referrals", sa.Boolean(), nullable=False),
        sa.Column("verification_status", sa.String(length=40), nullable=False),
        sa.Column("is_demo", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id"),
    )
    op.create_index(op.f("ix_lawyer_profiles_bar_council_number"), "lawyer_profiles", ["bar_council_number"], unique=False)
    op.create_index(op.f("ix_lawyer_profiles_verification_status"), "lawyer_profiles", ["verification_status"], unique=False)

    op.create_table(
        "legal_provisions",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("legal_source_id", sa.String(length=36), nullable=False),
        sa.Column("domain_category", sa.String(length=100), nullable=False),
        sa.Column("section_or_citation", sa.String(length=140), nullable=False),
        sa.Column("heading", sa.String(length=255), nullable=False),
        sa.Column("plain_language_explanation", sa.Text(), nullable=False),
        sa.Column("legal_text_or_principle", sa.Text(), nullable=False),
        sa.Column("personal_law_applicability", sa.String(length=220), nullable=False),
        sa.Column("karnataka_implementation_note", sa.Text(), nullable=True),
        sa.Column("practical_next_steps_json", sa.JSON(), nullable=False),
        sa.Column("faqs_json", sa.JSON(), nullable=False),
        sa.Column("caution_note", sa.String(length=350), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["legal_source_id"], ["legal_sources.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_legal_provisions_domain_category"), "legal_provisions", ["domain_category"], unique=False)
    op.create_index(op.f("ix_legal_provisions_legal_source_id"), "legal_provisions", ["legal_source_id"], unique=False)
    op.create_index(op.f("ix_legal_provisions_section_or_citation"), "legal_provisions", ["section_or_citation"], unique=False)

    op.create_table(
        "notifications",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("user_id", sa.String(length=36), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("body", sa.String(length=500), nullable=False),
        sa.Column("notification_type", sa.String(length=50), nullable=False),
        sa.Column("related_case_id", sa.String(length=36), nullable=True),
        sa.Column("is_read", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_notifications_user_id"), "notifications", ["user_id"], unique=False)

    # --- Tier 2: Dependents on cases, lawyer_profiles & legal_provisions ---
    op.create_table(
        "appointments",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("case_id", sa.String(length=36), nullable=True),
        sa.Column("client_user_id", sa.String(length=36), nullable=False),
        sa.Column("lawyer_user_id", sa.String(length=36), nullable=False),
        sa.Column("title", sa.String(length=220), nullable=False),
        sa.Column("scheduled_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("duration_minutes", sa.Integer(), nullable=False),
        sa.Column("mode", sa.String(length=40), nullable=False),
        sa.Column("location_or_link", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["case_id"], ["cases.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["client_user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["lawyer_user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_appointments_case_id"), "appointments", ["case_id"], unique=False)
    op.create_index(op.f("ix_appointments_client_user_id"), "appointments", ["client_user_id"], unique=False)
    op.create_index(op.f("ix_appointments_lawyer_user_id"), "appointments", ["lawyer_user_id"], unique=False)

    op.create_table(
        "case_participants",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("case_id", sa.String(length=36), nullable=False),
        sa.Column("user_id", sa.String(length=36), nullable=True),
        sa.Column("participant_name", sa.String(length=200), nullable=False),
        sa.Column("role_in_case", sa.String(length=50), nullable=False),
        sa.Column("relationship_note", sa.String(length=200), nullable=True),
        sa.Column("access_enabled", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["case_id"], ["cases.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_case_participants_case_id"), "case_participants", ["case_id"], unique=False)

    op.create_table(
        "consent_records",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("client_user_id", sa.String(length=36), nullable=False),
        sa.Column("grantee_user_id", sa.String(length=36), nullable=True),
        sa.Column("case_id", sa.String(length=36), nullable=True),
        sa.Column("consent_scope", sa.String(length=60), nullable=False),
        sa.Column("purpose_statement", sa.Text(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("granted_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["case_id"], ["cases.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["client_user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["grantee_user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_consent_records_case_id"), "consent_records", ["case_id"], unique=False)
    op.create_index(op.f("ix_consent_records_client_user_id"), "consent_records", ["client_user_id"], unique=False)
    op.create_index(op.f("ix_consent_records_is_active"), "consent_records", ["is_active"], unique=False)

    op.create_table(
        "documents",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("owner_user_id", sa.String(length=36), nullable=False),
        sa.Column("case_id", sa.String(length=36), nullable=True),
        sa.Column("original_filename", sa.String(length=255), nullable=False),
        sa.Column("storage_key", sa.String(length=255), nullable=False),
        sa.Column("mime_type", sa.String(length=120), nullable=False),
        sa.Column("file_size_bytes", sa.Integer(), nullable=False),
        sa.Column("sha256_hash", sa.String(length=64), nullable=False),
        sa.Column("category", sa.String(length=60), nullable=False),
        sa.Column("description", sa.String(length=500), nullable=True),
        sa.Column("processing_status", sa.String(length=40), nullable=False),
        sa.Column("extracted_text", sa.Text(), nullable=True),
        sa.Column("extraction_notice", sa.String(length=255), nullable=False),
        sa.Column("is_demo", sa.Boolean(), nullable=False),
        sa.Column("uploaded_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["case_id"], ["cases.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["owner_user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("storage_key"),
    )
    op.create_index(op.f("ix_documents_case_id"), "documents", ["case_id"], unique=False)
    op.create_index(op.f("ix_documents_category"), "documents", ["category"], unique=False)
    op.create_index(op.f("ix_documents_owner_user_id"), "documents", ["owner_user_id"], unique=False)

    op.create_table(
        "lawyer_verifications",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("lawyer_profile_id", sa.String(length=36), nullable=False),
        sa.Column("submitted_bar_number", sa.String(length=100), nullable=False),
        sa.Column("supporting_reference", sa.String(length=255), nullable=True),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("verification_notes", sa.Text(), nullable=True),
        sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["lawyer_profile_id"], ["lawyer_profiles.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_lawyer_verifications_lawyer_profile_id"), "lawyer_verifications", ["lawyer_profile_id"], unique=False)

    op.create_table(
        "legal_document_chunks",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("legal_source_id", sa.String(length=36), nullable=False),
        sa.Column("legal_provision_id", sa.String(length=36), nullable=True),
        sa.Column("chunk_index", sa.Integer(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("search_keywords", sa.Text(), nullable=False),
        sa.Column("embedding_vector", sa.JSON(), nullable=True),
        sa.Column("metadata_json", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["legal_provision_id"], ["legal_provisions.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["legal_source_id"], ["legal_sources.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_legal_document_chunks_legal_provision_id"), "legal_document_chunks", ["legal_provision_id"], unique=False)
    op.create_index(op.f("ix_legal_document_chunks_legal_source_id"), "legal_document_chunks", ["legal_source_id"], unique=False)

    op.create_table(
        "research_references",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("case_id", sa.String(length=36), nullable=False),
        sa.Column("added_by_user_id", sa.String(length=36), nullable=False),
        sa.Column("legal_provision_id", sa.String(length=36), nullable=True),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("citation", sa.String(length=160), nullable=False),
        sa.Column("lawyer_analysis_note", sa.Text(), nullable=False),
        sa.Column("is_ai_suggested", sa.Boolean(), nullable=False),
        sa.Column("verified_by_lawyer", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["added_by_user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["case_id"], ["cases.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["legal_provision_id"], ["legal_provisions.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_research_references_case_id"), "research_references", ["case_id"], unique=False)

    op.create_table(
        "tasks",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("case_id", sa.String(length=36), nullable=True),
        sa.Column("assigned_to_user_id", sa.String(length=36), nullable=False),
        sa.Column("created_by_user_id", sa.String(length=36), nullable=False),
        sa.Column("title", sa.String(length=220), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("task_type", sa.String(length=50), nullable=False),
        sa.Column("priority", sa.String(length=30), nullable=False),
        sa.Column("status", sa.String(length=30), nullable=False),
        sa.Column("due_date_display", sa.String(length=60), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["assigned_to_user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["case_id"], ["cases.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["created_by_user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_tasks_assigned_to_user_id"), "tasks", ["assigned_to_user_id"], unique=False)
    op.create_index(op.f("ix_tasks_case_id"), "tasks", ["case_id"], unique=False)
    op.create_index(op.f("ix_tasks_status"), "tasks", ["status"], unique=False)

    # --- Tier 3: Dependents on documents & consent_records ---
    op.create_table(
        "access_permissions",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("case_id", sa.String(length=36), nullable=False),
        sa.Column("document_id", sa.String(length=36), nullable=True),
        sa.Column("granted_by_user_id", sa.String(length=36), nullable=False),
        sa.Column("grantee_user_id", sa.String(length=36), nullable=False),
        sa.Column("consent_record_id", sa.String(length=36), nullable=False),
        sa.Column("permission_type", sa.String(length=50), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("granted_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["case_id"], ["cases.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["consent_record_id"], ["consent_records.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["document_id"], ["documents.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["granted_by_user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["grantee_user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_access_perm_lookup", "access_permissions", ["case_id", "grantee_user_id", "is_active"], unique=False)
    op.create_index(op.f("ix_access_permissions_case_id"), "access_permissions", ["case_id"], unique=False)
    op.create_index(op.f("ix_access_permissions_consent_record_id"), "access_permissions", ["consent_record_id"], unique=False)
    op.create_index(op.f("ix_access_permissions_document_id"), "access_permissions", ["document_id"], unique=False)
    op.create_index(op.f("ix_access_permissions_granted_by_user_id"), "access_permissions", ["granted_by_user_id"], unique=False)
    op.create_index(op.f("ix_access_permissions_grantee_user_id"), "access_permissions", ["grantee_user_id"], unique=False)
    op.create_index(op.f("ix_access_permissions_is_active"), "access_permissions", ["is_active"], unique=False)

    op.create_table(
        "case_facts",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("case_id", sa.String(length=36), nullable=False),
        sa.Column("source_type", sa.String(length=50), nullable=False),
        sa.Column("fact_category", sa.String(length=80), nullable=False),
        sa.Column("fact_label", sa.String(length=160), nullable=False),
        sa.Column("fact_value", sa.Text(), nullable=False),
        sa.Column("verification_note", sa.String(length=220), nullable=False),
        sa.Column("source_document_id", sa.String(length=36), nullable=True),
        sa.Column("verified_by_lawyer", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["case_id"], ["cases.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["source_document_id"], ["documents.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_case_facts_case_id"), "case_facts", ["case_id"], unique=False)
    op.create_index(op.f("ix_case_facts_source_type"), "case_facts", ["source_type"], unique=False)

    op.create_table(
        "case_timeline_events",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("case_id", sa.String(length=36), nullable=False),
        sa.Column("event_date_display", sa.String(length=60), nullable=False),
        sa.Column("title", sa.String(length=220), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("source_type", sa.String(length=40), nullable=False),
        sa.Column("source_document_id", sa.String(length=36), nullable=True),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["case_id"], ["cases.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["source_document_id"], ["documents.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_case_timeline_events_case_id"), "case_timeline_events", ["case_id"], unique=False)

    op.create_table(
        "consultation_requests",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("case_id", sa.String(length=36), nullable=False),
        sa.Column("client_user_id", sa.String(length=36), nullable=False),
        sa.Column("lawyer_user_id", sa.String(length=36), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("client_message", sa.Text(), nullable=False),
        sa.Column("lawyer_response_note", sa.Text(), nullable=True),
        sa.Column("preferred_mode", sa.String(length=40), nullable=False),
        sa.Column("shared_document_ids", sa.JSON(), nullable=False),
        sa.Column("consent_record_id", sa.String(length=36), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("responded_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["case_id"], ["cases.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["client_user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["consent_record_id"], ["consent_records.id"]),
        sa.ForeignKeyConstraint(["lawyer_user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_consultation_requests_case_id"), "consultation_requests", ["case_id"], unique=False)
    op.create_index(op.f("ix_consultation_requests_client_user_id"), "consultation_requests", ["client_user_id"], unique=False)
    op.create_index(op.f("ix_consultation_requests_lawyer_user_id"), "consultation_requests", ["lawyer_user_id"], unique=False)
    op.create_index(op.f("ix_consultation_requests_status"), "consultation_requests", ["status"], unique=False)

    op.create_table(
        "document_metadata",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("document_id", sa.String(length=36), nullable=False),
        sa.Column("page_count", sa.Integer(), nullable=False),
        sa.Column("detected_language", sa.String(length=30), nullable=False),
        sa.Column("inferred_document_type", sa.String(length=80), nullable=False),
        sa.Column("classification_confidence", sa.Float(), nullable=False),
        sa.Column("detected_dates_json", sa.JSON(), nullable=False),
        sa.Column("detected_references_json", sa.JSON(), nullable=False),
        sa.Column("detected_parties_json", sa.JSON(), nullable=False),
        sa.Column("extraction_summary", sa.Text(), nullable=True),
        sa.Column("is_legally_verified", sa.Boolean(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["document_id"], ["documents.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("document_id"),
    )

    op.create_table(
        "evidence_items",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("case_id", sa.String(length=36), nullable=False),
        sa.Column("document_id", sa.String(length=36), nullable=True),
        sa.Column("title", sa.String(length=220), nullable=False),
        sa.Column("evidence_category", sa.String(length=80), nullable=False),
        sa.Column("relevance_explanation", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("requested_by_user_id", sa.String(length=36), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["case_id"], ["cases.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["document_id"], ["documents.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["requested_by_user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_evidence_items_case_id"), "evidence_items", ["case_id"], unique=False)
    op.create_index(op.f("ix_evidence_items_status"), "evidence_items", ["status"], unique=False)

    op.create_table(
        "extracted_entities",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("document_id", sa.String(length=36), nullable=False),
        sa.Column("case_id", sa.String(length=36), nullable=True),
        sa.Column("entity_type", sa.String(length=50), nullable=False),
        sa.Column("entity_value", sa.String(length=255), nullable=False),
        sa.Column("context_excerpt", sa.String(length=400), nullable=True),
        sa.Column("extractor_engine", sa.String(length=60), nullable=False),
        sa.Column("verification_status", sa.String(length=40), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["case_id"], ["cases.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["document_id"], ["documents.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_extracted_entities_case_id"), "extracted_entities", ["case_id"], unique=False)
    op.create_index(op.f("ix_extracted_entities_document_id"), "extracted_entities", ["document_id"], unique=False)
    op.create_index(op.f("ix_extracted_entities_entity_type"), "extracted_entities", ["entity_type"], unique=False)

    # --- Tier 4: Dependent on evidence_items ---
    op.create_table(
        "messages",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("case_id", sa.String(length=36), nullable=False),
        sa.Column("sender_user_id", sa.String(length=36), nullable=False),
        sa.Column("recipient_user_id", sa.String(length=36), nullable=True),
        sa.Column("message_type", sa.String(length=40), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("related_evidence_item_id", sa.String(length=36), nullable=True),
        sa.Column("is_read", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["case_id"], ["cases.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["recipient_user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["related_evidence_item_id"], ["evidence_items.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["sender_user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_messages_case_id"), "messages", ["case_id"], unique=False)
    op.create_index(op.f("ix_messages_sender_user_id"), "messages", ["sender_user_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_messages_sender_user_id"), table_name="messages")
    op.drop_index(op.f("ix_messages_case_id"), table_name="messages")
    op.drop_table("messages")

    op.drop_index(op.f("ix_extracted_entities_entity_type"), table_name="extracted_entities")
    op.drop_index(op.f("ix_extracted_entities_document_id"), table_name="extracted_entities")
    op.drop_index(op.f("ix_extracted_entities_case_id"), table_name="extracted_entities")
    op.drop_table("extracted_entities")

    op.drop_index(op.f("ix_evidence_items_status"), table_name="evidence_items")
    op.drop_index(op.f("ix_evidence_items_case_id"), table_name="evidence_items")
    op.drop_table("evidence_items")

    op.drop_table("document_metadata")

    op.drop_index(op.f("ix_consultation_requests_status"), table_name="consultation_requests")
    op.drop_index(op.f("ix_consultation_requests_lawyer_user_id"), table_name="consultation_requests")
    op.drop_index(op.f("ix_consultation_requests_client_user_id"), table_name="consultation_requests")
    op.drop_index(op.f("ix_consultation_requests_case_id"), table_name="consultation_requests")
    op.drop_table("consultation_requests")

    op.drop_index(op.f("ix_case_timeline_events_case_id"), table_name="case_timeline_events")
    op.drop_table("case_timeline_events")

    op.drop_index(op.f("ix_case_facts_source_type"), table_name="case_facts")
    op.drop_index(op.f("ix_case_facts_case_id"), table_name="case_facts")
    op.drop_table("case_facts")

    op.drop_index(op.f("ix_access_permissions_is_active"), table_name="access_permissions")
    op.drop_index(op.f("ix_access_permissions_grantee_user_id"), table_name="access_permissions")
    op.drop_index(op.f("ix_access_permissions_granted_by_user_id"), table_name="access_permissions")
    op.drop_index(op.f("ix_access_permissions_document_id"), table_name="access_permissions")
    op.drop_index(op.f("ix_access_permissions_consent_record_id"), table_name="access_permissions")
    op.drop_index(op.f("ix_access_permissions_case_id"), table_name="access_permissions")
    op.drop_index("ix_access_perm_lookup", table_name="access_permissions")
    op.drop_table("access_permissions")

    op.drop_index(op.f("ix_tasks_status"), table_name="tasks")
    op.drop_index(op.f("ix_tasks_case_id"), table_name="tasks")
    op.drop_index(op.f("ix_tasks_assigned_to_user_id"), table_name="tasks")
    op.drop_table("tasks")

    op.drop_index(op.f("ix_research_references_case_id"), table_name="research_references")
    op.drop_table("research_references")

    op.drop_index(op.f("ix_legal_document_chunks_legal_source_id"), table_name="legal_document_chunks")
    op.drop_index(op.f("ix_legal_document_chunks_legal_provision_id"), table_name="legal_document_chunks")
    op.drop_table("legal_document_chunks")

    op.drop_index(op.f("ix_lawyer_verifications_lawyer_profile_id"), table_name="lawyer_verifications")
    op.drop_table("lawyer_verifications")

    op.drop_index(op.f("ix_documents_owner_user_id"), table_name="documents")
    op.drop_index(op.f("ix_documents_category"), table_name="documents")
    op.drop_index(op.f("ix_documents_case_id"), table_name="documents")
    op.drop_table("documents")

    op.drop_index(op.f("ix_consent_records_is_active"), table_name="consent_records")
    op.drop_index(op.f("ix_consent_records_client_user_id"), table_name="consent_records")
    op.drop_index(op.f("ix_consent_records_case_id"), table_name="consent_records")
    op.drop_table("consent_records")

    op.drop_index(op.f("ix_case_participants_case_id"), table_name="case_participants")
    op.drop_table("case_participants")

    op.drop_index(op.f("ix_appointments_lawyer_user_id"), table_name="appointments")
    op.drop_index(op.f("ix_appointments_client_user_id"), table_name="appointments")
    op.drop_index(op.f("ix_appointments_case_id"), table_name="appointments")
    op.drop_table("appointments")

    op.drop_index(op.f("ix_notifications_user_id"), table_name="notifications")
    op.drop_table("notifications")

    op.drop_index(op.f("ix_legal_provisions_section_or_citation"), table_name="legal_provisions")
    op.drop_index(op.f("ix_legal_provisions_legal_source_id"), table_name="legal_provisions")
    op.drop_index(op.f("ix_legal_provisions_domain_category"), table_name="legal_provisions")
    op.drop_table("legal_provisions")

    op.drop_index(op.f("ix_lawyer_profiles_verification_status"), table_name="lawyer_profiles")
    op.drop_index(op.f("ix_lawyer_profiles_bar_council_number"), table_name="lawyer_profiles")
    op.drop_table("lawyer_profiles")

    op.drop_table("client_profiles")

    op.drop_index(op.f("ix_cases_status"), table_name="cases")
    op.drop_index(op.f("ix_cases_domain_category"), table_name="cases")
    op.drop_index(op.f("ix_cases_client_user_id"), table_name="cases")
    op.drop_index(op.f("ix_cases_case_number"), table_name="cases")
    op.drop_index(op.f("ix_cases_assigned_lawyer_user_id"), table_name="cases")
    op.drop_table("cases")

    op.drop_index(op.f("ix_users_role"), table_name="users")
    op.drop_index(op.f("ix_users_email"), table_name="users")
    op.drop_table("users")

    op.drop_index(op.f("ix_legal_sources_source_type"), table_name="legal_sources")
    op.drop_index(op.f("ix_legal_sources_source_code"), table_name="legal_sources")
    op.drop_table("legal_sources")

    op.drop_index(op.f("ix_audit_logs_case_id"), table_name="audit_logs")
    op.drop_index(op.f("ix_audit_logs_actor_user_id"), table_name="audit_logs")
    op.drop_index(op.f("ix_audit_logs_action"), table_name="audit_logs")
    op.drop_table("audit_logs")
