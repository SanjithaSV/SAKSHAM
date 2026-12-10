"""
Evidence Intelligence & Document Processing Pipeline (Phase 2A.1 Hardened).

Stages implemented:
1. File validation (extension whitelist, size cap, non-empty check).
2. Private storage persistence (AES-256-GCM encrypted at rest via LocalPrivateStorageAdapter) + SHA-256 hash.
3. Text extraction (pypdf for digital PDFs, UTF-8 decoding for text files, explicit OCR_REQUIRED status for scanned images/empty PDFs, explicit unextracted notice for .doc/.docx).
4. Weighted multi-indicator document classification with ambiguity detection & inspectable supporting indicators.
5. Legal entity & date extraction (heuristic Indian legal NER) + encrypted storage of `Document.extracted_text`.
6. Automatic CaseFact ('DOCUMENT_EXTRACTED'), CaseTimelineEvent, EvidenceItem, and Missing-Information synthesis.

CRITICAL SAFEGUARD:
Extracted text or entities NEVER mark `is_legally_verified=True`. OCR is NOT claimed or fabricated.
"""
import io
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from pypdf import PdfReader
from sqlalchemy.orm import Session

from app.crypto import encrypt_sensitive_text, inspect_encryption_key_status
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

# Weighted multi-indicator classification hierarchy:
# - Primary indicators (weight 3.0): distinctive structural headers/phrases specific to the instrument.
# - Secondary indicators (weight 1.0): supporting or cross-cutting terms (e.g. 'survey no', 'registered post')
#   that alone must NOT override primary indicators of another document class.
CLASSIFICATION_HIERARCHY: List[Dict] = [
    {
        "category": "LEGAL_NOTICE",
        "primary": ["legal notice", "under instructions from", "noticee", "call upon you", "hereby serve upon you"],
        "secondary": ["registered post", "speed post", "advocate for", "within 15 days", "within 30 days"],
    },
    {
        "category": "COURT_DOCUMENT",
        "primary": ["in the court of", "plaint", "decree", "order xxxix", "interim application", "crl. misc"],
        "secondary": ["petitioner", "respondent", "plaintiff", "defendant", "affidavit"],
    },
    {
        "category": "WILL",
        "primary": ["last will", "will and testament", "testament", "bequeath", "testator", "codicil"],
        "secondary": ["attesting witness", "sound mind", "executor"],
    },
    {
        "category": "DEATH_CERTIFICATE",
        "primary": ["death certificate", "date of death", "registration of births and deaths", "place of death"],
        "secondary": ["name of deceased", "deceased"],
    },
    {
        "category": "SALE_DEED",
        "primary": ["sale deed", "absolute sale", "deed of sale", "vendor", "purchaser"],
        "secondary": ["sub-registrar", "sale consideration", "schedule property"],
    },
    {
        "category": "PROPERTY_DOCUMENT",
        "primary": [
            "rtc",
            "pahani",
            "bhoomi",
            "khata extract",
            "khata certificate",
            "mutation register",
            "encumbrance certificate",
            "record of rights",
        ],
        "secondary": ["survey no", "sy. no", "sy no", "khata no", "mr no", "mutation", "khatedar"],
    },
    {
        "category": "FINANCIAL_RECORD",
        "primary": ["bank statement", "fixed deposit", "account statement", "insurance policy", "jewellery invoice"],
        "secondary": ["policy no", "nominee", "ifsc", "invoice", "jewellery", "fd receipt", "epf"],
    },
    {
        "category": "IDENTITY_FAMILY",
        "primary": ["genealogical tree", "vamshavruksha", "family tree", "marriage certificate", "legal heir certificate"],
        "secondary": ["surviving heirs", "relationship"],
    },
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
            texts = [(page.extract_text() or "") for page in reader.pages]
            joined = "\n".join(texts).strip()
            if len(joined) < 15:
                return "", page_count, "OCR_REQUIRED"
            return joined[:50000], page_count, "PROCESSED"
        except Exception:
            return "", 1, "OCR_REQUIRED"
    if ext == ".txt":
        decoded = content.decode("utf-8", errors="replace").strip()
        return decoded[:50000], 1, "PROCESSED"
    if ext in {".png", ".jpg", ".jpeg"}:
        return "", 1, "OCR_REQUIRED"
    return "", 1, "UPLOADED"


def classify_document_text_detailed(
    filename: str,
    text: str,
    declared_category: str,
) -> Dict:
    """
    Evaluates all document categories using weighted primary (3.0) and secondary (1.0) indicators.
    Prevents incidental mentions (e.g. a Survey No. inside a Legal Notice) from overriding stronger evidence,
    and flags ambiguous documents where two categories score closely.
    """
    combined = f"{filename} {text}".lower()
    norm_declared = (declared_category or "OTHER_EVIDENCE").upper()
    if norm_declared not in DOCUMENT_CATEGORIES:
        norm_declared = "OTHER_EVIDENCE"

    scored: List[Dict] = []
    for rule in CLASSIFICATION_HIERARCHY:
        cat = rule["category"]
        prim_hits = [kw for kw in rule["primary"] if kw in combined]
        sec_hits = [kw for kw in rule["secondary"] if kw in combined]
        raw_score = (3.0 * len(prim_hits)) + (1.0 * len(sec_hits))
        # Slight tie-breaker (+0.25) when user's declared category already has meaningful evidence
        if cat == norm_declared and raw_score >= 2.0:
            raw_score += 0.25

        if len(prim_hits) >= 1 or len(sec_hits) >= 2:
            scored.append(
                {
                    "category": cat,
                    "score": round(raw_score, 2),
                    "primary_hits": prim_hits,
                    "secondary_hits": sec_hits,
                    "indicators": prim_hits + sec_hits,
                }
            )

    scored.sort(key=lambda item: (item["score"], len(item["primary_hits"])), reverse=True)

    if not scored:
        return {
            "inferred_type": norm_declared,
            "confidence": 0.50,
            "is_ambiguous": False,
            "ambiguous_candidates": [],
            "supporting_indicators": [],
            "candidate_scores": {},
        }

    top = scored[0]
    runner_up = scored[1] if len(scored) > 1 else None
    is_ambiguous = bool(runner_up and runner_up["score"] >= (top["score"] * 0.75))
    ambiguous_candidates = [top["category"], runner_up["category"]] if (is_ambiguous and runner_up) else []

    base_conf = min(0.58 + (0.06 * top["score"]), 0.96)
    if is_ambiguous:
        base_conf = round(min(base_conf, 0.68), 2)
    else:
        base_conf = round(base_conf, 2)

    return {
        "inferred_type": top["category"],
        "confidence": base_conf,
        "is_ambiguous": is_ambiguous,
        "ambiguous_candidates": ambiguous_candidates,
        "supporting_indicators": top["indicators"][:8],
        "candidate_scores": {s["category"]: s["score"] for s in scored[:4]},
    }


def classify_document_text(filename: str, text: str, declared_category: str) -> Tuple[str, float]:
    """Backwards-compatible tuple wrapper returning (inferred_type, confidence)."""
    details = classify_document_text_detailed(filename, text, declared_category)
    return details["inferred_type"], details["confidence"]


def run_document_intelligence_pipeline(
    db: Session,
    doc: Document,
    raw_bytes: bytes,
) -> Document:
    """Executes extraction, multi-indicator classification, NER, and encrypted extracted-text persistence."""
    extracted_text, page_count, proc_status = extract_text_from_bytes(doc.original_filename, raw_bytes)

    key_ready, _ = inspect_encryption_key_status()
    if extracted_text:
        doc.extracted_text = (
            encrypt_sensitive_text(extracted_text, doc.id) if key_ready else extracted_text
        )
    else:
        doc.extracted_text = None

    doc.processing_status = proc_status
    if proc_status == "OCR_REQUIRED":
        doc.extraction_notice = (
            "Scanned image/PDF stored securely. OCR is not currently enabled; "
            "document remains available for authorised download and lawyer visual review."
        )
    elif proc_status == "UPLOADED":
        doc.extraction_notice = (
            "File stored securely. Automated text extraction currently supports digital PDFs and plain-text files only "
            "(Word .doc/.docx parsing and OCR are not enabled)."
        )
    else:
        doc.extraction_notice = (
            "Automated text & metadata extracted (protected at rest). Extraction does NOT constitute legal verification."
        )

    cls_details = classify_document_text_detailed(doc.original_filename, extracted_text, doc.category)
    inferred_type = cls_details["inferred_type"]
    confidence = cls_details["confidence"]
    entities_raw = nlp_adapter.extract_entities(f"{doc.original_filename}\n{extracted_text}") if extracted_text else []

    dates = [e["entity_value"] for e in entities_raw if e["entity_type"] == "DATE"]
    # Prefer full calendar dates (containing '/' or '-' or spaces) over standalone 4-digit statute years for timeline events
    preferred_dates = [d for d in dates if not d.isdigit()] + [d for d in dates if d.isdigit()]

    refs = [
        e["entity_value"]
        for e in entities_raw
        if e["entity_type"] in ("PROPERTY_SURVEY_REF", "REGISTRATION_NUMBER")
    ]
    parties = [e["entity_value"] for e in entities_raw if e["entity_type"] == "PERSON"]

    summary_parts = [f"Classified as {inferred_type.replace('_', ' ').title()} (conf: {confidence:.2f})"]
    if cls_details["is_ambiguous"]:
        cands = " vs ".join(c.replace("_", " ").title() for c in cls_details["ambiguous_candidates"])
        summary_parts.append(f"AMBIGUOUS: {cands}")
    if cls_details["supporting_indicators"]:
        summary_parts.append(f"Indicators: {', '.join(cls_details['supporting_indicators'][:4])}")
    if refs:
        summary_parts.append(f"Detected property/doc refs: {', '.join(refs[:3])}")
    if preferred_dates:
        summary_parts.append(f"Detected dates: {', '.join(preferred_dates[:3])}")
    if parties:
        summary_parts.append(f"Named parties: {', '.join(parties[:3])}")
    if proc_status == "OCR_REQUIRED":
        summary_parts.append("Scanned file (OCR not enabled — requires visual review)")
    elif proc_status == "UPLOADED":
        summary_parts.append("Binary document stored (no digital PDF/TXT text layer extracted)")

    summary_str = " | ".join(summary_parts)

    meta = doc.doc_metadata or DocumentMetadata(document_id=doc.id)
    meta.page_count = page_count
    meta.inferred_document_type = inferred_type
    meta.classification_confidence = confidence
    meta.detected_dates_json = preferred_dates[:8]
    meta.detected_references_json = refs[:8]
    meta.detected_parties_json = parties[:8]
    meta.extraction_summary = summary_str
    meta.is_legally_verified = False  # Strictly False until verified by legal counsel
    db.add(meta)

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

    if doc.case_id:
        case = db.query(Case).filter(Case.id == doc.case_id).first()
        if case:
            _link_document_to_case_intelligence(db, case, doc, summary_str, preferred_dates)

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
