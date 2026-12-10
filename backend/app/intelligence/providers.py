"""
Modular AI Orchestration & Indian Legal NLP Provider Interfaces.

Design guarantees:
1. Never hardcodes a single LLM vendor; configurable via AI_PROVIDER (demo | openai | compatible).
2. If no external API key is configured, runs explicitly in Grounded Demonstration Mode (`demo`),
   clearly signalling its mode in every response and NEVER fabricating statutory sections or case citations.
3. Exposes pluggable adapters for OpenNyAI and InLegalBERT alongside a deterministic Indian legal entity/citation extractor.
"""
from abc import ABC, abstractmethod
from collections import Counter
import math
import re
from typing import Dict, List

import httpx

from app.config import settings


# ==============================================================================
# 1. PORTABLE EMBEDDING / VECTOR REPRESENTATION ADAPTER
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


def tokenize_legal_text(text: str) -> List[str]:
    cleaned = re.sub(r"[^a-z0-9\s\-]", " ", (text or "").lower())
    return [tok for tok in cleaned.split() if len(tok) > 1]


class EmbeddingProvider:
    """Generates semantic embeddings via OpenAI when configured, or deterministic normalized domain vectors locally."""

    def embed_text(self, text: str) -> List[float]:
        if settings.ai_provider == "openai" and settings.openai_api_key:
            try:
                resp = httpx.post(
                    "https://api.openai.com/v1/embeddings",
                    headers={"Authorization": f"Bearer {settings.openai_api_key}"},
                    json={"model": settings.openai_embedding_model, "input": text[:6000]},
                    timeout=15.0,
                )
                if resp.status_code == 200:
                    return resp.json()["data"][0]["embedding"]
            except Exception:
                pass
        return self._local_domain_vector(text)

    @staticmethod
    def _local_domain_vector(text: str) -> List[float]:
        tokens = tokenize_legal_text(text)
        counts = Counter(tokens)
        vec = [float(counts.get(term, 0)) for term in LEGAL_VOCAB]
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        return [round(v / norm, 5) for v in vec]


def cosine_similarity(v1: List[float], v2: List[float]) -> float:
    if not v1 or not v2 or len(v1) != len(v2):
        return 0.0
    dot = sum(a * b for a, b in zip(v1, v2))
    n1 = math.sqrt(sum(a * a for a in v1))
    n2 = math.sqrt(sum(b * b for b in v2))
    if n1 == 0 or n2 == 0:
        return 0.0
    return dot / (n1 * n2)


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
    ) -> Dict:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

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


class GroundedDemonstrationProvider(BaseLLMProvider):
    """
    Explicitly labelled grounded RAG synthesizer when no external LLM API key is configured.
    Strictly composes answers ONLY from retrieved verified legal provisions — zero hallucination.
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
    ) -> Dict:
        if not retrieved_contexts:
            return {
                "text": (
                    "SAKSHAM could not find a verified statutory provision in the initial curated knowledge base "
                    "matching all details of this query. Because SAKSHAM never guesses or invents legal rules, "
                    "please consult a verified lawyer or your nearest District Legal Services Authority (Helpline 15100) "
                    "for case-specific guidance."
                ),
                "provider": self.provider_name,
                "model": "curated-rag-synthesizer-v1",
                "is_demo_mode": True,
                "mode_banner": (
                    "DEMONSTRATION MODE (No external LLM API key configured) — "
                    "Grounded directly in SAKSHAM's curated Indian statutory & Supreme Court reference corpus."
                ),
            }

        top = retrieved_contexts[:3]
        if audience == "LAWYER":
            blocks = [
                "### Preliminary Statutory & Precedent Analysis (Grounded Retrieval)",
            ]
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
            lines = [
                f"**What the law generally says ({primary['heading']}):**",
                primary["plain_language_explanation"],
            ]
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
            "model": "curated-rag-synthesizer-v1",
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
# 3. INDIAN LEGAL NLP ADAPTERS (OpenNyAI / InLegalBERT / Heuristic Extractor)
# ==============================================================================

class LegalNLPAdapter:
    """
    Adapter interface prepared for OpenNyAI (NER / rhetorical roles) and InLegalBERT embeddings,
    with a zero-dependency Indian legal entity extractor for immediate local operation.
    """

    DATE_PATTERN = re.compile(
        r"\b(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\s+\d{4}|\b(?:19|20)\d{2}\b)",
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
        if settings.legal_nlp_provider.lower() == "opennyai" and settings.opennyai_endpoint_url:
            try:
                resp = httpx.post(
                    settings.opennyai_endpoint_url,
                    json={"text": text[:20000]},
                    timeout=20.0,
                )
                if resp.status_code == 200:
                    return resp.json().get("entities", [])
            except Exception:
                pass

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
                    "extractor_engine": "saksham-indian-legal-ner-v1 (OpenNyAI-compatible schema)",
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

        # Party name patterns common in Indian deeds/certificates ("Sri./Smt./D/o/W/o/S/o")
        party_pattern = re.compile(
            r"\b(?:Smt\.|Sri\.|Shri|Kumari|Late)\s+[A-Z][a-zA-Z.\s]{2,35}",
        )
        for m in party_pattern.finditer(text):
            cleaned_party = m.group(0).split("\n")[0].strip(" ,.;:")
            if len(cleaned_party) >= 5:
                _add("PERSON", cleaned_party, m.start(), m.end())

        return entities[:30]
