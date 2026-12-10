"""
Modular AI Orchestration, Provider-Aware Embeddings & Indian Legal NLP Interfaces (Phase 2A.1).

Design guarantees:
1. Never hardcodes a single LLM vendor; configurable via AI_PROVIDER (demo | openai | compatible).
2. Tracks embedding provider, model, and vector dimensions explicitly; NEVER silently compares
   incompatible embedding spaces or zeroes out similarity scores across mismatched dimensions.
3. Explicitly flags missing or partial statutory sources and avoids unsupported legal conclusions.
4. Does NOT claim OpenNyAI or InLegalBERT are active unless genuinely configured; defaults honestly
   to SAKSHAM's deterministic Indian legal regex heuristic extractor.
"""
from abc import ABC, abstractmethod
from collections import Counter
from dataclasses import dataclass
import math
import re
from typing import Dict, List, Optional, Tuple

import httpx

from app.config import settings


# ==============================================================================
# 1. PROVIDER-AWARE EMBEDDING MANAGEMENT
# ==============================================================================

LEGAL_VOCAB = [
    "inheritance", "daughter", "son", "brother", "father", "mother", "widow", "wife", "husband",
    "married", "unmarried", "coparcener", "coparcenary", "ancestral", "self-acquired", "property",
    "partition", "share", "will", "testamentary", "witness", "probate", "intestate", "hindu",
    "muslim", "christian", "shariat", "succession", "section", "stridhan", "jewellery", "gold",
    "gifts", "dowry", "locker", "maintenance", "divorce", "alimony", "children", "expenses",
    "residence", "shared", "household", "eviction", "domestic", "violence", "protection",
    "nominee", "nomination", "bank", "insurance", "policy", "fd", "deposit", "epf", "pension",
    "mutation", "rtc", "pahani", "khata", "encumbrance", "sale", "deed", "release", "relinquishment",
    "registered", "unregistered", "injunction", "notice", "suit", "karnataka", "bengaluru",
    "legal", "aid", "free", "nalsa", "kslsa", "dlsa", "12c", "vineeta", "sarbati", "rajnesh",
]

LOCAL_EMBEDDING_PROVIDER = "local-domain-bow"
LOCAL_EMBEDDING_MODEL = "saksham-legal-vocab-82-v1"
LOCAL_EMBEDDING_DIMENSIONS = len(LEGAL_VOCAB)


@dataclass(frozen=True)
class EmbeddingDescriptor:
    provider: str
    model: str
    dimensions: int


class EmbeddingProviderError(RuntimeError):
    """Raised when an external embedding service fails or returns an invalid payload."""


class EmbeddingSpaceMismatchError(ValueError):
    """Raised when attempting to compare vectors from different providers, models, or dimensions."""


def tokenize_legal_text(text: str) -> List[str]:
    cleaned = re.sub(r"[^a-z0-9\s\-]", " ", (text or "").lower())
    return [tok for tok in cleaned.split() if len(tok) > 1]


class EmbeddingProvider:
    """
    Provider-aware embedding generator.
    Records exact (provider, model, dimensions) metadata and never silently falls back
    to an incompatible 82-d vector when an external 1536-d provider is configured.
    """

    def describe_active_space(self) -> EmbeddingDescriptor:
        mode = settings.ai_provider.lower()
        if mode == "openai" and settings.openai_api_key:
            model = settings.openai_embedding_model
            expected_dim = 3072 if "3-large" in model else 1536
            return EmbeddingDescriptor(provider="openai", model=model, dimensions=expected_dim)
        if mode == "compatible" and settings.compatible_llm_base_url and settings.compatible_embedding_model:
            return EmbeddingDescriptor(
                provider="compatible",
                model=settings.compatible_embedding_model,
                dimensions=0,  # Determined dynamically from model output and recorded on chunk
            )
        return EmbeddingDescriptor(
            provider=LOCAL_EMBEDDING_PROVIDER,
            model=LOCAL_EMBEDDING_MODEL,
            dimensions=LOCAL_EMBEDDING_DIMENSIONS,
        )

    def embed_with_metadata(self, text: str) -> Tuple[List[float], EmbeddingDescriptor]:
        desc = self.describe_active_space()
        if desc.provider == "openai":
            try:
                resp = httpx.post(
                    "https://api.openai.com/v1/embeddings",
                    headers={"Authorization": f"Bearer {settings.openai_api_key}"},
                    json={"model": desc.model, "input": (text or "")[:6000]},
                    timeout=15.0,
                )
                resp.raise_for_status()
                vec = resp.json()["data"][0]["embedding"]
                if not isinstance(vec, list) or not vec:
                    raise EmbeddingProviderError("OpenAI embeddings endpoint returned an empty vector.")
                return vec, EmbeddingDescriptor(provider="openai", model=desc.model, dimensions=len(vec))
            except httpx.HTTPError as exc:
                raise EmbeddingProviderError(f"OpenAI embedding request failed ({exc.__class__.__name__}).") from exc

        if desc.provider == "compatible":
            headers = {"Content-Type": "application/json"}
            if settings.compatible_llm_api_key:
                headers["Authorization"] = f"Bearer {settings.compatible_llm_api_key}"
            try:
                resp = httpx.post(
                    f"{settings.compatible_llm_base_url.rstrip('/')}/embeddings",
                    headers=headers,
                    json={"model": desc.model, "input": (text or "")[:6000]},
                    timeout=15.0,
                )
                resp.raise_for_status()
                vec = resp.json()["data"][0]["embedding"]
                if not isinstance(vec, list) or not vec:
                    raise EmbeddingProviderError("Compatible embeddings endpoint returned an empty vector.")
                return vec, EmbeddingDescriptor(provider="compatible", model=desc.model, dimensions=len(vec))
            except httpx.HTTPError as exc:
                raise EmbeddingProviderError(f"Compatible embedding request failed ({exc.__class__.__name__}).") from exc

        vec = self._local_domain_vector(text)
        return vec, EmbeddingDescriptor(
            provider=LOCAL_EMBEDDING_PROVIDER,
            model=LOCAL_EMBEDDING_MODEL,
            dimensions=len(vec),
        )

    def embed_text(self, text: str) -> List[float]:
        vec, _ = self.embed_with_metadata(text)
        return vec

    @staticmethod
    def _local_domain_vector(text: str) -> List[float]:
        tokens = tokenize_legal_text(text)
        counts = Counter(tokens)
        vec = [float(counts.get(term, 0)) for term in LEGAL_VOCAB]
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        return [round(v / norm, 5) for v in vec]


def cosine_similarity(v1: List[float], v2: List[float]) -> float:
    if not v1 or not v2:
        return 0.0
    if len(v1) != len(v2):
        raise EmbeddingSpaceMismatchError(
            f"Refusing to compare vectors of incompatible dimensions ({len(v1)} vs {len(v2)})."
        )
    dot = sum(a * b for a, b in zip(v1, v2))
    n1 = math.sqrt(sum(a * a for a in v1))
    n2 = math.sqrt(sum(b * b for b in v2))
    if n1 == 0 or n2 == 0:
        return 0.0
    return dot / (n1 * n2)


def compute_validated_chunk_similarity(
    query_vec: List[float],
    query_desc: EmbeddingDescriptor,
    chunk_vec: Optional[List[float]],
    chunk_meta: Optional[Dict],
) -> Optional[float]:
    """
    Validates provider, model, and dimensionality before computing cosine similarity.
    - Returns None if the chunk has no embedding stored yet.
    - Raises EmbeddingSpaceMismatchError if provider, model, or dimensions diverge.
    """
    if not chunk_vec:
        return None
    meta = chunk_meta or {}
    c_provider = meta.get("embedding_provider")
    c_model = meta.get("embedding_model")
    c_dim = meta.get("embedding_dimensions")

    if (
        c_provider != query_desc.provider
        or c_model != query_desc.model
        or c_dim != len(query_vec)
        or len(chunk_vec) != len(query_vec)
    ):
        raise EmbeddingSpaceMismatchError(
            f"Chunk embedding space ({c_provider}/{c_model}/{c_dim or len(chunk_vec)}d) "
            f"is incompatible with active query space ({query_desc.provider}/{query_desc.model}/{len(query_vec)}d)."
        )
    return cosine_similarity(query_vec, chunk_vec)


# ==============================================================================
# 2. MODULAR LLM PROVIDER ABSTRACTION
# ==============================================================================

class BaseLLMProvider(ABC):
    provider_name: str = "base"
    is_demo_mode: bool = True

    @abstractmethod
    def generate_grounded_response(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        retrieved_contexts: List[Dict],
        audience: str = "CLIENT",
        coverage_info: Optional[Dict] = None,
    ) -> Dict:
        raise NotImplementedError


class OpenAIChatProvider(BaseLLMProvider):
    def __init__(self, base_url: str, api_key: str, model: str, provider_label: str):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model
        self.provider_name = provider_label
        self.is_demo_mode = False

    def generate_grounded_response(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        retrieved_contexts: List[Dict],
        audience: str = "CLIENT",
        coverage_info: Optional[Dict] = None,
    ) -> Dict:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        try:
            resp = httpx.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json={
                    "model": self.model,
                    "temperature": 0.15,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                },
                timeout=30.0,
            )
            resp.raise_for_status()
            text = resp.json()["choices"][0]["message"]["content"]
            return {
                "text": text,
                "provider": self.provider_name,
                "model": self.model,
                "is_demo_mode": False,
                "mode_banner": f"AI-Assisted Grounded Synthesis ({self.provider_name}: {self.model}) — Requires Professional Legal Verification",
            }
        except httpx.HTTPError as exc:
            fallback = GroundedDemonstrationProvider().generate_grounded_response(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                retrieved_contexts=retrieved_contexts,
                audience=audience,
                coverage_info=coverage_info,
            )
            fallback["mode_banner"] = (
                f"EXTERNAL LLM UNAVAILABLE ({self.provider_name}: {exc.__class__.__name__}) — "
                "Showing deterministic grounded corpus summary instead."
            )
            return fallback


class GroundedDemonstrationProvider(BaseLLMProvider):
    """
    Explicitly labelled grounded RAG synthesizer when no external LLM API key is configured.
    Strictly composes answers ONLY from retrieved verified legal provisions and clearly flags
    missing or partial statutory coverage without drawing unsupported conclusions.
    """

    provider_name = "saksham-grounded-rag-demo"
    is_demo_mode = True

    def generate_grounded_response(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        retrieved_contexts: List[Dict],
        audience: str = "CLIENT",
        coverage_info: Optional[Dict] = None,
    ) -> Dict:
        cov = coverage_info or {}
        missing_sources = cov.get("missing_sources") or []
        partial_sources = cov.get("partial_sources") or []

        if missing_sources:
            missing_str = ", ".join(missing_sources)
            lines = [
                f"**Source Coverage Limitation — Missing Statute/Authority ({missing_str}):**",
                (
                    f"SAKSHAM's current verified legal knowledge collection does **not** yet contain authoritative "
                    f"provisions or judicial holdings for **{missing_str}**. Because SAKSHAM never guesses or presents "
                    f"unsupported legal conclusions, it cannot determine your specific rights or remedies under {missing_str}."
                ),
            ]
            if retrieved_contexts:
                top_bg = retrieved_contexts[0]
                lines.append(
                    f"\n**General Background Available in Corpus ({top_bg['heading']} — `{top_bg['section_or_citation']}`):**\n"
                    f"*(Note: Provided strictly as general civil/legal-aid context, NOT as an interpretation of {missing_str})*\n"
                    f"{top_bg['plain_language_explanation'] if audience != 'LAWYER' else top_bg['legal_text_or_principle']}"
                )
            lines.append(
                "\n**Recommended Action:** Please consult a qualified Karnataka advocate or your nearest District Legal "
                "Services Authority (NALSA/KSLSA Toll-Free Helpline **15100**) to verify the exact statutory text and rules."
            )
            return {
                "text": "\n".join(lines),
                "provider": self.provider_name,
                "model": "curated-rag-synthesizer-v1.1",
                "is_demo_mode": True,
                "mode_banner": (
                    "DEMONSTRATION MODE (Grounded RAG Corpus) — Missing statutory source explicitly flagged."
                ),
            }

        if not retrieved_contexts:
            return {
                "text": (
                    "SAKSHAM could not find a verified statutory provision in the initial curated knowledge base "
                    "matching all details of this query. Because SAKSHAM never guesses or invents legal rules, "
                    "please consult a verified lawyer or your nearest District Legal Services Authority (Helpline 15100) "
                    "for case-specific guidance."
                ),
                "provider": self.provider_name,
                "model": "curated-rag-synthesizer-v1.1",
                "is_demo_mode": True,
                "mode_banner": (
                    "DEMONSTRATION MODE (No external LLM API key configured) — "
                    "Grounded directly in SAKSHAM's curated Indian statutory & Supreme Court reference corpus."
                ),
            }

        partial_warning = ""
        if partial_sources:
            p_str = ", ".join(partial_sources)
            partial_warning = (
                f"**Important Coverage Note ({p_str}):** SAKSHAM's current corpus contains only a high-level "
                f"cross-reference for **{p_str}** and does not yet include all detailed exceptions or sub-sections "
                f"(for example, specific marriage-registration or estate exceptions). Independent statutory verification by an advocate is required.\n\n"
            )

        top = retrieved_contexts[:3]
        if audience == "LAWYER":
            blocks = [
                "### Preliminary Statutory & Precedent Analysis (Grounded Retrieval)",
            ]
            if partial_warning:
                blocks.append(partial_warning.strip())
            for idx, item in enumerate(top, start=1):
                blocks.append(
                    f"**{idx}. {item['heading']}** (`{item['section_or_citation']}`)\n"
                    f"- **Principle:** {item['legal_text_or_principle']}\n"
                    f"- **Applicability:** {item['personal_law_applicability']}\n"
                    f"- **Karnataka Note:** {item.get('karnataka_implementation_note') or 'Standard civil/revenue procedure applies.'}"
                )
            blocks.append(
                "\n*Professional Safeguard: Preliminary RAG retrieval only. Verify current statutory text, "
                "limitation periods, and complete genealogical/title records before advising or filing.*"
            )
            text = "\n\n".join(blocks)
        else:
            primary = top[0]
            lines = []
            if partial_warning:
                lines.append(partial_warning.strip())
            lines.extend(
                [
                    f"**What the law generally says ({primary['heading']}):**",
                    primary["plain_language_explanation"],
                ]
            )
            if len(top) > 1:
                secondary = top[1]
                lines.append(
                    f"\n**Related legal protection ({secondary['heading']}):**\n"
                    f"{secondary['plain_language_explanation']}"
                )
            if primary.get("karnataka_implementation_note"):
                lines.append(f"\n**Karnataka context:** {primary['karnataka_implementation_note']}")
            lines.append(
                f"\n**Important qualification:** {primary['caution_note']} "
                "This is general legal information and preliminary guidance, not binding legal advice from a lawyer."
            )
            text = "\n".join(lines)

        return {
            "text": text,
            "provider": self.provider_name,
            "model": "curated-rag-synthesizer-v1.1",
            "is_demo_mode": True,
            "mode_banner": (
                "DEMONSTRATION MODE (Grounded RAG Corpus — No external LLM API key configured). "
                "All explanations below come directly from cited statutory and judicial references."
            ),
        }


def get_llm_provider() -> BaseLLMProvider:
    mode = settings.ai_provider.lower()
    if mode == "openai" and settings.openai_api_key:
        return OpenAIChatProvider(
            base_url="https://api.openai.com/v1",
            api_key=settings.openai_api_key,
            model=settings.openai_model,
            provider_label="openai",
        )
    if mode == "compatible" and settings.compatible_llm_base_url:
        return OpenAIChatProvider(
            base_url=settings.compatible_llm_base_url,
            api_key=settings.compatible_llm_api_key,
            model=settings.compatible_llm_model,
            provider_label="compatible-oss-llm",
        )
    return GroundedDemonstrationProvider()


# ==============================================================================
# 3. DETERMINISTIC INDIAN LEGAL HEURISTIC NER (No false OpenNyAI/InLegalBERT claim)
# ==============================================================================

class LegalNLPAdapter:
    """
    Deterministic Indian legal entity extractor for dates, survey/khata references,
    registration numbers, statutory sections, monetary amounts, Karnataka districts, and parties.
    (Note: External OpenNyAI / InLegalBERT models are NOT integrated in Phase 2A.1.)
    """

    DATE_PATTERN = re.compile(
        r"\b(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\s+\d{4})",
        re.IGNORECASE,
    )
    SURVEY_PATTERN = re.compile(
        r"\b(?:Sy\.?\s*No\.?|Survey\s*No\.?|Khata\s*No\.?|Site\s*No\.?|Plot\s*No\.?|MR\s*No\.?)\s*[:#-]?\s*[A-Za-z0-9/\-]+",
        re.IGNORECASE,
    )
    REG_DOC_PATTERN = re.compile(
        r"\b(?:Doc(?:ument)?\s*No\.?|Reg(?:istration)?\s*No\.?)\s*[:#-]?\s*[A-Za-z0-9/\-]+",
        re.IGNORECASE,
    )
    STATUTE_PATTERN = re.compile(
        r"\b(?:Section\s+\d+[A-Za-z0-9()]*|Order\s+[IVXLCDM0-9]+\s+Rule\s+\d+)",
        re.IGNORECASE,
    )
    AMOUNT_PATTERN = re.compile(
        r"(?:Rs\.?|INR|₹)\s*[\d,]+(?:\.\d{1,2})?(?:\s*(?:lakh|lakhs|crore|crores))?",
        re.IGNORECASE,
    )
    KARNATAKA_DISTRICTS = [
        "Bengaluru", "Bangalore", "Mysuru", "Mysore", "Dharwad", "Hubballi", "Mangaluru",
        "Dakshina Kannada", "Belagavi", "Kalaburagi", "Shivamogga", "Tumakuru", "Udupi",
        "Hassan", "Mandya", "Ballari", "Vijayapura", "Bidar", "Raichur", "Davangere", "Kolar",
    ]

    def extract_entities(self, text: str) -> List[Dict]:
        entities: List[Dict] = []
        seen = set()

        def _add(etype: str, val: str, start: int, end: int):
            norm_key = (etype, val.strip().lower())
            if norm_key in seen or not val.strip():
                return
            seen.add(norm_key)
            snippet_start = max(0, start - 45)
            snippet_end = min(len(text), end + 45)
            entities.append(
                {
                    "entity_type": etype,
                    "entity_value": val.strip()[:240],
                    "context_excerpt": text[snippet_start:snippet_end].replace("\n", " ").strip(),
                    "extractor_engine": "saksham-heuristic-regex-ner-v1.1",
                }
            )

        for m in self.SURVEY_PATTERN.finditer(text):
            _add("PROPERTY_SURVEY_REF", m.group(0), m.start(), m.end())
        for m in self.REG_DOC_PATTERN.finditer(text):
            _add("REGISTRATION_NUMBER", m.group(0), m.start(), m.end())
        for m in self.DATE_PATTERN.finditer(text):
            _add("DATE", m.group(0), m.start(), m.end())
        for m in self.STATUTE_PATTERN.finditer(text):
            _add("STATUTE_REF", m.group(0), m.start(), m.end())
        for m in self.AMOUNT_PATTERN.finditer(text):
            _add("MONETARY_AMOUNT", m.group(0), m.start(), m.end())

        lower_text = text.lower()
        for dist in self.KARNATAKA_DISTRICTS:
            idx = lower_text.find(dist.lower())
            if idx != -1:
                _add("LOCATION", f"{dist}, Karnataka", idx, idx + len(dist))

        # Tightened Indian party name pattern: matches capitalized name tokens only (stops before lowercase verbs!)
        party_pattern = re.compile(
            r"\b(?:Late\s+)?(?:Smt\.|Sri\.|Shri|Kumari)\s+(?:[A-Z][a-zA-Z.]*(?:\s+[A-Z][a-zA-Z.]*){0,3})"
        )
        for m in party_pattern.finditer(text):
            cleaned_party = m.group(0).strip(" ,.;:")
            if len(cleaned_party) >= 5:
                _add("PERSON", cleaned_party, m.start(), m.end())

        return entities[:30]
