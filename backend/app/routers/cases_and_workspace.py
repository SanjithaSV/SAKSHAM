from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.intelligence.corpus_data import LEGAL_DOMAINS
from app.intelligence.evidence_pipeline import recompute_case_missing_information
from app.intelligence.intake_and_dual import (
    generate_dual_case_explanation,
    generate_lawyer_draft_template,
)
from app.models import (
    AccessPermission,
    Appointment,
    Case,
    CaseFact,
    CaseParticipant,
    CaseTimelineEvent,
    ConsultationRequest,
    Document,
    EvidenceItem,
    Message,
    Notification,
    ResearchReference,
    Task,
    User,
)
from app.routers.documents import serialize_document
from app.schemas import (
    AddCaseFactRequest,
    AddResearchReferenceRequest,
    AddTimelineEventRequest,
    CreateAppointmentRequest,
    CreateCaseFromIntakeRequest,
    CreateTaskRequest,
    DraftingGenerateRequest,
    RequestClientDocumentOrInfoRequest,
    SendMessageRequest,
)
from app.security import (
    get_current_user,
    record_audit_event,
    require_role,
    verify_case_access,
)

router = APIRouter(prefix="/cases", tags=["Cases, Dashboards & Shared Workspace"])


def _next_case_number(db: Session) -> str:
    count = db.query(Case).count() + 1
    return f"SKM-KA-2026-{count:04d}"


def _accessible_documents_for_case(db: Session, user: User, case: Case) -> list[Document]:
    if user.role == "CLIENT" and case.client_user_id == user.id:
        return db.query(Document).filter(Document.case_id == case.id).order_by(Document.uploaded_at.desc()).all()
    if user.role == "LAWYER":
        doc_ids = [
            p.document_id
            for p in db.query(AccessPermission)
            .filter(
                AccessPermission.case_id == case.id,
                AccessPermission.grantee_user_id == user.id,
                AccessPermission.permission_type == "DOCUMENT_READ",
                AccessPermission.is_active.is_(True),
                AccessPermission.document_id.isnot(None),
            )
            .all()
        ]
        if not doc_ids:
            return []
        return db.query(Document).filter(Document.id.in_(doc_ids)).order_by(Document.uploaded_at.desc()).all()
    return []


@router.get("/dashboard/client")
def get_client_dashboard(
    client: User = Depends(require_role("CLIENT")),
    db: Session = Depends(get_db),
):
    cases = db.query(Case).filter(Case.client_user_id == client.id).order_by(Case.updated_at.desc()).all()
    case_ids = [c.id for c in cases]

    pending_requests = []
    if case_ids:
        ev_reqs = (
            db.query(EvidenceItem)
            .filter(
                EvidenceItem.case_id.in_(case_ids),
                EvidenceItem.status == "REQUESTED_FROM_CLIENT",
            )
            .all()
        )
        case_lookup = {c.id: c for c in cases}
        for ev in ev_reqs:
            c = case_lookup.get(ev.case_id)
            pending_requests.append(
                {
                    "id": ev.id,
                    "case_id": ev.case_id,
                    "case_number": c.case_number if c else "",
                    "case_title": c.title if c else "",
                    "title": ev.title,
                    "evidence_category": ev.evidence_category,
                    "relevance_explanation": ev.relevance_explanation,
                }
            )

    appointments = (
        db.query(Appointment)
        .filter(Appointment.client_user_id == client.id)
        .order_by(Appointment.scheduled_at.asc())
        .all()
    )
    lawyer_ids = {c.assigned_lawyer_user_id for c in cases if c.assigned_lawyer_user_id} | {
        a.lawyer_user_id for a in appointments
    }
    lawyer_names = {u.id: u.full_name for u in db.query(User).filter(User.id.in_(lawyer_ids)).all()} if lawyer_ids else {}

    notifications = (
        db.query(Notification)
        .filter(Notification.user_id == client.id)
        .order_by(Notification.created_at.desc())
        .limit(8)
        .all()
    )
    doc_count = db.query(Document).filter(Document.owner_user_id == client.id).count()

    return {
        "welcome_name": client.full_name,
        "district": client.client_profile.district if client.client_profile else "Karnataka",
        "stats": {
            "active_cases": len(cases),
            "pending_document_requests": len(pending_requests),
            "upcoming_appointments": len(appointments),
            "documents_in_vault": doc_count,
        },
        "active_matters": [
            {
                "id": c.id,
                "case_number": c.case_number,
                "title": c.title,
                "domain_category": c.domain_category,
                "status": c.status,
                "urgency": c.urgency,
                "district": c.district,
                "assigned_lawyer_name": lawyer_names.get(c.assigned_lawyer_user_id),
                "is_demo": c.is_demo,
                "updated_at": c.updated_at.isoformat() if c.updated_at else None,
            }
            for c in cases
        ],
        "pending_document_requests": pending_requests,
        "upcoming_appointments": [
            {
                "id": a.id,
                "case_id": a.case_id,
                "title": a.title,
                "lawyer_name": lawyer_names.get(a.lawyer_user_id, "Advocate"),
                "scheduled_at": a.scheduled_at.isoformat() if a.scheduled_at else None,
                "duration_minutes": a.duration_minutes,
                "mode": a.mode,
                "location_or_link": a.location_or_link,
                "status": a.status,
            }
            for a in appointments
        ],
        "recent_activity": [
            {
                "id": n.id,
                "title": n.title,
                "body": n.body,
                "notification_type": n.notification_type,
                "related_case_id": n.related_case_id,
                "created_at": n.created_at.isoformat() if n.created_at else None,
            }
            for n in notifications
        ],
        "recommended_domains": LEGAL_DOMAINS[:4],
    }


@router.get("/dashboard/lawyer")
def get_lawyer_dashboard(
    lawyer: User = Depends(require_role("LAWYER")),
    db: Session = Depends(get_db),
):
    permitted_case_ids = [
        p.case_id
        for p in db.query(AccessPermission)
        .filter(
            AccessPermission.grantee_user_id == lawyer.id,
            AccessPermission.document_id.is_(None),
            AccessPermission.is_active.is_(True),
        )
        .all()
    ]
    cases = (
        db.query(Case).filter(Case.id.in_(permitted_case_ids)).order_by(Case.updated_at.desc()).all()
        if permitted_case_ids
        else []
    )
    pending_consults = (
        db.query(ConsultationRequest)
        .filter(ConsultationRequest.lawyer_user_id == lawyer.id, ConsultationRequest.status == "PENDING")
        .order_by(ConsultationRequest.created_at.desc())
        .all()
    )
    consented_doc_ids = [
        p.document_id
        for p in db.query(AccessPermission)
        .filter(
            AccessPermission.grantee_user_id == lawyer.id,
            AccessPermission.permission_type == "DOCUMENT_READ",
            AccessPermission.is_active.is_(True),
            AccessPermission.document_id.isnot(None),
        )
        .all()
    ]
    appointments = (
        db.query(Appointment)
        .filter(Appointment.lawyer_user_id == lawyer.id)
        .order_by(Appointment.scheduled_at.asc())
        .all()
    )
    tasks = (
        db.query(Task)
        .filter(Task.assigned_to_user_id == lawyer.id)
        .order_by(Task.created_at.desc())
        .all()
    )

    client_ids = {c.client_user_id for c in cases} | {r.client_user_id for r in pending_consults} | {
        a.client_user_id for a in appointments
    }
    client_names = {u.id: u.full_name for u in db.query(User).filter(User.id.in_(client_ids)).all()} if client_ids else {}

    return {
        "lawyer_name": lawyer.full_name,
        "verification_status": lawyer.lawyer_profile.verification_status if lawyer.lawyer_profile else "REGISTERED",
        "is_demo": lawyer.is_demo,
        "stats": {
            "assigned_cases": len(cases),
            "pending_consultations": len(pending_consults),
            "consented_documents_to_review": len(consented_doc_ids),
            "open_tasks": sum(1 for t in tasks if t.status != "COMPLETED"),
            "upcoming_appointments": len(appointments),
        },
        "assigned_cases": [
            {
                "id": c.id,
                "case_number": c.case_number,
                "title": c.title,
                "client_name": client_names.get(c.client_user_id, "Client"),
                "domain_category": c.domain_category,
                "district": c.district,
                "status": c.status,
                "urgency": c.urgency,
                "is_demo": c.is_demo,
                "updated_at": c.updated_at.isoformat() if c.updated_at else None,
            }
            for c in cases
        ],
        "new_consultation_requests": [
            {
                "id": r.id,
                "case_id": r.case_id,
                "client_name": client_names.get(r.client_user_id, "Client"),
                "client_message": r.client_message,
                "preferred_mode": r.preferred_mode,
                "shared_document_count": len(r.shared_document_ids or []),
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in pending_consults
        ],
        "upcoming_appointments": [
            {
                "id": a.id,
                "case_id": a.case_id,
                "title": a.title,
                "client_name": client_names.get(a.client_user_id, "Client"),
                "scheduled_at": a.scheduled_at.isoformat() if a.scheduled_at else None,
                "duration_minutes": a.duration_minutes,
                "mode": a.mode,
                "location_or_link": a.location_or_link,
                "status": a.status,
            }
            for a in appointments
        ],
        "tasks": [
            {
                "id": t.id,
                "case_id": t.case_id,
                "title": t.title,
                "description": t.description,
                "task_type": t.task_type,
                "priority": t.priority,
                "status": t.status,
                "due_date_display": t.due_date_display,
            }
            for t in tasks
        ],
    }


@router.get("")
def list_my_cases(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if user.role == "CLIENT":
        cases = db.query(Case).filter(Case.client_user_id == user.id).order_by(Case.updated_at.desc()).all()
    elif user.role == "LAWYER":
        permitted_ids = [
            p.case_id
            for p in db.query(AccessPermission)
            .filter(
                AccessPermission.grantee_user_id == user.id,
                AccessPermission.document_id.is_(None),
                AccessPermission.is_active.is_(True),
            )
            .all()
        ]
        cases = db.query(Case).filter(Case.id.in_(permitted_ids)).order_by(Case.updated_at.desc()).all() if permitted_ids else []
    else:
        cases = db.query(Case).all()

    uids = {c.client_user_id for c in cases} | {c.assigned_lawyer_user_id for c in cases if c.assigned_lawyer_user_id}
    names = {u.id: u.full_name for u in db.query(User).filter(User.id.in_(uids)).all()} if uids else {}

    return {
        "cases": [
            {
                "id": c.id,
                "case_number": c.case_number,
                "title": c.title,
                "domain_category": c.domain_category,
                "summary": c.summary,
                "district": c.district,
                "state_jurisdiction": c.state_jurisdiction,
                "personal_law_context": c.personal_law_context,
                "property_type_context": c.property_type_context,
                "status": c.status,
                "urgency": c.urgency,
                "client_user_id": c.client_user_id,
                "client_name": names.get(c.client_user_id, "Client"),
                "assigned_lawyer_user_id": c.assigned_lawyer_user_id,
                "assigned_lawyer_name": names.get(c.assigned_lawyer_user_id),
                "is_demo": c.is_demo,
                "created_at": c.created_at.isoformat() if c.created_at else None,
                "updated_at": c.updated_at.isoformat() if c.updated_at else None,
            }
            for c in cases
        ]
    }


@router.post("", status_code=status.HTTP_201_CREATED)
def create_case_from_intake(
    payload: CreateCaseFromIntakeRequest,
    client: User = Depends(require_role("CLIENT")),
    db: Session = Depends(get_db),
):
    case = Case(
        case_number=_next_case_number(db),
        client_user_id=client.id,
        title=payload.title.strip(),
        domain_category=payload.domain_category,
        summary=payload.summary.strip(),
        state_jurisdiction="Karnataka",
        district=payload.district or (client.client_profile.district if client.client_profile else "Bengaluru Urban"),
        personal_law_context=payload.personal_law_context or payload.answers.get("personal_law"),
        property_type_context=payload.property_type_context or payload.answers.get("property_nature"),
        status="OPEN",
        urgency=payload.urgency,
        intake_conversation_json=payload.intake_conversation,
        is_demo=False,
    )
    db.add(case)
    db.flush()

    db.add(
        CaseParticipant(
            case_id=case.id,
            user_id=client.id,
            participant_name=client.full_name,
            role_in_case="CLIENT",
            relationship_note="Case Owner",
            access_enabled=True,
        )
    )

    db.add(
        CaseFact(
            case_id=case.id,
            source_type="USER_STATED",
            fact_category="Initial Situation",
            fact_label="Client Narrative",
            fact_value=payload.summary.strip(),
        )
    )
    for k, val in payload.answers.items():
        if str(val).strip():
            db.add(
                CaseFact(
                    case_id=case.id,
                    source_type="USER_STATED",
                    fact_category="Guided Intake Answer",
                    fact_label=k.replace("_", " ").title(),
                    fact_value=str(val).strip(),
                )
            )

    db.add(
        CaseTimelineEvent(
            case_id=case.id,
            event_date_display="Today",
            title="Case Organised via SAKSHAM Guided Intake",
            description="Structured facts and initial legal guidance saved privately in client workspace.",
            source_type="WORKFLOW_EVENT",
            sort_order=10,
        )
    )

    if payload.document_ids:
        docs = (
            db.query(Document)
            .filter(Document.owner_user_id == client.id, Document.id.in_(payload.document_ids))
            .all()
        )
        for d in docs:
            d.case_id = case.id

    recompute_case_missing_information(db, case)
    record_audit_event(
        db,
        actor=client,
        action="CASE_CREATED",
        resource_type="Case",
        resource_id=case.id,
        case_id=case.id,
    )
    db.commit()
    db.refresh(case)
    return {"id": case.id, "case_number": case.case_number, "title": case.title, "status": case.status}


@router.get("/{case_id}")
def get_case_workspace(
    case_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found.")
    access_level = verify_case_access(db, user, case)

    accessible_docs = _accessible_documents_for_case(db, user, case)
    doc_ids = [d.id for d in accessible_docs]
    perm_map: dict[str, list[str]] = {did: [] for did in doc_ids}
    if doc_ids:
        for p in (
            db.query(AccessPermission)
            .filter(
                AccessPermission.document_id.in_(doc_ids),
                AccessPermission.permission_type == "DOCUMENT_READ",
                AccessPermission.is_active.is_(True),
            )
            .all()
        ):
            if p.document_id:
                perm_map.setdefault(p.document_id, []).append(p.grantee_user_id)

    messages = db.query(Message).filter(Message.case_id == case.id).order_by(Message.created_at.asc()).all()
    appointments = db.query(Appointment).filter(Appointment.case_id == case.id).order_by(Appointment.scheduled_at.asc()).all()
    tasks = db.query(Task).filter(Task.case_id == case.id).order_by(Task.created_at.desc()).all()

    uids = (
        {case.client_user_id}
        | ({case.assigned_lawyer_user_id} if case.assigned_lawyer_user_id else set())
        | {m.sender_user_id for m in messages}
    )
    names = {u.id: u.full_name for u in db.query(User).filter(User.id.in_(uids)).all()} if uids else {}

    dual = generate_dual_case_explanation(db, case, accessible_docs)

    # Note total client docs vs shared docs so lawyer knows additional unshared docs exist only by count, never content
    total_case_docs_count = db.query(Document).filter(Document.case_id == case.id).count()

    return {
        "access_level": access_level,
        "case": {
            "id": case.id,
            "case_number": case.case_number,
            "title": case.title,
            "domain_category": case.domain_category,
            "summary": case.summary,
            "state_jurisdiction": case.state_jurisdiction,
            "district": case.district,
            "personal_law_context": case.personal_law_context,
            "property_type_context": case.property_type_context,
            "status": case.status,
            "urgency": case.urgency,
            "client_user_id": case.client_user_id,
            "client_name": names.get(case.client_user_id, "Client"),
            "assigned_lawyer_user_id": case.assigned_lawyer_user_id,
            "assigned_lawyer_name": names.get(case.assigned_lawyer_user_id),
            "missing_info_items": case.missing_info_items_json or [],
            "total_case_documents_count": total_case_docs_count,
            "accessible_documents_count": len(accessible_docs),
            "is_demo": case.is_demo,
            "created_at": case.created_at.isoformat() if case.created_at else None,
            "updated_at": case.updated_at.isoformat() if case.updated_at else None,
        },
        "participants": [
            {
                "id": p.id,
                "user_id": p.user_id,
                "participant_name": p.participant_name,
                "role_in_case": p.role_in_case,
                "relationship_note": p.relationship_note,
                "access_enabled": p.access_enabled,
            }
            for p in case.participants
        ],
        "facts": [
            {
                "id": f.id,
                "source_type": f.source_type,
                "fact_category": f.fact_category,
                "fact_label": f.fact_label,
                "fact_value": f.fact_value,
                "verification_note": f.verification_note,
                "verified_by_lawyer": f.verified_by_lawyer,
                "source_document_id": f.source_document_id,
            }
            for f in case.facts
            # Hide document-extracted facts from lawyer if that specific document was NOT shared with the lawyer!
            if (user.role == "CLIENT" or f.source_document_id is None or f.source_document_id in doc_ids)
        ],
        "timeline": [
            {
                "id": t.id,
                "event_date_display": t.event_date_display,
                "title": t.title,
                "description": t.description,
                "source_type": t.source_type,
            }
            for t in sorted(case.timeline_events, key=lambda x: (x.sort_order, x.created_at or datetime.min))
            if (user.role == "CLIENT" or t.source_document_id is None or t.source_document_id in doc_ids)
        ],
        "documents": [serialize_document(d, perm_map.get(d.id, [])) for d in accessible_docs],
        "evidence_items": [
            {
                "id": ev.id,
                "document_id": ev.document_id,
                "title": ev.title,
                "evidence_category": ev.evidence_category,
                "relevance_explanation": ev.relevance_explanation,
                "status": ev.status,
                "created_at": ev.created_at.isoformat() if ev.created_at else None,
            }
            for ev in case.evidence_items
            if (user.role == "CLIENT" or ev.document_id is None or ev.document_id in doc_ids)
        ],
        "research_references": [
            {
                "id": rr.id,
                "title": rr.title,
                "citation": rr.citation,
                "lawyer_analysis_note": rr.lawyer_analysis_note,
                "is_ai_suggested": rr.is_ai_suggested,
                "verified_by_lawyer": rr.verified_by_lawyer,
            }
            for rr in case.research_references
        ],
        "messages": [
            {
                "id": m.id,
                "sender_user_id": m.sender_user_id,
                "sender_name": names.get(m.sender_user_id, "Participant"),
                "message_type": m.message_type,
                "content": m.content,
                "created_at": m.created_at.isoformat() if m.created_at else None,
            }
            for m in messages
        ],
        "appointments": [
            {
                "id": a.id,
                "title": a.title,
                "scheduled_at": a.scheduled_at.isoformat() if a.scheduled_at else None,
                "duration_minutes": a.duration_minutes,
                "mode": a.mode,
                "location_or_link": a.location_or_link,
                "status": a.status,
                "notes": a.notes,
            }
            for a in appointments
        ],
        "tasks": [
            {
                "id": tk.id,
                "assigned_to_user_id": tk.assigned_to_user_id,
                "title": tk.title,
                "description": tk.description,
                "task_type": tk.task_type,
                "priority": tk.priority,
                "status": tk.status,
                "due_date_display": tk.due_date_display,
            }
            for tk in tasks
            if (user.role == "CLIENT" and tk.assigned_to_user_id == user.id) or user.role == "LAWYER"
        ],
        "dual_explanation": dual,
    }


@router.post("/{case_id}/facts", status_code=status.HTTP_201_CREATED)
def add_case_fact(
    case_id: str,
    payload: AddCaseFactRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found.")
    verify_case_access(db, user, case)

    src_type = "LAWYER_NOTE" if user.role == "LAWYER" else "USER_STATED"
    fact = CaseFact(
        case_id=case.id,
        source_type=src_type,
        fact_category=payload.fact_category,
        fact_label=payload.fact_label.strip(),
        fact_value=payload.fact_value.strip(),
        verified_by_lawyer=(user.role == "LAWYER"),
    )
    db.add(fact)
    db.commit()
    db.refresh(fact)
    return {"id": fact.id, "source_type": fact.source_type, "fact_label": fact.fact_label}


@router.post("/{case_id}/facts/{fact_id}/verify")
def toggle_fact_lawyer_verification(
    case_id: str,
    fact_id: str,
    lawyer: User = Depends(require_role("LAWYER")),
    db: Session = Depends(get_db),
):
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found.")
    verify_case_access(db, lawyer, case)
    fact = db.query(CaseFact).filter(CaseFact.id == fact_id, CaseFact.case_id == case.id).first()
    if not fact:
        raise HTTPException(status_code=404, detail="Fact not found.")
    fact.verified_by_lawyer = not fact.verified_by_lawyer
    db.commit()
    return {"id": fact.id, "verified_by_lawyer": fact.verified_by_lawyer}


@router.post("/{case_id}/timeline", status_code=status.HTTP_201_CREATED)
def add_timeline_event(
    case_id: str,
    payload: AddTimelineEventRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found.")
    verify_case_access(db, user, case)

    ev = CaseTimelineEvent(
        case_id=case.id,
        event_date_display=payload.event_date_display.strip(),
        title=payload.title.strip(),
        description=payload.description.strip(),
        source_type="LAWYER_NOTE" if user.role == "LAWYER" else "USER_STATED",
        sort_order=45,
    )
    db.add(ev)
    db.commit()
    return {"id": ev.id, "title": ev.title}


@router.post("/{case_id}/research-references", status_code=status.HTTP_201_CREATED)
def add_research_reference(
    case_id: str,
    payload: AddResearchReferenceRequest,
    lawyer: User = Depends(require_role("LAWYER")),
    db: Session = Depends(get_db),
):
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found.")
    verify_case_access(db, lawyer, case)

    ref = ResearchReference(
        case_id=case.id,
        added_by_user_id=lawyer.id,
        legal_provision_id=payload.legal_provision_id,
        title=payload.title.strip(),
        citation=payload.citation.strip(),
        lawyer_analysis_note=payload.lawyer_analysis_note.strip(),
        is_ai_suggested=payload.is_ai_suggested,
        verified_by_lawyer=True,
    )
    db.add(ref)
    db.commit()
    return {"id": ref.id, "title": ref.title}


@router.post("/{case_id}/request-client-item", status_code=status.HTTP_201_CREATED)
def lawyer_request_document_or_info(
    case_id: str,
    payload: RequestClientDocumentOrInfoRequest,
    lawyer: User = Depends(require_role("LAWYER")),
    db: Session = Depends(get_db),
):
    """Enables a consented lawyer to request additional documents or missing facts from the client."""
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found.")
    verify_case_access(db, lawyer, case)

    ev = EvidenceItem(
        case_id=case.id,
        title=payload.title.strip(),
        evidence_category=payload.evidence_category,
        relevance_explanation=payload.explanation_for_client.strip(),
        status="REQUESTED_FROM_CLIENT",
        requested_by_user_id=lawyer.id,
    )
    db.add(ev)
    db.flush()

    db.add(
        Task(
            case_id=case.id,
            assigned_to_user_id=case.client_user_id,
            created_by_user_id=lawyer.id,
            title=f"Lawyer Request: {payload.title.strip()}",
            description=payload.explanation_for_client.strip(),
            task_type="DOCUMENT_REQUEST",
            priority="HIGH",
            status="PENDING",
            due_date_display=payload.due_date_display,
        )
    )
    db.add(
        Message(
            case_id=case.id,
            sender_user_id=lawyer.id,
            recipient_user_id=case.client_user_id,
            message_type=payload.request_type,
            content=f"[Requested: {payload.title.strip()}] {payload.explanation_for_client.strip()}",
            related_evidence_item_id=ev.id,
        )
    )
    db.add(
        Notification(
            user_id=case.client_user_id,
            title=f"New Request from {lawyer.full_name}",
            body=f"Requested: {payload.title.strip()}",
            notification_type="DOCUMENT_REQUEST",
            related_case_id=case.id,
        )
    )
    record_audit_event(
        db,
        actor=lawyer,
        action="LAWYER_REQUESTED_CLIENT_EVIDENCE",
        resource_type="EvidenceItem",
        resource_id=ev.id,
        case_id=case.id,
    )
    db.commit()
    return {"id": ev.id, "title": ev.title, "status": ev.status}


@router.post("/{case_id}/messages", status_code=status.HTTP_201_CREATED)
def post_case_message(
    case_id: str,
    payload: SendMessageRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found.")
    verify_case_access(db, user, case)

    recipient_id = case.assigned_lawyer_user_id if user.role == "CLIENT" else case.client_user_id
    msg = Message(
        case_id=case.id,
        sender_user_id=user.id,
        recipient_user_id=recipient_id,
        message_type=payload.message_type,
        content=payload.content.strip(),
    )
    db.add(msg)
    if recipient_id:
        db.add(
            Notification(
                user_id=recipient_id,
                title=f"New Message on {case.case_number}",
                body=f"{user.full_name} sent a message regarding '{case.title}'.",
                notification_type="MESSAGE",
                related_case_id=case.id,
            )
        )
    db.commit()
    db.refresh(msg)
    return {
        "id": msg.id,
        "sender_user_id": msg.sender_user_id,
        "sender_name": user.full_name,
        "message_type": msg.message_type,
        "content": msg.content,
        "created_at": msg.created_at.isoformat() if msg.created_at else None,
    }


@router.post("/workspace/tasks", status_code=status.HTTP_201_CREATED)
def create_lawyer_task(
    payload: CreateTaskRequest,
    lawyer: User = Depends(require_role("LAWYER")),
    db: Session = Depends(get_db),
):
    if payload.case_id:
        case = db.query(Case).filter(Case.id == payload.case_id).first()
        if not case:
            raise HTTPException(status_code=404, detail="Case not found.")
        verify_case_access(db, lawyer, case)

    task = Task(
        case_id=payload.case_id,
        assigned_to_user_id=lawyer.id,
        created_by_user_id=lawyer.id,
        title=payload.title.strip(),
        description=payload.description,
        task_type=payload.task_type,
        priority=payload.priority,
        status="PENDING",
        due_date_display=payload.due_date_display,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return {"id": task.id, "title": task.title, "status": task.status}


@router.post("/workspace/tasks/{task_id}/toggle")
def toggle_task_completion(
    task_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = db.query(Task).filter(Task.id == task_id, Task.assigned_to_user_id == user.id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")
    if task.status == "COMPLETED":
        task.status = "PENDING"
        task.completed_at = None
    else:
        task.status = "COMPLETED"
        task.completed_at = datetime.now(timezone.utc)
    db.commit()
    return {"id": task.id, "status": task.status}


@router.post("/workspace/appointments", status_code=status.HTTP_201_CREATED)
def schedule_appointment(
    payload: CreateAppointmentRequest,
    lawyer: User = Depends(require_role("LAWYER")),
    db: Session = Depends(get_db),
):
    if not payload.case_id:
        raise HTTPException(
            status_code=403,
            detail="Appointments require an actively consented client case.",
        )
    case = db.query(Case).filter(Case.id == payload.case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found.")
    verify_case_access(db, lawyer, case)
    if payload.client_user_id != case.client_user_id:
        raise HTTPException(
            status_code=403,
            detail="Client ID does not match the consented case owner.",
        )

    try:
        sched_dt = datetime.fromisoformat(payload.scheduled_iso.replace("Z", "+00:00"))
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid ISO date/time format.")

    appt = Appointment(
        case_id=payload.case_id,
        client_user_id=payload.client_user_id,
        lawyer_user_id=lawyer.id,
        title=payload.title.strip(),
        scheduled_at=sched_dt,
        duration_minutes=payload.duration_minutes,
        mode=payload.mode,
        location_or_link=payload.location_or_link,
        status="SCHEDULED",
        notes=payload.notes,
    )
    db.add(appt)
    db.add(
        Notification(
            user_id=payload.client_user_id,
            title=f"Appointment Scheduled with {lawyer.full_name}",
            body=f"{appt.title} ({appt.mode})",
            notification_type="APPOINTMENT",
            related_case_id=payload.case_id,
        )
    )
    db.commit()
    db.refresh(appt)
    return {"id": appt.id, "title": appt.title, "scheduled_at": appt.scheduled_at.isoformat()}


@router.post("/workspace/drafting")
def generate_draft(
    payload: DraftingGenerateRequest,
    lawyer: User = Depends(require_role("LAWYER")),
    db: Session = Depends(get_db),
):
    case = None
    if payload.case_id:
        case = db.query(Case).filter(Case.id == payload.case_id).first()
        if not case:
            raise HTTPException(status_code=404, detail="Case not found.")
        verify_case_access(db, lawyer, case)

    record_audit_event(
        db,
        actor=lawyer,
        action="AI_DRAFTING_TEMPLATE_GENERATED",
        resource_type="Draft",
        case_id=case.id if case else None,
        safe_metadata={"draft_type": payload.draft_type},
    )
    db.commit()
    return generate_lawyer_draft_template(
        db,
        draft_type=payload.draft_type,
        case=case,
        custom_instructions=payload.custom_instructions,
    )
