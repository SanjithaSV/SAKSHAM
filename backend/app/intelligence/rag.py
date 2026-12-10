"""
Legal Knowledge Repository Ingestion & Hybrid RAG Retrieval Service.

Combines:
1. Semantic similarity over embedded LegalDocumentChunks (pgvector-ready or portable cosine similarity).
2. Exact statutory-section & legal-keyword lexical scoring (BM25-inspired).
3. Metadata filters (domain_category, source_type, authority_tier).
4. Strict provenance & authority-level tagging so community datasets are never conflated with primary statutes.
"""
from typing import Dict, List, Optional
from sqlalchemy.orm import Session

from app.intelligence.corpus_data import CURATED_LEGAL_PROVISIONS, CURATED_LEGAL_SOURCES
from app.intelligence.providers import (
    EmbeddingProvider,
    cosine_similarity,
    get_llm_provider,
    tokenize_legal_text,
)
from app.models import LegalDocumentChunk, LegalProvision, LegalSource


embedding_provider = EmbeddingProvider()


def ingest_curated_legal_knowledge(db: Session) -> int:
    """Idempotently ingests curated statutes, Supreme Court precedents, and Legal Aid provisions."""
    existing_count = db.query(LegalProvision).count()
    if existing_count > 0:
        return existing_count

    source_map: Dict[str, LegalSource] = {}
    for src_data in CURATED_LEGAL_SOURCES:
        src = LegalSource(**src_data)
        db.add(src)
        db.flush()
        source_map[src.source_code] = src

    created_provisions = 0
    for prov_data in CURATED_LEGAL_PROVISIONS:
        data = dict(prov_data)
        src_code = data.pop("source_code")
        src = source_map[src_code]
        prov = LegalProvision(legal_source_id=src.id, **data)
        db.add(prov)
        db.flush()

        # Chunk 1: Plain-language & Karnataka context chunk
        chunk_1_text = (
            f"{prov.heading}. {prov.section_or_citation}. "
            f"{prov.plain_language_explanation} "
            f"{prov.karnataka_implementation_note or ''}"
        ).strip()

        # Chunk 2: Statutory principle & personal-law scope chunk
        chunk_2_text = (
            f"{prov.section_or_citation} ({src.title}). "
            f"{prov.legal_text_or_principle} "
            f"Applicability: {prov.personal_law_applicability}"
        ).strip()

        for idx, ctext in enumerate([chunk_1_text, chunk_2_text]):
            keywords = " ".join(sorted(set(tokenize_legal_text(ctext))))
            vec = embedding_provider.embed_text(ctext)
            chunk = LegalDocumentChunk(
                legal_source_id=src.id,
                legal_provision_id=prov.id,
                chunk_index=idx,
                content=ctext,
                search_keywords=keywords,
                embedding_vector=vec,
                metadata_json={
                    "domain_category": prov.domain_category,
                    "source_type": src.source_type,
                    "authority_tier": src.authority_tier,
                    "jurisdiction": src.jurisdiction,
                },
            )
            db.add(chunk)

        created_provisions += 1

    db.commit()
    return created_provisions


def hybrid_retrieve_provisions(
    db: Session,
    query: str,
    *,
    domain_category: Optional[str] = None,
    source_type: Optional[str] = None,
    top_k: int = 4,
) -> List[Dict]:
    """
    Hybrid retrieval combining semantic vector similarity and exact statutory/keyword matching.
    """
    query_tokens = set(tokenize_legal_text(query))
    query_lower = (query or "").lower()
    query_vec = embedding_provider.embed_text(query or "")

    chunks_q = db.query(LegalDocumentChunk).join(LegalProvision).join(LegalSource)
    if domain_category:
        chunks_q = chunks_q.filter(LegalProvision.domain_category == domain_category)
    if source_type:
        chunks_q = chunks_q.filter(LegalSource.source_type == source_type)

    chunks = chunks_q.all()
    provision_scores: Dict[str, float] = {}
    provision_objs: Dict[str, LegalProvision] = {}

    for chunk in chunks:
        prov = chunk.legal_provision
        if not prov:
            continue
        sem_score = cosine_similarity(query_vec, chunk.embedding_vector or [])

        chunk_tokens = set((chunk.search_keywords or "").split())
        overlap = len(query_tokens & chunk_tokens)
        lex_score = overlap / max(len(query_tokens), 1)

        # Boost exact statutory section or landmark case name hits
        exact_boost = 0.0
        citation_lower = prov.section_or_citation.lower()
        for tok in query_tokens:
            if len(tok) >= 3 and tok in citation_lower:
                exact_boost += 0.12
        if "married" in query_lower and "daughter" in citation_lower:
            exact_boost += 0.15
        if ("father" in query_lower or "brother" in query_lower) and prov.domain_category in (
            "inheritance_succession",
            "ancestral_self_acquired",
            "joint_ownership_partition",
        ):
            exact_boost += 0.22
        if ("gold" in query_lower or "jewellery" in query_lower or "stridhan" in query_lower) and (
            prov.domain_category == "stridhan_property"
        ):
            exact_boost += 0.30
        if ("throw" in query_lower or "evict" in query_lower or "house" in query_lower or "in-laws" in query_lower) and (
            prov.domain_category == "matrimonial_residence"
        ):
            exact_boost += 0.25
        if ("nominee" in query_lower or "bank" in query_lower or "insurance" in query_lower) and (
            prov.domain_category == "financial_assets_nominations"
        ):
            exact_boost += 0.30
        if ("free" in query_lower or "afford" in query_lower or "legal aid" in query_lower) and (
            prov.domain_category == "free_legal_aid"
        ):
            exact_boost += 0.30

        combined = (0.52 * sem_score) + (0.48 * lex_score) + exact_boost
        if combined > provision_scores.get(prov.id, 0.0):
            provision_scores[prov.id] = combined
            provision_objs[prov.id] = prov

    ranked_ids = [
        pid
        for pid, score in sorted(provision_scores.items(), key=lambda kv: kv[1], reverse=True)
        if score >= 0.08 or domain_category is not None
    ][:top_k]

    results: List[Dict] = []
    for pid in ranked_ids:
        prov = provision_objs[pid]
        src = prov.legal_source
        results.append(
            {
                "provision_id": prov.id,
                "relevance_score": round(min(provision_scores[pid], 1.0), 3),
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
    return results


def answer_legal_query_with_rag(
    db: Session,
    query: str,
    *,
    domain_category: Optional[str] = None,
    audience: str = "CLIENT",
) -> Dict:
    """End-to-end RAG pipeline returning grounded explanation, citations, and uncertainty safeguards."""
    retrieved = hybrid_retrieve_provisions(db, query, domain_category=domain_category, top_k=4)
    llm = get_llm_provider()

    context_block = "\n\n".join(
        [
            f"[{i+1}] {r['heading']} ({r['section_or_citation']})\n"
            f"Plain: {r['plain_language_explanation']}\n"
            f"Statutory/Holding: {r['legal_text_or_principle']}\n"
            f"Scope: {r['personal_law_applicability']}\n"
            f"Caution: {r['caution_note']}"
            for i, r in enumerate(retrieved)
        ]
    )

    if audience == "LAWYER":
        system_prompt = (
            "You are SAKSHAM's legal research synthesis engine for enrolled Indian advocates. "
            "Use ONLY the retrieved statutory provisions and Supreme Court authorities below. "
            "Never fabricate citations or guarantee outcomes. Highlight personal-law scope, Karnataka "
            "procedural considerations, and factual gaps requiring verification."
        )
    else:
        system_prompt = (
            "You are SAKSHAM's supportive legal information assistant for women in India. "
            "Use clear, warm, non-patronising everyday language free of unnecessary jargon. "
            "Ground your answer STRICTLY in the retrieved Indian legal sources below. "
            "Never claim to replace a lawyer, never compute exact binding inheritance fractions without verified facts, "
            "and clearly state what information still needs verification."
        )

    user_prompt = f"User Query: {query}\n\nRetrieved Grounded Legal Sources:\n{context_block or 'NONE'}"
    synthesis = llm.generate_grounded_response(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        retrieved_contexts=retrieved,
        audience=audience,
    )

    insufficient_info = len(retrieved) == 0 or len((query or "").strip()) < 12
    return {
        "query": query,
        "audience": audience,
        "answer_markdown": synthesis["text"],
        "ai_provider": synthesis["provider"],
        "ai_model": synthesis["model"],
        "is_demo_mode": synthesis["is_demo_mode"],
        "mode_banner": synthesis["mode_banner"],
        "insufficient_information_flag": insufficient_info,
        "uncertainty_notice": (
            "Preliminary legal information based on retrieved provisions. Exact legal rights depend on "
            "applicable personal law, complete family tree/ownership documents, limitation dates, and review by an authorised advocate."
        ),
        "retrieved_sources": retrieved,
    }
