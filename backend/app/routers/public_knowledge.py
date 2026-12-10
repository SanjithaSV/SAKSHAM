from typing import Optional
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.intelligence.corpus_data import LEGAL_AID_INSTITUTIONS, LEGAL_DOMAINS
from app.intelligence.intake_and_dual import evaluate_guided_intake_step
from app.intelligence.rag import answer_legal_query_with_rag, hybrid_retrieve_provisions
from app.models import Document, LegalProvision, LegalSource, User
from app.schemas import GuidedIntakeEvaluateRequest, RAGQueryRequest
from app.security import get_optional_user

router = APIRouter(prefix="/knowledge", tags=["Public Legal Rights, Intake & Legal Aid"])


@router.get("/domains")
def list_legal_domains():
    return {"domains": LEGAL_DOMAINS}


@router.get("/provisions")
def search_rights_provisions(
    q: Optional[str] = None,
    domain: Optional[str] = None,
    db: Session = Depends(get_db),
):
    if q and q.strip():
        items = hybrid_retrieve_provisions(db, q.strip(), domain_category=domain, top_k=12)
        return {
            "demonstration_corpus_notice": (
                "SAKSHAM Curated Reference Collection — Grounded in official Indian statutes (India Code) "
                "and reported Supreme Court decisions. Always verify case-specific application with an authorised advocate."
            ),
            "items": items,
        }

    query_obj = db.query(LegalProvision).join(LegalSource)
    if domain:
        query_obj = query_obj.filter(LegalProvision.domain_category == domain)
    provs = query_obj.order_by(LegalProvision.created_at.asc()).all()
    items = []
    for prov in provs:
        src = prov.legal_source
        items.append(
            {
                "provision_id": prov.id,
                "domain_category": prov.domain_category,
                "section_or_citation": prov.section_or_citation,
                "heading": prov.heading,
                "plain_language_explanation": prov.plain_language_explanation,
                "legal_text_or_principle": prov.legal_text_or_principle,
                "personal_law_applicability": prov.personal_law_applicability,
                "karnataka_implementation_note": prov.karnataka_implementation_note,
                "practical_next_steps": prov.practical_next_steps_json or [],
                "faqs": prov.faqs_json or [],
                "caution_note": prov.caution_note,
                "source": {
                    "source_code": src.source_code,
                    "title": src.title,
                    "source_type": src.source_type,
                    "authority_tier": src.authority_tier,
                    "jurisdiction": src.jurisdiction,
                    "year": src.year,
                    "version_or_amendment_note": src.version_or_amendment_note,
                    "official_reference_url": src.official_reference_url,
                    "provenance_and_license": src.provenance_and_license,
                    "is_authoritative": src.is_authoritative,
                },
            }
        )
    return {
        "demonstration_corpus_notice": (
            "SAKSHAM Curated Reference Collection — Grounded in official Indian statutes (India Code) "
            "and reported Supreme Court decisions. Prepared for bulk India Code / OpenNyAI / eCourts expansion."
        ),
        "items": items,
    }


@router.get("/legal-aid")
def list_legal_aid_resources(level: Optional[str] = None):
    institutions = LEGAL_AID_INSTITUTIONS
    if level:
        institutions = [i for i in institutions if i["level"] == level.upper()]
    return {
        "statutory_entitlement": {
            "citation": "Section 12(c), The Legal Services Authorities Act, 1987",
            "explanation": (
                "Under Section 12(c) of the Legal Services Authorities Act, 1987, every woman in India is "
                "statutorily eligible to apply for free legal services irrespective of her annual income."
            ),
            "important_clarification": (
                "Eligibility to apply does not mean automatic representation in every request without review: "
                "under Section 13 of the Act, the concerned Legal Services Authority verifies identity/eligibility "
                "and satisfies itself that there is a prima facie case to prosecute or defend (or refers the matter "
                "for pre-litigation mediation/counselling)."
            ),
            "national_toll_free_helpline": "15100",
            "women_emergency_helpline": "181 / 112",
        },
        "institutions": institutions,
    }


@router.post("/intake/evaluate")
def evaluate_intake(
    payload: GuidedIntakeEvaluateRequest,
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    """
    Progressive guided intake step: usable publicly to understand one's situation,
    and integrates uploaded document metadata when the user is signed in.
    """
    doc_summaries = []
    if user and payload.attached_document_ids:
        docs = (
            db.query(Document)
            .filter(
                Document.owner_user_id == user.id,
                Document.id.in_(payload.attached_document_ids),
            )
            .all()
        )
        for d in docs:
            doc_summaries.append(
                {
                    "id": d.id,
                    "filename": d.original_filename,
                    "category": d.category,
                    "summary": d.doc_metadata.extraction_summary if d.doc_metadata else d.extraction_notice,
                }
            )

    return evaluate_guided_intake_step(
        db,
        initial_narrative=payload.initial_narrative,
        selected_category=payload.selected_category,
        answers=payload.answers,
        uploaded_document_summaries=doc_summaries,
    )


@router.post("/rag/query")
def rag_query(payload: RAGQueryRequest, db: Session = Depends(get_db)):
    audience = "LAWYER" if payload.audience.upper() == "LAWYER" else "CLIENT"
    return answer_legal_query_with_rag(
        db,
        payload.query,
        domain_category=payload.domain_category,
        audience=audience,
    )
