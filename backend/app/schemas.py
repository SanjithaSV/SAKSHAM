from typing import Any, Dict, List, Optional
from pydantic import BaseModel, EmailStr, Field


class ClientRegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=200)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    phone: Optional[str] = None
    preferred_language: str = "en"
    district: Optional[str] = "Bengaluru Urban"
    taluk_or_city: Optional[str] = None


class LawyerRegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=200)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    phone: Optional[str] = None
    bar_council_number: str = Field(..., min_length=4, max_length=100)
    state_bar_council: str = "Karnataka State Bar Council"
    enrollment_year: Optional[int] = 2018
    years_experience: int = Field(default=5, ge=0, le=70)
    office_city: str = "Bengaluru"
    practice_districts: List[str] = Field(default_factory=lambda: ["Bengaluru Urban"])
    practice_courts: List[str] = Field(default_factory=lambda: ["City Civil Court", "Family Court"])
    specialisations: List[str] = Field(default_factory=lambda: ["inheritance_succession"])
    languages: List[str] = Field(default_factory=lambda: ["English", "Kannada"])
    bio: Optional[str] = None
    accepts_legal_aid_referrals: bool = True


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class PasswordRecoveryRequest(BaseModel):
    email: EmailStr


class ClientProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    preferred_language: Optional[str] = None
    district: Optional[str] = None
    taluk_or_city: Optional[str] = None
    marital_status: Optional[str] = None
    preferred_contact_mode: Optional[str] = None
    legal_aid_interest: Optional[bool] = None
    safety_quick_exit_enabled: Optional[bool] = None


class LawyerProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    office_city: Optional[str] = None
    years_experience: Optional[int] = None
    practice_districts: Optional[List[str]] = None
    practice_courts: Optional[List[str]] = None
    specialisations: Optional[List[str]] = None
    languages: Optional[List[str]] = None
    bio: Optional[str] = None
    consultation_mode: Optional[str] = None
    fee_structure_note: Optional[str] = None
    accepts_legal_aid_referrals: Optional[bool] = None


class GuidedIntakeEvaluateRequest(BaseModel):
    initial_narrative: str = Field(..., min_length=5, max_length=4000)
    selected_category: Optional[str] = None
    answers: Dict[str, str] = Field(default_factory=dict)
    attached_document_ids: List[str] = Field(default_factory=list)


class RAGQueryRequest(BaseModel):
    query: str = Field(..., min_length=3, max_length=2000)
    domain_category: Optional[str] = None
    audience: str = "CLIENT"  # CLIENT | LAWYER


class CreateCaseFromIntakeRequest(BaseModel):
    title: str = Field(..., min_length=3, max_length=250)
    domain_category: str
    summary: str = Field(..., min_length=10, max_length=5000)
    district: Optional[str] = "Bengaluru Urban"
    personal_law_context: Optional[str] = None
    property_type_context: Optional[str] = None
    urgency: str = "STANDARD"
    answers: Dict[str, str] = Field(default_factory=dict)
    intake_conversation: List[Dict[str, Any]] = Field(default_factory=list)
    document_ids: List[str] = Field(default_factory=list)


class AddCaseFactRequest(BaseModel):
    source_type: str = "LAWYER_NOTE"
    fact_category: str = "Legal Analysis"
    fact_label: str
    fact_value: str


class AddTimelineEventRequest(BaseModel):
    event_date_display: str
    title: str
    description: str


class AddResearchReferenceRequest(BaseModel):
    legal_provision_id: Optional[str] = None
    title: str
    citation: str
    lawyer_analysis_note: str
    is_ai_suggested: bool = False


class RequestClientDocumentOrInfoRequest(BaseModel):
    request_type: str = "DOCUMENT_REQUEST"  # DOCUMENT_REQUEST | INFO_REQUEST
    title: str = Field(..., min_length=3, max_length=220)
    evidence_category: str = "PROPERTY_DOCUMENT"
    explanation_for_client: str = Field(..., min_length=5, max_length=2000)
    due_date_display: Optional[str] = "Within 7 days"


class SendMessageRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=4000)
    message_type: str = "MESSAGE"


class CreateTaskRequest(BaseModel):
    case_id: Optional[str] = None
    title: str = Field(..., min_length=3, max_length=220)
    description: Optional[str] = None
    task_type: str = "EVIDENCE_REVIEW"
    priority: str = "MEDIUM"
    due_date_display: Optional[str] = None


class CreateAppointmentRequest(BaseModel):
    case_id: Optional[str] = None
    client_user_id: str
    title: str
    scheduled_iso: str
    duration_minutes: int = 30
    mode: str = "VIDEO"
    location_or_link: str = "SAKSHAM Secure Video Room"
    notes: Optional[str] = None


class ConsultationCreateRequest(BaseModel):
    case_id: str
    lawyer_user_id: str
    client_message: str = Field(..., min_length=5, max_length=3000)
    preferred_mode: str = "VIDEO"
    shared_document_ids: List[str] = Field(default_factory=list)
    explicit_consent_confirmed: bool


class ConsultationRespondRequest(BaseModel):
    decision: str  # ACCEPTED | DECLINED
    response_note: str = Field(..., min_length=3, max_length=2000)


class DocumentPermissionToggleRequest(BaseModel):
    case_id: str
    lawyer_user_id: str
    document_id: str
    grant_access: bool


class RevokeCaseLawyerAccessRequest(BaseModel):
    lawyer_user_id: str
    reason: Optional[str] = "Client revoked case access"


class DraftingGenerateRequest(BaseModel):
    draft_type: str = "PARTITION_LEGAL_NOTICE"
    case_id: Optional[str] = None
    custom_instructions: Optional[str] = None
