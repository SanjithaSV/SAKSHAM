from datetime import datetime, timezone
from typing import Optional
import uuid

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    Index,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def new_uuid() -> str:
    return str(uuid.uuid4())


# ==============================================================================
# 1. IDENTITY, PROFILES & VERIFICATION
# ==============================================================================

class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(200), nullable=False)
    phone: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)
    role: Mapped[str] = mapped_column(String(30), index=True, nullable=False)  # CLIENT | LAWYER | ADMIN
    preferred_language: Mapped[str] = mapped_column(String(10), default="en")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    client_profile: Mapped[Optional["ClientProfile"]] = relationship(
        "ClientProfile", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    lawyer_profile: Mapped[Optional["LawyerProfile"]] = relationship(
        "LawyerProfile", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )


class ClientProfile(Base):
    __tablename__ = "client_profiles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    state: Mapped[str] = mapped_column(String(80), default="Karnataka")
    district: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    taluk_or_city: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    age_group: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    marital_status: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    preferred_contact_mode: Mapped[str] = mapped_column(String(40), default="IN_APP")
    legal_aid_interest: Mapped[bool] = mapped_column(Boolean, default=True)
    safety_quick_exit_enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    onboarding_completed: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user: Mapped["User"] = relationship("User", back_populates="client_profile")


class LawyerProfile(Base):
    __tablename__ = "lawyer_profiles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    bar_council_number: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    state_bar_council: Mapped[str] = mapped_column(String(120), default="Karnataka State Bar Council")
    enrollment_year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    years_experience: Mapped[int] = mapped_column(Integer, default=1)
    practice_districts: Mapped[list] = mapped_column(JSON, default=list)
    practice_courts: Mapped[list] = mapped_column(JSON, default=list)
    specialisations: Mapped[list] = mapped_column(JSON, default=list)
    languages: Mapped[list] = mapped_column(JSON, default=list)
    office_city: Mapped[str] = mapped_column(String(100), default="Bengaluru")
    bio: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    consultation_mode: Mapped[str] = mapped_column(String(80), default="In-Person & Video")
    fee_structure_note: Mapped[str] = mapped_column(String(200), default="Sliding scale / Legal Aid referrals accepted")
    accepts_legal_aid_referrals: Mapped[bool] = mapped_column(Boolean, default=True)
    # REGISTERED | PENDING_VERIFICATION | VERIFIED | REJECTED
    verification_status: Mapped[str] = mapped_column(String(40), default="PENDING_VERIFICATION", index=True)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user: Mapped["User"] = relationship("User", back_populates="lawyer_profile")
    verifications: Mapped[list["LawyerVerification"]] = relationship(
        "LawyerVerification", back_populates="lawyer_profile", cascade="all, delete-orphan"
    )


class LawyerVerification(Base):
    __tablename__ = "lawyer_verifications"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    lawyer_profile_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("lawyer_profiles.id", ondelete="CASCADE"), index=True
    )
    submitted_bar_number: Mapped[str] = mapped_column(String(100), nullable=False)
    supporting_reference: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    status: Mapped[str] = mapped_column(String(40), default="PENDING_VERIFICATION")
    verification_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    reviewed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    lawyer_profile: Mapped["LawyerProfile"] = relationship("LawyerProfile", back_populates="verifications")


# ==============================================================================
# 2. CASES, PARTICIPANTS, CONSULTATIONS & FACTS
# ==============================================================================

class Case(Base):
    __tablename__ = "cases"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    case_number: Mapped[str] = mapped_column(String(40), unique=True, index=True, nullable=False)
    client_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), index=True, nullable=False)
    assigned_lawyer_user_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("users.id"), index=True, nullable=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    domain_category: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    state_jurisdiction: Mapped[str] = mapped_column(String(80), default="Karnataka")
    district: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    personal_law_context: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    property_type_context: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    # INTAKE_IN_PROGRESS | OPEN | CONSULTATION_PENDING | ACTIVE_LAWYER_ASSIGNED | AWAITING_DOCUMENTS | CLOSED
    status: Mapped[str] = mapped_column(String(50), default="OPEN", index=True)
    urgency: Mapped[str] = mapped_column(String(40), default="STANDARD")
    intake_conversation_json: Mapped[list] = mapped_column(JSON, default=list)
    missing_info_items_json: Mapped[list] = mapped_column(JSON, default=list)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    participants: Mapped[list["CaseParticipant"]] = relationship(
        "CaseParticipant", back_populates="case", cascade="all, delete-orphan"
    )
    facts: Mapped[list["CaseFact"]] = relationship(
        "CaseFact", back_populates="case", cascade="all, delete-orphan"
    )
    timeline_events: Mapped[list["CaseTimelineEvent"]] = relationship(
        "CaseTimelineEvent", back_populates="case", cascade="all, delete-orphan"
    )
    documents: Mapped[list["Document"]] = relationship("Document", back_populates="case")
    evidence_items: Mapped[list["EvidenceItem"]] = relationship(
        "EvidenceItem", back_populates="case", cascade="all, delete-orphan"
    )
    research_references: Mapped[list["ResearchReference"]] = relationship(
        "ResearchReference", back_populates="case", cascade="all, delete-orphan"
    )


class CaseParticipant(Base):
    __tablename__ = "case_participants"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    case_id: Mapped[str] = mapped_column(String(36), ForeignKey("cases.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("users.id"), nullable=True)
    participant_name: Mapped[str] = mapped_column(String(200), nullable=False)
    # CLIENT | ASSIGNED_LAWYER | CO_HEIR | OPPOSING_PARTY | FAMILY_MEMBER | LEGAL_AID_COUNSEL
    role_in_case: Mapped[str] = mapped_column(String(50), nullable=False)
    relationship_note: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    access_enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    case: Mapped["Case"] = relationship("Case", back_populates="participants")


class ConsultationRequest(Base):
    __tablename__ = "consultation_requests"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    case_id: Mapped[str] = mapped_column(String(36), ForeignKey("cases.id", ondelete="CASCADE"), index=True)
    client_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), index=True)
    lawyer_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), index=True)
    # PENDING | ACCEPTED | DECLINED | REVOKED
    status: Mapped[str] = mapped_column(String(40), default="PENDING", index=True)
    client_message: Mapped[str] = mapped_column(Text, nullable=False)
    lawyer_response_note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    preferred_mode: Mapped[str] = mapped_column(String(40), default="VIDEO")
    shared_document_ids: Mapped[list] = mapped_column(JSON, default=list)
    consent_record_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("consent_records.id"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    responded_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)


class CaseFact(Base):
    __tablename__ = "case_facts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    case_id: Mapped[str] = mapped_column(String(36), ForeignKey("cases.id", ondelete="CASCADE"), index=True)
    # USER_STATED | DOCUMENT_EXTRACTED | UNESTABLISHED | PRELIMINARY_AI_INTERPRETATION | LAWYER_NOTE
    source_type: Mapped[str] = mapped_column(String(50), index=True, nullable=False)
    fact_category: Mapped[str] = mapped_column(String(80), default="General")
    fact_label: Mapped[str] = mapped_column(String(160), nullable=False)
    fact_value: Mapped[str] = mapped_column(Text, nullable=False)
    verification_note: Mapped[str] = mapped_column(
        String(220), default="Provided during intake — not yet verified against official records"
    )
    source_document_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("documents.id", ondelete="SET NULL"), nullable=True
    )
    verified_by_lawyer: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    case: Mapped["Case"] = relationship("Case", back_populates="facts")


class CaseTimelineEvent(Base):
    __tablename__ = "case_timeline_events"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    case_id: Mapped[str] = mapped_column(String(36), ForeignKey("cases.id", ondelete="CASCADE"), index=True)
    event_date_display: Mapped[str] = mapped_column(String(60), nullable=False)
    title: Mapped[str] = mapped_column(String(220), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    # USER_STATED | DOCUMENT_EXTRACTED | WORKFLOW_EVENT | LAWYER_NOTE
    source_type: Mapped[str] = mapped_column(String(40), default="WORKFLOW_EVENT")
    source_document_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("documents.id", ondelete="SET NULL"), nullable=True
    )
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    case: Mapped["Case"] = relationship("Case", back_populates="timeline_events")


# ==============================================================================
# 3. DOCUMENTS, METADATA, EXTRACTED ENTITIES & EVIDENCE
# ==============================================================================

class Document(Base):
    __tablename__ = "documents"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    owner_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), index=True, nullable=False)
    case_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("cases.id", ondelete="SET NULL"), index=True, nullable=True
    )
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    storage_key: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    mime_type: Mapped[str] = mapped_column(String(120), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    sha256_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    # PROPERTY_DOCUMENT | SALE_DEED | WILL | DEATH_CERTIFICATE | IDENTITY_FAMILY |
    # FINANCIAL_RECORD | LEGAL_NOTICE | COURT_DOCUMENT | OTHER_EVIDENCE
    category: Mapped[str] = mapped_column(String(60), index=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    # UPLOADED | PROCESSING | PROCESSED | OCR_REQUIRED | FAILED
    processing_status: Mapped[str] = mapped_column(String(40), default="UPLOADED")
    extracted_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    extraction_notice: Mapped[str] = mapped_column(
        String(255),
        default="Automated text extraction only — does not constitute legal verification of authenticity.",
    )
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    case: Mapped[Optional["Case"]] = relationship("Case", back_populates="documents")
    doc_metadata: Mapped[Optional["DocumentMetadata"]] = relationship(
        "DocumentMetadata", back_populates="document", uselist=False, cascade="all, delete-orphan"
    )
    extracted_entities: Mapped[list["ExtractedEntity"]] = relationship(
        "ExtractedEntity", back_populates="document", cascade="all, delete-orphan"
    )


class DocumentMetadata(Base):
    __tablename__ = "document_metadata"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    document_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("documents.id", ondelete="CASCADE"), unique=True
    )
    page_count: Mapped[int] = mapped_column(Integer, default=1)
    detected_language: Mapped[str] = mapped_column(String(30), default="en")
    inferred_document_type: Mapped[str] = mapped_column(String(80), default="Unclassified")
    classification_confidence: Mapped[float] = mapped_column(Float, default=0.0)
    detected_dates_json: Mapped[list] = mapped_column(JSON, default=list)
    detected_references_json: Mapped[list] = mapped_column(JSON, default=list)
    detected_parties_json: Mapped[list] = mapped_column(JSON, default=list)
    extraction_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_legally_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    document: Mapped["Document"] = relationship("Document", back_populates="doc_metadata")


class ExtractedEntity(Base):
    __tablename__ = "extracted_entities"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    document_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("documents.id", ondelete="CASCADE"), index=True
    )
    case_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("cases.id", ondelete="SET NULL"), index=True, nullable=True
    )
    # PERSON | DATE | PROPERTY_SURVEY_REF | REGISTRATION_NUMBER | STATUTE_REF | MONETARY_AMOUNT | LOCATION
    entity_type: Mapped[str] = mapped_column(String(50), index=True, nullable=False)
    entity_value: Mapped[str] = mapped_column(String(255), nullable=False)
    context_excerpt: Mapped[Optional[str]] = mapped_column(String(400), nullable=True)
    extractor_engine: Mapped[str] = mapped_column(String(60), default="saksham-heuristic-nlp")
    # EXTRACTED_UNVERIFIED | CLIENT_CONFIRMED | LAWYER_VERIFIED
    verification_status: Mapped[str] = mapped_column(String(40), default="EXTRACTED_UNVERIFIED")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    document: Mapped["Document"] = relationship("Document", back_populates="extracted_entities")


class EvidenceItem(Base):
    __tablename__ = "evidence_items"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    case_id: Mapped[str] = mapped_column(String(36), ForeignKey("cases.id", ondelete="CASCADE"), index=True)
    document_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("documents.id", ondelete="SET NULL"), nullable=True
    )
    title: Mapped[str] = mapped_column(String(220), nullable=False)
    evidence_category: Mapped[str] = mapped_column(String(80), nullable=False)
    relevance_explanation: Mapped[str] = mapped_column(Text, nullable=False)
    # PROVIDED | REQUESTED_FROM_CLIENT | UNDER_LAWYER_REVIEW | MISSING_IMPORTANT
    status: Mapped[str] = mapped_column(String(40), default="PROVIDED", index=True)
    requested_by_user_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("users.id"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    case: Mapped["Case"] = relationship("Case", back_populates="evidence_items")


# ==============================================================================
# 4. LEGAL KNOWLEDGE REPOSITORY & RAG
# ==============================================================================

class LegalSource(Base):
    __tablename__ = "legal_sources"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    source_code: Mapped[str] = mapped_column(String(80), unique=True, index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    # STATUTE | SUPREME_COURT_JUDGMENT | HIGH_COURT_JUDGMENT | LEGAL_AID_CHARTER | CANDIDATE_DATASET
    source_type: Mapped[str] = mapped_column(String(50), index=True, nullable=False)
    # PRIMARY_AUTHORITATIVE | OFFICIAL_INSTITUTIONAL | CURATED_REFERENCE_DEMO
    authority_tier: Mapped[str] = mapped_column(String(50), nullable=False)
    jurisdiction: Mapped[str] = mapped_column(String(100), default="India (Union / All-India)")
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    version_or_amendment_note: Mapped[str] = mapped_column(String(255), default="Current consolidated reference")
    official_reference_url: Mapped[Optional[str]] = mapped_column(String(400), nullable=True)
    provenance_and_license: Mapped[str] = mapped_column(String(300), nullable=False)
    is_authoritative: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    provisions: Mapped[list["LegalProvision"]] = relationship(
        "LegalProvision", back_populates="legal_source", cascade="all, delete-orphan"
    )


class LegalProvision(Base):
    __tablename__ = "legal_provisions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    legal_source_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("legal_sources.id", ondelete="CASCADE"), index=True
    )
    domain_category: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    section_or_citation: Mapped[str] = mapped_column(String(140), index=True, nullable=False)
    heading: Mapped[str] = mapped_column(String(255), nullable=False)
    plain_language_explanation: Mapped[str] = mapped_column(Text, nullable=False)
    legal_text_or_principle: Mapped[str] = mapped_column(Text, nullable=False)
    personal_law_applicability: Mapped[str] = mapped_column(String(220), nullable=False)
    karnataka_implementation_note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    practical_next_steps_json: Mapped[list] = mapped_column(JSON, default=list)
    faqs_json: Mapped[list] = mapped_column(JSON, default=list)
    caution_note: Mapped[str] = mapped_column(
        String(350),
        default="Application depends on exact family genealogy, nature of property ownership, personal law, and documentary proof.",
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    legal_source: Mapped["LegalSource"] = relationship("LegalSource", back_populates="provisions")
    chunks: Mapped[list["LegalDocumentChunk"]] = relationship(
        "LegalDocumentChunk", back_populates="legal_provision", cascade="all, delete-orphan"
    )


class LegalDocumentChunk(Base):
    __tablename__ = "legal_document_chunks"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    legal_source_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("legal_sources.id", ondelete="CASCADE"), index=True
    )
    legal_provision_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("legal_provisions.id", ondelete="CASCADE"), index=True, nullable=True
    )
    chunk_index: Mapped[int] = mapped_column(Integer, default=0)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    search_keywords: Mapped[str] = mapped_column(Text, default="")
    # Portable vector storage (JSON float array; indexed via pgvector Vector column in PostgreSQL migration)
    embedding_vector: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    metadata_json: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    legal_provision: Mapped[Optional["LegalProvision"]] = relationship("LegalProvision", back_populates="chunks")


class ResearchReference(Base):
    __tablename__ = "research_references"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    case_id: Mapped[str] = mapped_column(String(36), ForeignKey("cases.id", ondelete="CASCADE"), index=True)
    added_by_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"))
    legal_provision_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("legal_provisions.id", ondelete="SET NULL"), nullable=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    citation: Mapped[str] = mapped_column(String(160), nullable=False)
    lawyer_analysis_note: Mapped[str] = mapped_column(Text, nullable=False)
    is_ai_suggested: Mapped[bool] = mapped_column(Boolean, default=False)
    verified_by_lawyer: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    case: Mapped["Case"] = relationship("Case", back_populates="research_references")


# ==============================================================================
# 5. COMMUNICATION, APPOINTMENTS, TASKS & NOTIFICATIONS
# ==============================================================================

class Message(Base):
    __tablename__ = "messages"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    case_id: Mapped[str] = mapped_column(String(36), ForeignKey("cases.id", ondelete="CASCADE"), index=True)
    sender_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), index=True)
    recipient_user_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("users.id"), nullable=True)
    # MESSAGE | DOCUMENT_REQUEST | INFO_REQUEST | SYSTEM_UPDATE
    message_type: Mapped[str] = mapped_column(String(40), default="MESSAGE")
    content: Mapped[str] = mapped_column(Text, nullable=False)
    related_evidence_item_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("evidence_items.id", ondelete="SET NULL"), nullable=True
    )
    is_read: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Appointment(Base):
    __tablename__ = "appointments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    case_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("cases.id", ondelete="SET NULL"), index=True, nullable=True
    )
    client_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), index=True)
    lawyer_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), index=True)
    title: Mapped[str] = mapped_column(String(220), nullable=False)
    scheduled_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, default=30)
    mode: Mapped[str] = mapped_column(String(40), default="VIDEO")  # VIDEO | IN_PERSON | PHONE
    location_or_link: Mapped[str] = mapped_column(String(255), default="SAKSHAM Secure Consultation Room")
    status: Mapped[str] = mapped_column(String(40), default="SCHEDULED")
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    case_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("cases.id", ondelete="CASCADE"), index=True, nullable=True
    )
    assigned_to_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), index=True)
    created_by_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"))
    title: Mapped[str] = mapped_column(String(220), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    # DOCUMENT_REQUEST | EVIDENCE_REVIEW | LEGAL_RESEARCH | DRAFTING | FILING_DEADLINE
    task_type: Mapped[str] = mapped_column(String(50), default="EVIDENCE_REVIEW")
    priority: Mapped[str] = mapped_column(String(30), default="MEDIUM")
    status: Mapped[str] = mapped_column(String(30), default="PENDING", index=True)
    due_date_display: Mapped[Optional[str]] = mapped_column(String(60), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)


class Notification(Base):
    __tablename__ = "notifications"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    body: Mapped[str] = mapped_column(String(500), nullable=False)
    notification_type: Mapped[str] = mapped_column(String(50), default="CASE_UPDATE")
    related_case_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    is_read: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


# ==============================================================================
# 6. CONSENT, GRANULAR ACCESS PERMISSIONS & PRIVACY-SAFE AUDIT LOGS
# ==============================================================================

class ConsentRecord(Base):
    __tablename__ = "consent_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    client_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), index=True, nullable=False)
    grantee_user_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("users.id"), nullable=True)
    case_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("cases.id", ondelete="CASCADE"), index=True, nullable=True
    )
    # CASE_ACCESS | SELECTED_DOCUMENT_ACCESS | CONSULTATION_REQUEST | DATA_PROCESSING
    consent_scope: Mapped[str] = mapped_column(String(60), nullable=False)
    purpose_statement: Mapped[str] = mapped_column(Text, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
    granted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    revoked_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)


class AccessPermission(Base):
    __tablename__ = "access_permissions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    case_id: Mapped[str] = mapped_column(String(36), ForeignKey("cases.id", ondelete="CASCADE"), index=True)
    document_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("documents.id", ondelete="CASCADE"), index=True, nullable=True
    )
    granted_by_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), index=True)
    grantee_user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), index=True)
    consent_record_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("consent_records.id", ondelete="CASCADE"), index=True
    )
    # CASE_SUMMARY | CASE_COLLABORATE | DOCUMENT_READ
    permission_type: Mapped[str] = mapped_column(String(50), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
    granted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    revoked_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        Index("ix_access_perm_lookup", "case_id", "grantee_user_id", "is_active"),
    )


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    actor_user_id: Mapped[Optional[str]] = mapped_column(String(36), index=True, nullable=True)
    actor_role: Mapped[str] = mapped_column(String(30), default="ANONYMOUS")
    action: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    resource_type: Mapped[str] = mapped_column(String(60), nullable=False)
    resource_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    case_id: Mapped[Optional[str]] = mapped_column(String(36), index=True, nullable=True)
    outcome: Mapped[str] = mapped_column(String(30), default="SUCCESS")
    # Safe metadata only: IDs, counts, permission scopes — never raw personal narratives or document contents
    safe_metadata_json: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
