from typing import Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, Response, UploadFile, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.intelligence.evidence_pipeline import (
    DOCUMENT_CATEGORIES,
    run_document_intelligence_pipeline,
    validate_uploaded_file,
)
from app.models import AccessPermission, Case, Document, User
from app.security import (
    get_current_user,
    record_audit_event,
    verify_case_access,
    verify_document_access,
)
from app.storage import get_storage_adapter

router = APIRouter(prefix="/documents", tags=["Secure Document & Evidence Vault"])


def serialize_document(doc: Document, shared_lawyer_ids: Optional[list] = None) -> dict:
    meta = doc.doc_metadata
    return {
        "id": doc.id,
        "owner_user_id": doc.owner_user_id,
        "case_id": doc.case_id,
        "original_filename": doc.original_filename,
        "mime_type": doc.mime_type,
        "file_size_bytes": doc.file_size_bytes,
        "sha256_hash": doc.sha256_hash,
        "category": doc.category,
        "description": doc.description,
        "processing_status": doc.processing_status,
        "extraction_notice": doc.extraction_notice,
        "extracted_text_preview": (doc.extracted_text or "")[:1800] if doc.extracted_text else None,
        "is_demo": doc.is_demo,
        "uploaded_at": doc.uploaded_at.isoformat() if doc.uploaded_at else None,
        "shared_with_lawyer_ids": shared_lawyer_ids if shared_lawyer_ids is not None else [],
        "metadata": {
            "page_count": meta.page_count,
            "inferred_document_type": meta.inferred_document_type,
            "classification_confidence": meta.classification_confidence,
            "detected_dates": meta.detected_dates_json or [],
            "detected_references": meta.detected_references_json or [],
            "detected_parties": meta.detected_parties_json or [],
            "extraction_summary": meta.extraction_summary,
            "is_legally_verified": meta.is_legally_verified,
        }
        if meta
        else None,
        "extracted_entities": [
            {
                "id": e.id,
                "entity_type": e.entity_type,
                "entity_value": e.entity_value,
                "context_excerpt": e.context_excerpt,
                "extractor_engine": e.extractor_engine,
                "verification_status": e.verification_status,
            }
            for e in (doc.extracted_entities or [])
        ],
    }


@router.get("/categories")
def list_document_categories():
    return {"categories": DOCUMENT_CATEGORIES}


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    category: str = Form("PROPERTY_DOCUMENT"),
    description: Optional[str] = Form(None),
    case_id: Optional[str] = Form(None),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    raw_bytes = await file.read()
    try:
        validated_cat = validate_uploaded_file(file.filename or "document.pdf", raw_bytes, category)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    target_case = None
    if case_id:
        target_case = db.query(Case).filter(Case.id == case_id).first()
        if not target_case:
            raise HTTPException(status_code=404, detail="Associated case not found.")
        verify_case_access(db, user, target_case)

    storage = get_storage_adapter()
    storage_key, sha256_hash = storage.save_bytes(raw_bytes, file.filename or "document.pdf")

    doc = Document(
        owner_user_id=user.id,
        case_id=target_case.id if target_case else None,
        original_filename=file.filename or "document.pdf",
        storage_key=storage_key,
        mime_type=file.content_type or "application/octet-stream",
        file_size_bytes=len(raw_bytes),
        sha256_hash=sha256_hash,
        category=validated_cat,
        description=description,
        processing_status="PROCESSING",
    )
    db.add(doc)
    db.flush()

    run_document_intelligence_pipeline(db, doc, raw_bytes)
    record_audit_event(
        db,
        actor=user,
        action="DOCUMENT_UPLOADED_AND_PROCESSED",
        resource_type="Document",
        resource_id=doc.id,
        case_id=doc.case_id,
        safe_metadata={"category": doc.category, "processing_status": doc.processing_status},
    )
    db.commit()
    db.refresh(doc)
    return serialize_document(doc, [])


@router.get("")
def list_accessible_documents(
    category: Optional[str] = None,
    case_id: Optional[str] = None,
    q: Optional[str] = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    - For CLIENT: returns her own uploaded documents along with active lawyer-sharing badges.
    - For LAWYER: returns ONLY documents where an active DOCUMENT_READ AccessPermission has been granted by the client!
    """
    if user.role == "CLIENT":
        docs_q = db.query(Document).filter(Document.owner_user_id == user.id)
    elif user.role == "LAWYER":
        permitted_doc_ids = [
            p.document_id
            for p in db.query(AccessPermission)
            .filter(
                AccessPermission.grantee_user_id == user.id,
                AccessPermission.permission_type == "DOCUMENT_READ",
                AccessPermission.is_active.is_(True),
                AccessPermission.document_id.isnot(None),
            )
            .all()
        ]
        if not permitted_doc_ids:
            return {"documents": []}
        docs_q = db.query(Document).filter(Document.id.in_(permitted_doc_ids))
    else:
        docs_q = db.query(Document)

    if category:
        docs_q = docs_q.filter(Document.category == category)
    if case_id:
        docs_q = docs_q.filter(Document.case_id == case_id)

    docs = docs_q.order_by(Document.uploaded_at.desc()).all()
    if q and q.strip():
        needle = q.strip().lower()
        docs = [
            d
            for d in docs
            if needle in d.original_filename.lower()
            or needle in (d.description or "").lower()
            or needle in (d.extracted_text or "").lower()
        ]

    # Map active lawyer permissions per document
    doc_ids = [d.id for d in docs]
    perm_map: dict[str, list[str]] = {did: [] for did in doc_ids}
    if doc_ids:
        active_perms = (
            db.query(AccessPermission)
            .filter(
                AccessPermission.document_id.in_(doc_ids),
                AccessPermission.permission_type == "DOCUMENT_READ",
                AccessPermission.is_active.is_(True),
            )
            .all()
        )
        for p in active_perms:
            if p.document_id:
                perm_map.setdefault(p.document_id, []).append(p.grantee_user_id)

    return {"documents": [serialize_document(d, perm_map.get(d.id, [])) for d in docs]}


@router.get("/{document_id}")
def get_document_detail(
    document_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")
    verify_document_access(db, user, doc)

    active_perms = (
        db.query(AccessPermission)
        .filter(
            AccessPermission.document_id == doc.id,
            AccessPermission.permission_type == "DOCUMENT_READ",
            AccessPermission.is_active.is_(True),
        )
        .all()
    )
    return serialize_document(doc, [p.grantee_user_id for p in active_perms])


@router.get("/{document_id}/download")
def download_document(
    document_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Authenticated, permission-checked private file stream (never exposed via public static URLs)."""
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")
    verify_document_access(db, user, doc)

    storage = get_storage_adapter()
    try:
        raw_bytes = storage.read_bytes(doc.storage_key)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Document binary not found in private storage.")

    record_audit_event(
        db,
        actor=user,
        action="DOCUMENT_DOWNLOADED",
        resource_type="Document",
        resource_id=doc.id,
        case_id=doc.case_id,
    )
    db.commit()

    safe_name = doc.original_filename.replace('"', "")
    return Response(
        content=raw_bytes,
        media_type=doc.mime_type or "application/octet-stream",
        headers={"Content-Disposition": f'attachment; filename="{safe_name}"'},
    )


@router.put("/{document_id}/link-case/{case_id}")
def link_document_to_case(
    document_id: str,
    case_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc or doc.owner_user_id != user.id:
        raise HTTPException(status_code=404, detail="Document not found in your vault.")
    case = db.query(Case).filter(Case.id == case_id, Case.client_user_id == user.id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found.")

    doc.case_id = case.id
    storage = get_storage_adapter()
    try:
        raw_bytes = storage.read_bytes(doc.storage_key)
        run_document_intelligence_pipeline(db, doc, raw_bytes)
    except FileNotFoundError:
        db.commit()

    record_audit_event(
        db,
        actor=user,
        action="DOCUMENT_LINKED_TO_CASE",
        resource_type="Document",
        resource_id=doc.id,
        case_id=case.id,
    )
    db.commit()
    return serialize_document(doc, [])
