from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    AccessPermission,
    Case,
    CaseParticipant,
    CaseTimelineEvent,
    ConsentRecord,
    ConsultationRequest,
    Document,
    LawyerProfile,
    Notification,
    User,
)
from app.schemas import (
    ConsultationCreateRequest,
    ConsultationRespondRequest,
    DocumentPermissionToggleRequest,
    RevokeCaseLawyerAccessRequest,
)
from app.security import get_current_user, record_audit_event, require_role

router = APIRouter(prefix="/lawyers", tags=["Lawyer Directory, Consultations & Granular Consent"])


def serialize_lawyer_card(user: User, lp: LawyerProfile) -> dict:
    return {
        "user_id": user.id,
        "lawyer_profile_id": lp.id,
        "full_name": user.full_name,
        "office_city": lp.office_city,
        "bar_council_number": lp.bar_council_number,
        "state_bar_council": lp.state_bar_council,
        "enrollment_year": lp.enrollment_year,
        "years_experience": lp.years_experience,
        "practice_districts": lp.practice_districts or [],
        "practice_courts": lp.practice_courts or [],
        "specialisations": lp.specialisations or [],
        "languages": lp.languages or [],
        "bio": lp.bio,
        "consultation_mode": lp.consultation_mode,
        "fee_structure_note": lp.fee_structure_note,
        "accepts_legal_aid_referrals": lp.accepts_legal_aid_referrals,
        "verification_status": lp.verification_status,
        "is_demo": lp.is_demo or user.is_demo,
        "demo_disclaimer": (
            "DEMONSTRATION PROFILE — Clearly labelled sample profile for platform evaluation (not a real practising advocate)."
            if (lp.is_demo or user.is_demo)
            else None
        ),
    }


@router.get("/directory")
def list_lawyers(
    q: Optional[str] = None,
    district: Optional[str] = None,
    specialisation: Optional[str] = None,
    verification_status: Optional[str] = None,
    legal_aid_only: bool = False,
    db: Session = Depends(get_db),
):
    rows = (
        db.query(User, LawyerProfile)
        .join(LawyerProfile, LawyerProfile.user_id == User.id)
        .filter(User.is_active.is_(True))
        .all()
    )
    cards = [serialize_lawyer_card(u, lp) for u, lp in rows]

    if verification_status:
        cards = [c for c in cards if c["verification_status"] == verification_status]
    if legal_aid_only:
        cards = [c for c in cards if c["accepts_legal_aid_referrals"]]
    if district:
        dl = district.lower()
        cards = [
            c
            for c in cards
            if dl in c["office_city"].lower()
            or any(dl in d.lower() for d in c["practice_districts"])
        ]
    if specialisation:
        cards = [c for c in cards if specialisation in c["specialisations"]]
    if q and q.strip():
        needle = q.strip().lower()
        cards = [
            c
            for c in cards
            if needle in c["full_name"].lower()
            or needle in (c["bio"] or "").lower()
            or needle in c["office_city"].lower()
            or any(needle in s.lower() for s in c["specialisations"])
            or any(needle in lang.lower() for lang in c["languages"])
        ]

    return {
        "directory_notice": (
            "SAKSHAM distinguishes Verified, Pending-Verification, and Registered lawyer profiles. "
            "Seeded demonstration profiles are explicitly badged [DEMO PROFILE] and never fabricate real credentials."
        ),
        "lawyers": cards,
    }


@router.post("/consultations", status_code=status.HTTP_201_CREATED)
def request_consultation(
    payload: ConsultationCreateRequest,
    client: User = Depends(require_role("CLIENT")),
    db: Session = Depends(get_db),
):
    if not payload.explicit_consent_confirmed:
        raise HTTPException(
            status_code=400,
            detail="Explicit client consent is required before sharing any case details or documents with a lawyer.",
        )

    case = db.query(Case).filter(Case.id == payload.case_id, Case.client_user_id == client.id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found in your account.")

    lawyer = db.query(User).filter(User.id == payload.lawyer_user_id, User.role == "LAWYER").first()
    if not lawyer:
        raise HTTPException(status_code=404, detail="Selected lawyer profile not found.")

    # Validate selected documents belong strictly to this client
    valid_docs = []
    if payload.shared_document_ids:
        valid_docs = (
            db.query(Document)
            .filter(Document.owner_user_id == client.id, Document.id.in_(payload.shared_document_ids))
            .all()
        )
    valid_doc_ids = [d.id for d in valid_docs]

    consent = ConsentRecord(
        client_user_id=client.id,
        grantee_user_id=lawyer.id,
        case_id=case.id,
        consent_scope="CONSULTATION_AND_SELECTED_DOCUMENTS",
        purpose_statement=(
            f"Client authorised {lawyer.full_name} to view Case {case.case_number} summary and "
            f"{len(valid_doc_ids)} explicitly selected document(s). Revocable at any time."
        ),
        is_active=True,
    )
    db.add(consent)
    db.flush()

    # Grant CASE_SUMMARY access immediately so lawyer can review the consultation request
    db.add(
        AccessPermission(
            case_id=case.id,
            document_id=None,
            granted_by_user_id=client.id,
            grantee_user_id=lawyer.id,
            consent_record_id=consent.id,
            permission_type="CASE_SUMMARY",
            is_active=True,
        )
    )
    # Grant DOCUMENT_READ ONLY for the client's explicitly selected documents!
    for did in valid_doc_ids:
        db.add(
            AccessPermission(
                case_id=case.id,
                document_id=did,
                granted_by_user_id=client.id,
                grantee_user_id=lawyer.id,
                consent_record_id=consent.id,
                permission_type="DOCUMENT_READ",
                is_active=True,
            )
        )

    req = ConsultationRequest(
        case_id=case.id,
        client_user_id=client.id,
        lawyer_user_id=lawyer.id,
        status="PENDING",
        client_message=payload.client_message.strip(),
        preferred_mode=payload.preferred_mode,
        shared_document_ids=valid_doc_ids,
        consent_record_id=consent.id,
    )
    db.add(req)

    if case.status == "OPEN":
        case.status = "CONSULTATION_PENDING"

    db.add(
        CaseTimelineEvent(
            case_id=case.id,
            event_date_display="Today",
            title=f"Consultation Requested with {lawyer.full_name}",
            description=f"Shared case summary and {len(valid_doc_ids)} selected document(s) under revocable consent.",
            source_type="WORKFLOW_EVENT",
            sort_order=60,
        )
    )
    db.add(
        Notification(
            user_id=lawyer.id,
            title=f"New Consultation Request ({case.case_number})",
            body=f"{client.full_name} requested legal consultation on '{case.title}'.",
            notification_type="CONSULTATION_REQUEST",
            related_case_id=case.id,
        )
    )

    record_audit_event(
        db,
        actor=client,
        action="CONSULTATION_REQUESTED_WITH_CONSENT",
        resource_type="ConsultationRequest",
        resource_id=req.id,
        case_id=case.id,
        safe_metadata={"lawyer_user_id": lawyer.id, "shared_document_count": len(valid_doc_ids)},
    )
    db.commit()
    db.refresh(req)
    return {
        "id": req.id,
        "status": req.status,
        "case_id": case.id,
        "lawyer_name": lawyer.full_name,
        "shared_document_count": len(valid_doc_ids),
        "consent_record_id": consent.id,
    }


@router.get("/consultations")
def list_consultations(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if user.role == "CLIENT":
        reqs = (
            db.query(ConsultationRequest)
            .filter(ConsultationRequest.client_user_id == user.id)
            .order_by(ConsultationRequest.created_at.desc())
            .all()
        )
    elif user.role == "LAWYER":
        reqs = (
            db.query(ConsultationRequest)
            .filter(ConsultationRequest.lawyer_user_id == user.id)
            .order_by(ConsultationRequest.created_at.desc())
            .all()
        )
    else:
        reqs = db.query(ConsultationRequest).all()

    user_ids = {r.client_user_id for r in reqs} | {r.lawyer_user_id for r in reqs}
    names = {u.id: u.full_name for u in db.query(User).filter(User.id.in_(user_ids)).all()} if user_ids else {}
    case_ids = {r.case_id for r in reqs}
    cases = {c.id: c for c in db.query(Case).filter(Case.id.in_(case_ids)).all()} if case_ids else {}

    out = []
    for r in reqs:
        c = cases.get(r.case_id)
        out.append(
            {
                "id": r.id,
                "case_id": r.case_id,
                "case_number": c.case_number if c else "",
                "case_title": c.title if c else "",
                "case_domain": c.domain_category if c else "",
                "case_district": c.district if c else "",
                "client_user_id": r.client_user_id,
                "client_name": names.get(r.client_user_id, "Client"),
                "lawyer_user_id": r.lawyer_user_id,
                "lawyer_name": names.get(r.lawyer_user_id, "Lawyer"),
                "status": r.status,
                "client_message": r.client_message,
                "lawyer_response_note": r.lawyer_response_note,
                "preferred_mode": r.preferred_mode,
                "shared_document_ids": r.shared_document_ids or [],
                "created_at": r.created_at.isoformat() if r.created_at else None,
                "responded_at": r.responded_at.isoformat() if r.responded_at else None,
            }
        )
    return {"consultations": out}


@router.post("/consultations/{request_id}/respond")
def respond_to_consultation(
    request_id: str,
    payload: ConsultationRespondRequest,
    lawyer: User = Depends(require_role("LAWYER")),
    db: Session = Depends(get_db),
):
    req = (
        db.query(ConsultationRequest)
        .filter(ConsultationRequest.id == request_id, ConsultationRequest.lawyer_user_id == lawyer.id)
        .first()
    )
    if not req:
        raise HTTPException(status_code=404, detail="Consultation request not found.")

    decision = payload.decision.upper()
    if decision not in ("ACCEPTED", "DECLINED"):
        raise HTTPException(status_code=400, detail="Decision must be ACCEPTED or DECLINED.")

    case = db.query(Case).filter(Case.id == req.case_id).first()
    req.status = decision
    req.lawyer_response_note = payload.response_note.strip()
    req.responded_at = datetime.now(timezone.utc)

    if decision == "ACCEPTED" and case:
        case.assigned_lawyer_user_id = lawyer.id
        case.status = "ACTIVE_LAWYER_ASSIGNED"
        # Upgrade CASE_SUMMARY permission to CASE_COLLABORATE (still NEVER auto-granting unshared documents!)
        case_perm = (
            db.query(AccessPermission)
            .filter(
                AccessPermission.case_id == case.id,
                AccessPermission.grantee_user_id == lawyer.id,
                AccessPermission.document_id.is_(None),
                AccessPermission.is_active.is_(True),
            )
            .first()
        )
        if case_perm:
            case_perm.permission_type = "CASE_COLLABORATE"

        existing_part = (
            db.query(CaseParticipant)
            .filter(CaseParticipant.case_id == case.id, CaseParticipant.user_id == lawyer.id)
            .first()
        )
        if not existing_part:
            db.add(
                CaseParticipant(
                    case_id=case.id,
                    user_id=lawyer.id,
                    participant_name=lawyer.full_name,
                    role_in_case="ASSIGNED_LAWYER",
                    relationship_note="Accepted Consultation Request",
                    access_enabled=True,
                )
            )
        db.add(
            CaseTimelineEvent(
                case_id=case.id,
                event_date_display="Today",
                title=f"Consultation Accepted by {lawyer.full_name}",
                description=req.lawyer_response_note,
                source_type="WORKFLOW_EVENT",
                sort_order=70,
            )
        )
    elif decision == "DECLINED" and case:
        # Immediately revoke temporary consultation review permissions upon decline!
        now = datetime.now(timezone.utc)
        for perm in (
            db.query(AccessPermission)
            .filter(AccessPermission.case_id == case.id, AccessPermission.grantee_user_id == lawyer.id, AccessPermission.is_active.is_(True))
            .all()
        ):
            perm.is_active = False
            perm.revoked_at = now
        if req.consent_record_id:
            consent = db.query(ConsentRecord).filter(ConsentRecord.id == req.consent_record_id).first()
            if consent:
                consent.is_active = False
                consent.revoked_at = now

    if case:
        db.add(
            Notification(
                user_id=req.client_user_id,
                title=f"Consultation Request {decision.title()} ({case.case_number})",
                body=f"{lawyer.full_name}: {req.lawyer_response_note[:160]}",
                notification_type="CONSULTATION_UPDATE",
                related_case_id=case.id,
            )
        )

    record_audit_event(
        db,
        actor=lawyer,
        action=f"CONSULTATION_{decision}",
        resource_type="ConsultationRequest",
        resource_id=req.id,
        case_id=req.case_id,
    )
    db.commit()
    return {"id": req.id, "status": req.status, "lawyer_response_note": req.lawyer_response_note}


@router.post("/permissions/document-toggle")
def toggle_lawyer_document_permission(
    payload: DocumentPermissionToggleRequest,
    client: User = Depends(require_role("CLIENT")),
    db: Session = Depends(get_db),
):
    """Allows a client to selectively grant or revoke a specific lawyer's read access to a single document."""
    case = db.query(Case).filter(Case.id == payload.case_id, Case.client_user_id == client.id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found.")
    doc = db.query(Document).filter(Document.id == payload.document_id, Document.owner_user_id == client.id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found in your vault.")

    existing = (
        db.query(AccessPermission)
        .filter(
            AccessPermission.document_id == doc.id,
            AccessPermission.grantee_user_id == payload.lawyer_user_id,
            AccessPermission.permission_type == "DOCUMENT_READ",
        )
        .order_by(AccessPermission.granted_at.desc())
        .first()
    )

    now = datetime.now(timezone.utc)
    if payload.grant_access:
        if existing and existing.is_active:
            return {"status": "already_shared", "document_id": doc.id, "shared": True}
        consent = ConsentRecord(
            client_user_id=client.id,
            grantee_user_id=payload.lawyer_user_id,
            case_id=case.id,
            consent_scope="SELECTED_DOCUMENT_ACCESS",
            purpose_statement=f"Client granted access to document '{doc.original_filename}'.",
            is_active=True,
        )
        db.add(consent)
        db.flush()
        db.add(
            AccessPermission(
                case_id=case.id,
                document_id=doc.id,
                granted_by_user_id=client.id,
                grantee_user_id=payload.lawyer_user_id,
                consent_record_id=consent.id,
                permission_type="DOCUMENT_READ",
                is_active=True,
            )
        )
        action_name = "DOCUMENT_ACCESS_GRANTED_TO_LAWYER"
    else:
        for perm in (
            db.query(AccessPermission)
            .filter(
                AccessPermission.document_id == doc.id,
                AccessPermission.grantee_user_id == payload.lawyer_user_id,
                AccessPermission.is_active.is_(True),
            )
            .all()
        ):
            perm.is_active = False
            perm.revoked_at = now
        action_name = "DOCUMENT_ACCESS_REVOKED_FROM_LAWYER"

    record_audit_event(
        db,
        actor=client,
        action=action_name,
        resource_type="Document",
        resource_id=doc.id,
        case_id=case.id,
        safe_metadata={"lawyer_user_id": payload.lawyer_user_id, "shared": payload.grant_access},
    )
    db.commit()
    return {"status": "updated", "document_id": doc.id, "shared": payload.grant_access}


@router.post("/permissions/cases/{case_id}/revoke")
def revoke_lawyer_case_access(
    case_id: str,
    payload: RevokeCaseLawyerAccessRequest,
    client: User = Depends(require_role("CLIENT")),
    db: Session = Depends(get_db),
):
    """Immediately revokes all case and document permissions granted to a lawyer on this case."""
    case = db.query(Case).filter(Case.id == case_id, Case.client_user_id == client.id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found.")

    now = datetime.now(timezone.utc)
    revoked_count = 0
    for perm in (
        db.query(AccessPermission)
        .filter(
            AccessPermission.case_id == case.id,
            AccessPermission.grantee_user_id == payload.lawyer_user_id,
            AccessPermission.is_active.is_(True),
        )
        .all()
    ):
        perm.is_active = False
        perm.revoked_at = now
        revoked_count += 1

    for c in (
        db.query(ConsentRecord)
        .filter(
            ConsentRecord.case_id == case.id,
            ConsentRecord.grantee_user_id == payload.lawyer_user_id,
            ConsentRecord.is_active.is_(True),
        )
        .all()
    ):
        c.is_active = False
        c.revoked_at = now

    if case.assigned_lawyer_user_id == payload.lawyer_user_id:
        case.assigned_lawyer_user_id = None
        case.status = "OPEN"

    for part in (
        db.query(CaseParticipant)
        .filter(CaseParticipant.case_id == case.id, CaseParticipant.user_id == payload.lawyer_user_id)
        .all()
    ):
        part.access_enabled = False

    db.add(
        CaseTimelineEvent(
            case_id=case.id,
            event_date_display="Today",
            title="Lawyer Access Revoked by Client",
            description="All case and document permissions for this lawyer were revoked immediately.",
            source_type="WORKFLOW_EVENT",
            sort_order=90,
        )
    )
    record_audit_event(
        db,
        actor=client,
        action="CASE_LAWYER_ACCESS_REVOKED",
        resource_type="Case",
        resource_id=case.id,
        case_id=case.id,
        safe_metadata={"lawyer_user_id": payload.lawyer_user_id, "permissions_revoked": revoked_count},
    )
    db.commit()
    return {"status": "revoked", "case_id": case.id, "permissions_revoked": revoked_count}
