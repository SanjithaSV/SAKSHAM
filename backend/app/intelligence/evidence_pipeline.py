"""
Evidence Intelligence & Document Processing Pipeline.

Stages implemented:
1. File validation (MIME type, extension, size cap, non-empty check).
2. Private storage persistence + SHA-256 integrity hash.
3. Text extraction (pypdf for PDFs, UTF-8 decoding for text files, OCR-pending flag for scanned images/empty PDFs).
4. Automated document classification & confidence scoring.
5. Legal entity & date extraction (OpenNyAI-compatible adapter + deterministic heuristic engine).
6. Automatic CaseFact ('DOCUMENT_EXTRACTED'), CaseTimelineEvent, EvidenceItem, and Missing-Information synthesis.

CRITICAL SAFEGUARD:
Extracted text or entities NEVER mark `is_legally_verified=True`. Every extracted artifact carries an explicit
`EXTRACTED_UNVERIFIED` status until reviewed by counsel.
"""
import io
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from pypdf import PdfReader
from sqlalchemy.orm import Session

from app.intelligence.providers import LegalNLPAdapter
from app.models import (
    Case,
    CaseFact,
    CaseTimelineEvent,
    Document,
    DocumentMetadata,
    EvidenceItem,
    ExtractedEntity,
)


ALLOWED_EXTENSIONS = {".pdf", ".txt", ".png", ".jpg", ".jpeg", ".doc", ".docx"}
MAX_UPLOAD_BYTES = 15 * 1024 * 1024  # 15 MB

DOCUMENT_CATEGORIES = [
    "PROPERTY_DOCUMENT",
    "SALE_DEED",
    "WILL",
    "DEATH_CERTIFICATE",
    "IDENTITY_FAMILY",
    "FINANCIAL_RECORD",
    "LEGAL_NOTICE",
    "COURT_DOCUMENT",
    "OTHER_EVIDENCE",
]

nlp_adapter = LegalNLPAdapter()


def validate_uploaded_file(filename: str, content: bytes, category: str) -> str:
    if not filename:
        raise ValueError("Filename is required.")
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Unsupported file type '{ext}'. Allowed: PDF, TXT, PNG, JPG, JPEG, DOC, DOCX.")
    if len(content) == 0:
        raise ValueError("Uploaded file is empty.")
    if len(content) > MAX_UPLOAD_BYTES:
        raise ValueError("File size exceeds the 15 MB security limit.")
    norm_cat = (category or "OTHER_EVIDENCE").upper()
    return norm_cat if norm_cat in DOCUMENT_CATEGORIES else "OTHER_EVIDENCE"


def extract_text_from_bytes(filename: str, content: bytes) -> Tuple[str, int, str]:
    """Returns (extracted_text, page_count, processing_status)."""
    ext = Path(filename).suffix.lower()
    if ext == ".pdf":
        try:
            reader = PdfReader(io.BytesIO(content))
            page_count = len(reader.pages) or 1
            texts = []
            for page in reader.pages:
                texts.append(page.extract_text() or "")
            joined = "\n".join(texts).strip()
            if len(joined) < 15:
                return (
                    "",
                    page_count,
                    "OCR_REQUIRED",
                )
            return joined[:50000], page_count, "PROCESSED"
        except Exception:
            return "", 1, "OCR_REQUIRED"
    if ext == ".txt":
        decoded = content.decode("utf-8", errors="replace").strip()
        return decoded[:50000], 1, "PROCESSED"
    if ext in {".png", ".jpg", ".jpeg"}:
        return "", 1, "OCR_REQUIRED"
    return "", 1, "UPLOADED"


def classify_document_text(filename: str, text: str, declared_category: str) -> Tuple[str, float]:
    combined = f"{filename} {text}".lower()
    rules = [
        ("SALE_DEED", ["sale deed", "absolute sale", "vendor", "purchaser", "sub-registrar"]),
        ("WILL", ["last will", "testament", "bequeath", "testator", "attesting witness"]),
        ("DEATH_CERTIFICATE", ["death certificate", "date of death", "registration of births and deaths"]),
        ("PROPERTY_DOCUMENT", ["rtc", "pahani", "khata", "mutation", "encumbrance certificate", "survey no"]),
        ("LEGAL_NOTICE", ["legal notice", "registered post", "under instructions from", "noticee"]),
        ("COURT_DOCUMENT", ["in the court of", "plaint", "petitioner", "respondent", "decree", "order xxxix"]),
        ("FINANCIAL_RECORD", ["bank statement", "fixed deposit", "policy no", "nominee", "ifsc", "invoice", "jewellery"]),
        ("IDENTITY_FAMILY", ["genealogical tree", "vamshavruksha", "family tree", "marriage certificate"]),
    ]
    for label, keywords in rules:
        hits = sum(1 for kw in keywords if kw in combined)
        if hits >= 2:
            return label, min(0.65 + (0.1 * hits), 0.94)
        if hits == 1:
            return label, 0.60
    return declared_category, 0.50


def run_document_intelligence_pipeline(
    db: Session,
    doc: Document,
    raw_bytes: bytes,
) -> Document:
    """Executes extraction, classification, entity recognition, and case-evidence enrichment."""
    extracted_text, page_count, proc_status = extract_text_from_bytes(doc.original_filename, raw_bytes)
    doc.extracted_text = extracted_text or None
    doc.processing_status = proc_status
    if proc_status == "OCR_REQUIRED":
        doc.extraction_notice = (
            "Scanned image/PDF stored securely. OCR adapter queued/ready for external OCR engine; "
            "document remains available for preview and lawyer review."
        )
    else:
        doc.extraction_notice = (
            "Automated text & metadata extracted. Extraction does NOT constitute legal verification of authenticity."
        )

    inferred_type, confidence = classify_document_text(doc.original_filename, extracted_text, doc.category)
    entities_raw = nlp_adapter.extract_entities(f"{doc.original_filename}\n{extracted_text}") if extracted_text else []

    dates = [e["entity_value"] for e in entities_raw if e["entity_type"] == "DATE"]
    refs = [
        e["entity_value"]
        for e in entities_raw
        if e["entity_type"] in ("PROPERTY_SURVEY_REF", "REGISTRATION_NUMBER")
    ]
    parties = [e["entity_value"] for e in entities_raw if e["entity_type"] == "PERSON"]

    summary_parts = [f"Classified as {inferred_type.replace('_', ' ').title()}"]
    if refs:
        summary_parts.append(f"Detected property/doc refs: {', '.join(refs[:3])}")
    if dates:
        summary_parts.append(f"Detected dates: {', '.join(dates[:3])}")
    if parties:
        summary_parts.append(f"Named parties: {', '.join(parties[:3])}")
    if proc_status == "OCR_REQUIRED":
        summary_parts.append("Scanned file (awaiting OCR / visual review)")

    summary_str = " | ".join(summary_parts)

    meta = doc.doc_metadata or DocumentMetadata(document_id=doc.id)
    meta.page_count = page_count
    meta.inferred_document_type = inferred_type
    meta.classification_confidence = confidence
    meta.detected_dates_json = dates[:8]
    meta.detected_references_json = refs[:8]
    meta.detected_parties_json = parties[:8]
    meta.extraction_summary = summary_str
    meta.is_legally_verified = False  # Strictly False until verified by legal counsel
    db.add(meta)

    # Clear old extracted entities on re-run
    db.query(ExtractedEntity).filter(ExtractedEntity.document_id == doc.id).delete()
    for ent in entities_raw:
        db.add(
            ExtractedEntity(
                document_id=doc.id,
                case_id=doc.case_id,
                entity_type=ent["entity_type"],
                entity_value=ent["entity_value"],
                context_excerpt=ent.get("context_excerpt"),
                extractor_engine=ent["extractor_engine"],
                verification_status="EXTRACTED_UNVERIFIED",
            )
        )

    # If associated with a case, enrich CaseFact, EvidenceItem, CaseTimelineEvent & missing-info check
    if doc.case_id:
        case = db.query(Case).filter(Case.id == doc.case_id).first()
        if case:
            _link_document_to_case_intelligence(db, case, doc, summary_str, dates)

    db.commit()
    db.refresh(doc)
    return doc


def _link_document_to_case_intelligence(
    db: Session,
    case: Case,
    doc: Document,
    summary_str: str,
    dates: List[str],
) -> None:
    db.add(
        CaseFact(
            case_id=case.id,
            source_type="DOCUMENT_EXTRACTED",
            fact_category="Uploaded Document Metadata",
            fact_label=f"Document Uploaded: {doc.original_filename}",
            fact_value=summary_str,
            verification_note="Automated extraction (UNVERIFIED) — requires original/certified inspection by lawyer",
            source_document_id=doc.id,
            verified_by_lawyer=False,
        )
    )

    # Fulfil any matching pending EvidenceItem request or create a PROVIDED EvidenceItem
    pending_match: Optional[EvidenceItem] = (
        db.query(EvidenceItem)
        .filter(
            EvidenceItem.case_id == case.id,
            EvidenceItem.evidence_category == doc.category,
            EvidenceItem.status.in_(["REQUESTED_FROM_CLIENT", "MISSING_IMPORTANT"]),
        )
        .first()
    )
    if pending_match:
        pending_match.document_id = doc.id
        pending_match.status = "UNDER_LAWYER_REVIEW"
    else:
        db.add(
            EvidenceItem(
                case_id=case.id,
                document_id=doc.id,
                title=doc.original_filename,
                evidence_category=doc.category,
                relevance_explanation=doc.description or summary_str,
                status="PROVIDED",
            )
        )

    event_date = dates[0] if dates else "Document Upload"
    db.add(
        CaseTimelineEvent(
            case_id=case.id,
            event_date_display=event_date,
            title=f"Evidence Added: {doc.original_filename} ({doc.category.replace('_', ' ').title()})",
            description=summary_str,
            source_type="DOCUMENT_EXTRACTED",
            source_document_id=doc.id,
            sort_order=50,
        )
    )
    recompute_case_missing_information(db, case)


def recompute_case_missing_information(db: Session, case: Case) -> List[str]:
    existing_cats = {d.category for d in db.query(Document).filter(Document.case_id == case.id).all()}
    gaps: List[str] = []
    if case.domain_category in ("inheritance_succession", "ancestral_self_acquired", "joint_ownership_partition", "wills_testamentary"):
        if "DEATH_CERTIFICATE" not in existing_cats:
            gaps.append("Death Certificate of deceased estate holder not yet uploaded.")
        if "IDENTITY_FAMILY" not in existing_cats:
            gaps.append("Genealogical Tree / Family Tree (Vamshavruksha) not yet uploaded to confirm all surviving heirs.")
        if "PROPERTY_DOCUMENT" not in existing_cats and "SALE_DEED" not in existing_cats:
            gaps.append("Property title or revenue record (Sale Deed / RTC Pahani / Khata / Encumbrance Certificate) missing.")
    elif case.domain_category == "stridhan_property":
        if "FINANCIAL_RECORD" not in existing_cats and "OTHER_EVIDENCE" not in existing_cats:
            gaps.append("Itemised Stridhan inventory, jewellery purchase bills, or wedding photographs not yet uploaded.")
    elif case.domain_category == "matrimonial_residence":
        if "IDENTITY_FAMILY" not in existing_cats:
            gaps.append("Proof of shared household residence (address ID, utility/courier receipt, or marriage proof) not yet uploaded.")
    elif case.domain_category == "financial_assets_nominations":
        if "DEATH_CERTIFICATE" not in existing_cats:
            gaps.append("Death Certificate required for bank/insurer claim notice.")
        if "FINANCIAL_RECORD" not in existing_cats:
            gaps.append("Account / FD / Policy / EPF reference document not yet uploaded.")

    if not case.personal_law_context:
        gaps.append("Applicable personal law framework not yet confirmed.")

    case.missing_info_items_json = gaps
    return gaps
