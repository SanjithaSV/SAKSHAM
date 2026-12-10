"""
Legal Knowledge Repository Ingestion, Provider-Aware Embedding Indexer & Hybrid RAG Service (Phase 2A.1).

Key capabilities:
1. Non-destructive corpus synchronization (updates citation corrections such as 2024 INSC 334 in-place).
2. Provider-aware embedding metadata (`embedding_provider`, `embedding_model`, `embedding_dimensions`)
   with controlled re-indexing (`reindex_corpus_embeddings`) and strict space-mismatch prevention.
3. Fine-grained legal intent distinction across Wills execution, Testamentary succession,
   Intestate self-acquired succession, Ancestral coparcenary inheritance, and Property transfer/partition.
4. Corpus coverage & out-of-corpus statute detection (`analyze_query_corpus_coverage`) preventing
   unsupported conclusions on unindexed Karnataka or central legislation.
"""
import re
from typing import Dict, List, Optional

from sqlalchemy.orm import Session

from app.intelligence.corpus_data import CURATED_LEGAL_PROVISIONS, CURATED_LEGAL_SOURCES
from app.intelligence.providers import (
    EmbeddingDescriptor,
    EmbeddingProvider,
    EmbeddingProviderError,
    EmbeddingSpaceMismatchError,
    compute_validated_chunk_similarity,
    get_llm_provider,
    tokenize_legal_text,
)
from app.models import LegalDocumentChunk, LegalProvision, LegalSource


embedding_provider = EmbeddingProvider()


# Primary statutes with dedicated substantive coverage in `corpus_data.py`
COVERED_STATUTE_PATTERNS = [
    ("Hindu Succession Act, 1956", re.compile(r"\bhindu\s+succession\s+act\b|\bhsa\b", re.I)),
    ("Indian Succession Act, 1925", re.compile(r"\bindian\s+succession\s+act\b|\bisa\b", re.I)),
    ("Muslim Personal Law (Shariat) Application Act, 1937", re.compile(r"\bshariat\b|\bmuslim\s+personal\s+law\b", re.I)),
    ("Registration Act, 1908", re.compile(r"\bregistration\s+act\b", re.I)),
    ("Partition Act, 1893", re.compile(r"\bpartition\s+act\b", re.I)),
    ("Protection of Women from Domestic Violence Act, 2005", re.compile(r"\bdomestic\s+violence\s+act\b|\bpwdva\b", re.I)),
    ("Bharatiya Nagarik Suraksha Sanhita, 2023 (Sec 144 / ex-Sec 125 CrPC)", re.compile(r"\bbharatiya\s+nagarik\s+suraksha\s+sanhita\b|\bbnss\b|\b125\s+crpc\b|\bcrpc\b", re.I)),
    ("Bharatiya Sakshya Adhiniyam, 2023 (Sec 67)", re.compile(r"\bbharatiya\s+sakshya\s+adhiniyam\b|\bbsa\b|\bindian\s+evidence\s+act\b", re.I)),
    ("Bharatiya Nyaya Sanhita, 2023 (Sec 316)", re.compile(r"\bbharatiya\s+nyaya\s+sanhita\b|\bbns\b", re.I)),
    ("Insurance Act, 1938 (Sec 39) & Banking Regulation Act, 1949 (Sec 45ZA)", re.compile(r"\binsurance\s+act\b|\bbanking\s+regulation\s+act\b|\bcompanies\s+act\b|\bdepositories\s+act\b", re.I)),
    ("Code of Civil Procedure, 1908 (Order XXXIX)", re.compile(r"\bcode\s+of\s+civil\s+procedure\b|\bcpc\b|\border\s+(?:39|xxxix)\b", re.I)),
    ("Karnataka Land Revenue Act, 1964", re.compile(r"\bkarnataka\s+land\s+revenue\s+act\b|\bklr\s+act\b", re.I)),
    ("Legal Services Authorities Act, 1987", re.compile(r"\blegal\s+services\s+authorities\s+act\b|\blsa\s+act\b", re.I)),
]

# Statutes mentioned only as brief cross-references without standalone section/exception coverage
PARTIAL_STATUTE_PATTERNS = [
    ("Special Marriage Act, 1954 (e.g. Section 21 vs Section 21A Hindu exception)", re.compile(r"\bspecial\s+marriage\s+act\b|\bsma\b", re.I)),
    ("Hindu Marriage Act, 1955", re.compile(r"\bhindu\s+marriage\s+act\b|\bhma\b", re.I)),
    ("Hindu Adoptions and Maintenance Act, 1956", re.compile(r"\bhindu\s+adoptions\s+and\s+maintenance\s+act\b|\bhama\b", re.I)),
    ("Transfer of Property Act, 1882", re.compile(r"\btransfer\s+of\s+property\s+act\b|\btpa\b", re.I)),
    ("Limitation Act, 1963", re.compile(r"\blimitation\s+act\b", re.I)),
    ("Indian Divorce Act, 1869", re.compile(r"\bindian\s+divorce\s+act\b", re.I)),
    ("Muslim Women (Protection of Rights on Divorce) Act, 1986", re.compile(r"\bmuslim\s+women\s*\(protection", re.I)),
]

# Specific unindexed Indian / Karnataka statutes & generic "<Title> Act[, YYYY]" detector
KNOWN_UNINDEXED_PATTERNS = [
    ("Karnataka PTCL Act, 1978 (SC/ST Granted Land Prohibition of Transfer)", re.compile(r"\bptcl\b|\bprohibition\s+of\s+transfer\s+of\s+certain\s+lands\b", re.I)),
    ("Karnataka Land Reforms Act, 1961", re.compile(r"\bkarnataka\s+land\s+reforms\s+act\b|\bland\s+reforms\s+act\b", re.I)),
    ("Karnataka Stamp Act, 1957", re.compile(r"\bkarnataka\s+stamp\s+act\b|\bstamp\s+act\b", re.I)),
    ("Karnataka Rent Act, 1999", re.compile(r"\bkarnataka\s+rent\s+act\b", re.I)),
    ("Karnataka Town and Country Planning Act / BDA Act", re.compile(r"\bbda\s+act\b|\btown\s+and\s+country\s+planning\s+act\b", re.I)),
    ("SARFAESI Act, 2002", re.compile(r"\bsarfaesi\b", re.I)),
    ("Real Estate (Regulation and Development) Act, 2016 (RERA)", re.compile(r"\brera\b|\breal\s+estate\s*\(regulation", re.I)),
    ("Dowry Prohibition Act, 1961", re.compile(r"\bdowry\s+prohibition\s+act\b", re.I)),
    ("Prohibition of Benami Property Transactions Act", re.compile(r"\bbenami\b", re.I)),
]

GENERIC_ACT_NAME_REGEX = re.compile(
    r"\b([A-Z][A-Za-z()&\-]+(?:\s+[A-Z][A-Za-z()&\-]+){0,6}\s+Act(?:,?\s*\d{4})?)\b"
)


def _build_chunk_texts(prov: LegalProvision, src: LegalSource) -> List[str]:
    chunk_1 = (
        f"{prov.heading}. {prov.section_or_citation}. "
        f"{prov.plain_language_explanation} "
        f"{prov.karnataka_implementation_note or ''}"
    ).strip()
    chunk_2 = (
        f"{prov.section_or_citation} ({src.title}). "
        f"{prov.legal_text_or_principle} "
        f"Applicability: {prov.personal_law_applicability}"
    ).strip()
    return [chunk_1, chunk_2]


def _embed_chunk_safely(text: str) -> tuple[Optional[List[float]], Optional[EmbeddingDescriptor]]:
    try:
        vec, desc = embedding_provider.embed_with_metadata(text)
        return vec, desc
    except EmbeddingProviderError:
        return None, None


def ingest_curated_legal_knowledge(db: Session) -> int:
    """
    Idempotently ingests and non-destructively synchronizes curated legal sources, provisions,
    and provider-tagged document chunks (ensuring citation updates apply to existing DBs).
    """
    source_map: Dict[str, LegalSource] = {
        s.source_code: s for s in db.query(LegalSource).all()
    }

    changed = False
    for src_data in CURATED_LEGAL_SOURCES:
        code = src_data["source_code"]
        existing_src = source_map.get(code)
        if existing_src is None:
            src = LegalSource(**src_data)
            db.add(src)
            db.flush()
            source_map[code] = src
            changed = True
        else:
            for field, val in src_data.items():
                if getattr(existing_src, field) != val:
                    setattr(existing_src, field, val)
                    changed = True

    existing_provs = db.query(LegalProvision).all()
    prov_by_key = {(p.domain_category, p.heading): p for p in existing_provs}

    total_provisions = 0
    for prov_data in CURATED_LEGAL_PROVISIONS:
        data = dict(prov_data)
        src_code = data.pop("source_code")
        src = source_map[src_code]
        key = (data["domain_category"], data["heading"])
        prov = prov_by_key.get(key)

        if prov is None:
            prov = LegalProvision(legal_source_id=src.id, **data)
            db.add(prov)
            db.flush()
            prov_change = True
            changed = True
        else:
            prov_change = False
            if prov.legal_source_id != src.id:
                prov.legal_source_id = src.id
                prov_change = True
            for field, val in data.items():
                if getattr(prov, field) != val:
                    setattr(prov, field, val)
                    prov_change = True
            if prov_change:
                changed = True

        chunk_texts = _build_chunk_texts(prov, src)
        existing_chunks = {
            c.chunk_index: c
            for c in db.query(LegalDocumentChunk)
            .filter(LegalDocumentChunk.legal_provision_id == prov.id)
            .all()
        }

        for idx, ctext in enumerate(chunk_texts):
            keywords = " ".join(sorted(set(tokenize_legal_text(ctext))))
            chunk = existing_chunks.get(idx)
            if chunk is None:
                vec, desc = _embed_chunk_safely(ctext)
                meta = {
                    "domain_category": prov.domain_category,
                    "source_type": src.source_type,
                    "authority_tier": src.authority_tier,
                    "jurisdiction": src.jurisdiction,
                    "embedding_provider": desc.provider if desc else None,
                    "embedding_model": desc.model if desc else None,
                    "embedding_dimensions": desc.dimensions if desc else None,
                }
                db.add(
                    LegalDocumentChunk(
                        legal_source_id=src.id,
                        legal_provision_id=prov.id,
                        chunk_index=idx,
                        content=ctext,
                        search_keywords=keywords,
                        embedding_vector=vec,
                        metadata_json=meta,
                    )
                )
                changed = True
            elif prov_change or chunk.content != ctext:
                vec, desc = _embed_chunk_safely(ctext)
                meta = dict(chunk.metadata_json or {})
                meta.update(
                    {
                        "domain_category": prov.domain_category,
                        "source_type": src.source_type,
                        "authority_tier": src.authority_tier,
                        "jurisdiction": src.jurisdiction,
                        "embedding_provider": desc.provider if desc else None,
                        "embedding_model": desc.model if desc else None,
                        "embedding_dimensions": desc.dimensions if desc else None,
                    }
                )
                chunk.content = ctext
                chunk.search_keywords = keywords
                chunk.embedding_vector = vec
                chunk.metadata_json = meta
                changed = True

        total_provisions += 1

    if changed:
        db.commit()

    # Ensure existing chunks carry consistent active-provider embedding metadata
    reindex_corpus_embeddings(db, force=False)
    return total_provisions


def reindex_corpus_embeddings(db: Session, *, force: bool = False) -> Dict:
    """
    Controlled re-embedding indexer:
    Inspects active EmbeddingDescriptor and re-embeds any chunk whose embedding is missing
    or belongs to a different (provider, model, dimensions) space.
    """
    target_desc = embedding_provider.describe_active_space()
    chunks = db.query(LegalDocumentChunk).all()
    needs_reindex: List[LegalDocumentChunk] = []

    for chunk in chunks:
        meta = chunk.metadata_json or {}
        vec = chunk.embedding_vector
        if force or not vec:
            needs_reindex.append(chunk)
            continue
        if (
            meta.get("embedding_provider") != target_desc.provider
            or meta.get("embedding_model") != target_desc.model
            or meta.get("embedding_dimensions") != len(vec)
            or (target_desc.dimensions > 0 and len(vec) != target_desc.dimensions)
        ):
            needs_reindex.append(chunk)

    if not needs_reindex:
        return {
            "reindexed": True,
            "chunks_updated": 0,
            "total_chunks": len(chunks),
            "provider": target_desc.provider,
            "model": target_desc.model,
            "dimensions": target_desc.dimensions,
        }

    new_vectors: List[tuple[LegalDocumentChunk, List[float], EmbeddingDescriptor]] = []
    try:
        for chunk in needs_reindex:
            vec, actual_desc = embedding_provider.embed_with_metadata(chunk.content)
            new_vectors.append((chunk, vec, actual_desc))
    except EmbeddingProviderError as exc:
        return {
            "reindexed": False,
            "chunks_updated": 0,
            "total_chunks": len(chunks),
            "provider": target_desc.provider,
            "model": target_desc.model,
            "error": str(exc),
        }

    actual_dim = target_desc.dimensions
    for chunk, vec, actual_desc in new_vectors:
        actual_dim = len(vec)
        meta = dict(chunk.metadata_json or {})
        meta["embedding_provider"] = actual_desc.provider
        meta["embedding_model"] = actual_desc.model
        meta["embedding_dimensions"] = len(vec)
        chunk.embedding_vector = vec
        chunk.metadata_json = meta

    db.commit()
    return {
        "reindexed": True,
        "chunks_updated": len(new_vectors),
        "total_chunks": len(chunks),
        "provider": target_desc.provider,
        "model": target_desc.model,
        "dimensions": actual_dim,
    }


def _compute_legal_intent_boost(query_lower: str, query_tokens: set[str], prov: LegalProvision) -> float:
    """
    Distinguishes:
    1. Execution & attestation of Wills (ISA Sec 59/61/63; BSA Sec 67)
    2. Testamentary succession & bequests (HSA Sec 30; Shariat 1/3rd limit)
    3. Ancestral / coparcenary family inheritance (HSA Sec 6 & Vineeta Sharma)
    4. Intestate succession to self-acquired property (HSA Sec 8/14/15; ISA Sec 32-37)
    5. Property ownership, transfer, relinquishment & civil/revenue remedies
    """
    boost = 0.0
    citation_lower = prov.section_or_citation.lower()
    domain = prov.domain_category

    # Exact statutory section / precedent token match
    for tok in query_tokens:
        if len(tok) >= 3 and tok in citation_lower:
            boost += 0.10

    negated_will = any(
        phrase in query_lower
        for phrase in ("without a will", "no will", "without leaving a will", "died intestate", "dying intestate", "intestate")
    )
    affirmative_will = (not negated_will) and any(
        kw in query_lower
        for kw in (
            "will", "wills", "testament", "testamentary", "bequeath", "bequeathed",
            "testator", "attesting", "witness", "probate", "codicil", "forged will",
        )
    )
    will_execution_terms = any(
        kw in query_lower
        for kw in ("unregistered will", "registered will", "witness", "attesting", "signed", "forged", "suspicious", "execution", "section 63", "section 67")
    )

    ancestral_terms = any(
        kw in query_lower
        for kw in ("ancestral", "coparcenary", "coparcener", "joint family", "by birth", "vineeta", "section 6")
    )
    self_acquired_terms = negated_will or any(
        kw in query_lower
        for kw in ("self-acquired", "self acquired", "own salary", "bought", "purchased", "earned himself", "section 8", "section 14")
    )
    partition_relinquish_terms = any(
        kw in query_lower
        for kw in ("release deed", "relinquish", "relinquishment", "stamp paper", "partition", "co-owner", "section 17", "section 49")
    )
    dispute_mutation_terms = any(
        kw in query_lower
        for kw in ("sell", "selling", "alienate", "injunction", "rtc", "pahani", "mutation", "tahsildar", "assistant commissioner", "order 39", "section 129", "section 136")
    )

    # 1 & 2: Wills execution & testamentary succession
    if affirmative_will:
        if domain == "wills_testamentary":
            boost += 0.42
            if will_execution_terms:
                boost += 0.12
        elif "shariat" in citation_lower and ("muslim" in query_lower or "one-third" in query_lower):
            boost += 0.20

    # 3: Coparcenary / ancestral family inheritance
    if ancestral_terms and domain == "inheritance_succession" and "section 6" in citation_lower:
        boost += 0.34
    if ("married" in query_lower and "daughter" in query_lower) and "section 6" in citation_lower:
        boost += 0.18

    # 4: Intestate succession to self-acquired property
    if self_acquired_terms and not affirmative_will and domain == "ancestral_self_acquired":
        boost += 0.32

    # Non-Hindu personal law succession queries
    if any(kw in query_lower for kw in ("christian", "muslim", "shariat", "quranic", "special marriage", "inter-faith")):
        if "indian succession act, 1925 — sections 32" in citation_lower:
            boost += 0.34

    # Family relationship baseline (only modest when an affirmative Will is NOT the primary topic)
    if not affirmative_will and ("father" in query_lower or "brother" in query_lower or "mother" in query_lower):
        if domain == "inheritance_succession" and "section 6" in citation_lower:
            boost += 0.16
        elif domain == "ancestral_self_acquired":
            boost += 0.14

    # 5: Property ownership, partition/relinquishment & transfer remedies
    if partition_relinquish_terms and domain == "joint_ownership_partition":
        boost += 0.32
    if dispute_mutation_terms and domain == "property_disputes_remedies":
        boost += 0.30

    # Other core women's financial/matrimonial rights domains
    if any(kw in query_lower for kw in ("gold", "jewellery", "jewelry", "stridhan", "locker", "ornaments")) and domain == "stridhan_property":
        boost += 0.35
    if any(kw in query_lower for kw in ("throw", "evict", "locked out", "shared household", "matrimonial home", "in-laws")) and domain == "matrimonial_residence":
        boost += 0.30
    if any(kw in query_lower for kw in ("maintenance", "alimony", "school", "divorce", "section 144", "125")) and domain == "marriage_divorce_maintenance":
        boost += 0.32
    if any(kw in query_lower for kw in ("nominee", "nomination", "bank", "fixed deposit", "fd", "insurance", "lic", "epf")) and domain == "financial_assets_nominations":
        boost += 0.34
    if any(kw in query_lower for kw in ("free", "afford", "legal aid", "nalsa", "kslsa", "dlsa", "15100", "12(c)")) and domain == "free_legal_aid":
        boost += 0.35

    return boost


def analyze_query_corpus_coverage(query: str, retrieved: List[Dict]) -> Dict:
    """
    Determines whether statutes/frameworks referenced in `query` exist in the corpus:
    - COVERED: Supported by authoritative curated statutory/judicial summary.
    - PARTIAL_COVERAGE: Statute is only cross-referenced in passing; nuances/exceptions require lawyer verification.
    - MISSING_SOURCE: Query asks about an unindexed statute (e.g. Karnataka PTCL Act 1978, Land Reforms Act).
    - NO_RELEVANT_SOURCE: No retrieved provisions met relevance threshold.
    """
    q = (query or "").strip()
    covered_hits = [label for label, pat in COVERED_STATUTE_PATTERNS if pat.search(q)]
    partial_hits = [label for label, pat in PARTIAL_STATUTE_PATTERNS if pat.search(q)]
    missing_hits = [label for label, pat in KNOWN_UNINDEXED_PATTERNS if pat.search(q)]

    # Also inspect generic capitalized "<Name> Act[, YYYY]" mentions not matched by covered or partial lists
    for m in GENERIC_ACT_NAME_REGEX.finditer(q):
        candidate_act = m.group(1).strip()
        already_accounted = any(
            pat.search(candidate_act)
            for _, pat in (COVERED_STATUTE_PATTERNS + PARTIAL_STATUTE_PATTERNS + KNOWN_UNINDEXED_PATTERNS)
        )
        if not already_accounted and candidate_act.lower() not in {"the act", "this act", "an act"}:
            if candidate_act not in missing_hits:
                missing_hits.append(candidate_act)

    if missing_hits:
        return {
            "coverage_status": "MISSING_SOURCE",
            "authoritative_material_available": False,
            "covered_sources_matched": covered_hits,
            "partial_sources": partial_hits,
            "missing_sources": missing_hits,
        }
    if partial_hits:
        return {
            "coverage_status": "PARTIAL_COVERAGE",
            "authoritative_material_available": bool(covered_hits and retrieved),
            "covered_sources_matched": covered_hits,
            "partial_sources": partial_hits,
            "missing_sources": [],
        }
    if not retrieved:
        return {
            "coverage_status": "NO_RELEVANT_SOURCE",
            "authoritative_material_available": False,
            "covered_sources_matched": [],
            "partial_sources": [],
            "missing_sources": [],
        }
    return {
        "coverage_status": "COVERED",
        "authoritative_material_available": True,
        "covered_sources_matched": covered_hits,
        "partial_sources": [],
        "missing_sources": [],
    }


def hybrid_retrieve_provisions(
    db: Session,
    query: str,
    *,
    domain_category: Optional[str] = None,
    source_type: Optional[str] = None,
    top_k: int = 4,
) -> List[Dict]:
    """
    Provider-aware hybrid retrieval combining validated semantic similarity,
    lexical keyword matching, and structured legal-intent disambiguation.
    """
    query_tokens = set(tokenize_legal_text(query))
    query_lower = (query or "").lower()

    query_vec: Optional[List[float]] = None
    query_desc: Optional[EmbeddingDescriptor] = None
    semantic_available = True

    try:
        query_vec, query_desc = embedding_provider.embed_with_metadata(query or "")
    except EmbeddingProviderError:
        semantic_available = False

    chunks_q = db.query(LegalDocumentChunk).join(LegalProvision).join(LegalSource)
    if domain_category:
        chunks_q = chunks_q.filter(LegalProvision.domain_category == domain_category)
    if source_type:
        chunks_q = chunks_q.filter(LegalSource.source_type == source_type)

    chunks = chunks_q.all()

    # If semantic embeddings are active, check for missing/mismatched chunk spaces and trigger controlled re-indexing
    if semantic_available and query_vec is not None and query_desc is not None and chunks:
        needs_sync = False
        for ch in chunks:
            try:
                sim = compute_validated_chunk_similarity(query_vec, query_desc, ch.embedding_vector, ch.metadata_json)
                if sim is None:
                    needs_sync = True
                    break
            except EmbeddingSpaceMismatchError:
                needs_sync = True
                break

        if needs_sync:
            reindex_report = reindex_corpus_embeddings(db, force=False)
            if reindex_report.get("reindexed"):
                chunks = chunks_q.all()
            else:
                semantic_available = False

    pre_coverage = analyze_query_corpus_coverage(query or "", [])
    has_missing_statute = pre_coverage["coverage_status"] == "MISSING_SOURCE"

    provision_scores: Dict[str, float] = {}
    provision_objs: Dict[str, LegalProvision] = {}

    for chunk in chunks:
        prov = chunk.legal_provision
        if not prov:
            continue

        chunk_tokens = set((chunk.search_keywords or "").split())
        overlap = len(query_tokens & chunk_tokens)
        lex_score = overlap / max(len(query_tokens), 1)

        sem_score: Optional[float] = None
        if semantic_available and query_vec is not None and query_desc is not None:
            try:
                sem_score = compute_validated_chunk_similarity(
                    query_vec, query_desc, chunk.embedding_vector, chunk.metadata_json
                )
            except EmbeddingSpaceMismatchError:
                sem_score = None

        intent_boost = _compute_legal_intent_boost(query_lower, query_tokens, prov)

        if sem_score is not None:
            combined = (0.48 * sem_score) + (0.42 * lex_score) + intent_boost
        else:
            # Explicit lexical-only scoring when chunk embedding is absent or external embedding API is offline
            combined = (0.80 * lex_score) + intent_boost

        # Dampen tangential provisions when the user specifically asked about an unindexed statute
        if has_missing_statute:
            combined *= 0.42

        if combined > provision_scores.get(prov.id, 0.0):
            provision_scores[prov.id] = combined
            provision_objs[prov.id] = prov

    min_threshold = 0.12
    ranked_ids = [
        pid
        for pid, score in sorted(provision_scores.items(), key=lambda kv: kv[1], reverse=True)
        if score >= min_threshold or domain_category is not None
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
    """End-to-end RAG pipeline returning grounded explanation, corpus coverage analysis, and uncertainty safeguards."""
    retrieved = hybrid_retrieve_provisions(db, query, domain_category=domain_category, top_k=4)
    coverage = analyze_query_corpus_coverage(query, retrieved)
    llm = get_llm_provider()
    active_emb = embedding_provider.describe_active_space()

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

    coverage_directive = ""
    if coverage["missing_sources"]:
        coverage_directive = (
            f"CRITICAL COVERAGE WARNING: The user asked about {', '.join(coverage['missing_sources'])}, "
            "which is NOT present in the retrieved corpus. Explicitly inform the user that this statute is not "
            "in SAKSHAM's verified corpus and do NOT make unsupported claims about its provisions."
        )
    elif coverage["partial_sources"]:
        coverage_directive = (
            f"COVERAGE NOTE: {', '.join(coverage['partial_sources'])} has only partial cross-reference coverage "
            "in the corpus. State clearly that detailed statutory exceptions require advocate verification."
        )

    if audience == "LAWYER":
        system_prompt = (
            "You are SAKSHAM's legal research synthesis engine for enrolled Indian advocates. "
            "Use ONLY the retrieved statutory provisions and Supreme Court authorities below. "
            "Never fabricate citations or guarantee outcomes. Highlight personal-law scope, Karnataka "
            f"procedural considerations, and factual/corpus gaps requiring verification. {coverage_directive}"
        )
    else:
        system_prompt = (
            "You are SAKSHAM's supportive legal information assistant for women in India. "
            "Use clear, warm, non-patronising everyday language free of unnecessary jargon. "
            "Ground your answer STRICTLY in the retrieved Indian legal sources below. "
            "Never claim to replace a lawyer, never compute exact binding inheritance fractions without verified facts, "
            f"and clearly state what information or statutory source is missing. {coverage_directive}"
        )

    user_prompt = f"User Query: {query}\n\nRetrieved Grounded Legal Sources:\n{context_block or 'NONE'}"
    synthesis = llm.generate_grounded_response(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        retrieved_contexts=retrieved,
        audience=audience,
        coverage_info=coverage,
    )

    insufficient_info = (
        len(retrieved) == 0
        or len((query or "").strip()) < 12
        or coverage["coverage_status"] in ("MISSING_SOURCE", "PARTIAL_COVERAGE", "NO_RELEVANT_SOURCE")
    )

    return {
        "query": query,
        "audience": audience,
        "answer_markdown": synthesis["text"],
        "ai_provider": synthesis["provider"],
        "ai_model": synthesis["model"],
        "embedding_space": {
            "provider": active_emb.provider,
            "model": active_emb.model,
            "dimensions": active_emb.dimensions,
        },
        "is_demo_mode": synthesis["is_demo_mode"],
        "mode_banner": synthesis["mode_banner"],
        "corpus_coverage": coverage,
        "insufficient_information_flag": insufficient_info,
        "uncertainty_notice": (
            "Preliminary legal information based on retrieved provisions. Exact legal rights depend on "
            "applicable personal law, complete family tree/ownership documents, limitation dates, and review by an authorised advocate."
        ),
        "retrieved_sources": retrieved,
    }
