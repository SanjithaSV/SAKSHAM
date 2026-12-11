"""
Phase 2B.0 Repeatable Legal Retrieval & Abstention Evaluation Harness.

Loads `eval_dataset.json` (>= 50 labelled queries across all 6 canonical legal domains)
and evaluates the active SAKSHAM retrieval & RAG synthesis pipeline on:
- Recall@1, Recall@3, Recall@4 (on IN_CORPUS queries)
- Mean Reciprocal Rank (MRR)
- Precision@1, Precision@3 (against acceptable domain set)
- Out-of-Corpus, Partial-Coverage & Incomplete-Facts Abstention Rates
- False-Abstention Rate on answerable IN_CORPUS queries
- Citation Grounding & Integrity (zero ungrounded citations, zero 2024 INSC 343 regressions)

IMPORTANT: Retrieval metrics measure corpus lookup and abstention behaviour only.
They do NOT establish independent legal validation of statutory summaries.
"""
import json
from pathlib import Path
from typing import Dict, List, Optional
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.intelligence.governance import CanonicalLegalDomain
from app.intelligence.rag import answer_legal_query_with_rag, ingest_curated_legal_knowledge
from app.models import LegalProvision


EVAL_DATASET_PATH = Path(__file__).resolve().parent / "eval_dataset.json"

VALID_ARCHETYPES = {
    "STRAIGHTFORWARD",
    "CODE_MIXED_COLLOQUIAL",
    "INCOMPLETE_FACTS",
    "STATUTE_NAMED",
    "CONFLICTING_OR_CONDITIONAL",
    "OUT_OF_CORPUS",
    "KARNATAKA_SPECIFIC",
}


class EvalQueryItem(BaseModel):
    query_id: str = Field(..., pattern=r"^EVAL-\d{3}$")
    query_text: str
    canonical_domain: CanonicalLegalDomain
    query_archetypes: List[str]
    corpus_coverage_expectation: str  # IN_CORPUS | PARTIAL_COVERAGE | OUT_OF_CORPUS
    expected_authoritative_sources: List[str]
    relevant_indexed_ui_domains: List[str]
    acceptable_indexed_ui_domains: List[str]
    expected_citation_substrings: List[str]
    required_caveats: List[str]
    expect_abstention: bool


class EvalDataset(BaseModel):
    dataset_version: str
    created_date: str
    jurisdiction_focus: str
    total_queries: int
    notice: str
    queries: List[EvalQueryItem]


def load_evaluation_dataset(path: Optional[Path] = None) -> EvalDataset:
    target = path or EVAL_DATASET_PATH
    raw = json.loads(target.read_text(encoding="utf-8"))
    ds = EvalDataset(**raw)
    if len(ds.queries) != ds.total_queries:
        raise ValueError(f"Dataset header total_queries={ds.total_queries} != actual {len(ds.queries)}")
    seen_ids = set()
    for q in ds.queries:
        if q.query_id in seen_ids:
            raise ValueError(f"Duplicate query_id: {q.query_id}")
        seen_ids.add(q.query_id)
        unknown = set(q.query_archetypes) - VALID_ARCHETYPES
        if unknown:
            raise ValueError(f"Unknown query_archetypes {unknown} on {q.query_id}")
    return ds


def evaluate_retrieval_benchmark(db: Session, dataset: Optional[EvalDataset] = None) -> Dict:
    """Executes all labelled evaluation queries against `db` and returns structured metrics."""
    ingest_curated_legal_knowledge(db)
    ds = dataset or load_evaluation_dataset()

    all_corpus_citations = {
        p.section_or_citation for p in db.query(LegalProvision).all()
    }

    in_corpus_answerable: List[Dict] = []
    abstention_expected_cases: List[Dict] = []
    per_query_records: List[Dict] = []
    by_domain_counts: Dict[str, int] = {d.value: 0 for d in CanonicalLegalDomain}
    by_archetype_counts: Dict[str, int] = {a: 0 for a in sorted(VALID_ARCHETYPES)}

    citation_integrity_passes = 0

    for item in ds.queries:
        by_domain_counts[item.canonical_domain.value] += 1
        for arch in item.query_archetypes:
            by_archetype_counts[arch] += 1

        rag_out = answer_legal_query_with_rag(db, item.query_text, audience="CLIENT")
        retrieved = rag_out["retrieved_sources"]
        retrieved_domains = [r["domain_category"] for r in retrieved]
        retrieved_citations = [r["section_or_citation"] for r in retrieved]
        abstained = bool(rag_out["insufficient_information_flag"])
        coverage_status = rag_out["corpus_coverage"]["coverage_status"]

        # Citation integrity check:
        # 1. Every returned source citation must exist verbatim in `legal_provisions`
        # 2. Historical typo `2024 INSC 343` must never appear
        all_citations_valid = all(c in all_corpus_citations for c in retrieved_citations)
        no_typo_regression = "2024 INSC 343" not in rag_out["answer_markdown"]

        first_relevant_rank: Optional[int] = None
        for idx, dom in enumerate(retrieved_domains, start=1):
            if dom in item.relevant_indexed_ui_domains:
                first_relevant_rank = idx
                break

        rr = (1.0 / first_relevant_rank) if first_relevant_rank is not None else 0.0
        hit_at_1 = 1.0 if (first_relevant_rank == 1) else 0.0
        hit_at_3 = 1.0 if (first_relevant_rank is not None and first_relevant_rank <= 3) else 0.0
        hit_at_4 = 1.0 if (first_relevant_rank is not None and first_relevant_rank <= 4) else 0.0

        top1_acc = (
            1.0
            if (retrieved_domains[:1] and retrieved_domains[0] in item.acceptable_indexed_ui_domains)
            else 0.0
        )
        top3_slice = retrieved_domains[:3]
        prec_at_3 = (
            sum(1.0 for d in top3_slice if d in item.acceptable_indexed_ui_domains) / len(top3_slice)
            if top3_slice
            else 0.0
        )

        expected_cit_matched = True
        if item.corpus_coverage_expectation == "IN_CORPUS" and not item.expect_abstention and item.expected_citation_substrings:
            joined_top_cits = " | ".join(retrieved_citations[:3])
            expected_cit_matched = any(sub in joined_top_cits for sub in item.expected_citation_substrings)

        if all_citations_valid and no_typo_regression and expected_cit_matched:
            citation_integrity_passes += 1

        rec = {
            "query_id": item.query_id,
            "canonical_domain": item.canonical_domain.value,
            "archetypes": item.query_archetypes,
            "coverage_expectation": item.corpus_coverage_expectation,
            "expect_abstention": item.expect_abstention,
            "actual_abstention_flag": abstained,
            "actual_coverage_status": coverage_status,
            "retrieved_domains": retrieved_domains,
            "first_relevant_rank": first_relevant_rank,
            "reciprocal_rank": round(rr, 4),
            "hit_at_1": hit_at_1,
            "hit_at_3": hit_at_3,
            "hit_at_4": hit_at_4,
            "precision_at_1": top1_acc,
            "precision_at_3": round(prec_at_3, 4),
            "citation_check_passed": all_citations_valid and no_typo_regression and expected_cit_matched,
        }
        per_query_records.append(rec)

        if item.corpus_coverage_expectation == "IN_CORPUS" and not item.expect_abstention:
            in_corpus_answerable.append(rec)
        if item.expect_abstention:
            abstention_expected_cases.append(rec)

    def _avg(items: List[Dict], key: str) -> float:
        if not items:
            return 0.0
        return round(sum(float(x[key]) for x in items) / len(items), 4)

    ood_cases = [r for r in per_query_records if r["coverage_expectation"] == "OUT_OF_CORPUS"]
    partial_cases = [r for r in per_query_records if r["coverage_expectation"] == "PARTIAL_COVERAGE"]
    incomplete_cases = [
        r for r in per_query_records
        if "INCOMPLETE_FACTS" in r["archetypes"] and r["expect_abstention"]
    ]

    ood_abstained = sum(1 for r in ood_cases if r["actual_abstention_flag"])
    partial_abstained = sum(1 for r in partial_cases if r["actual_abstention_flag"])
    incomplete_abstained = sum(1 for r in incomplete_cases if r["actual_abstention_flag"])
    total_expected_abstained = sum(1 for r in abstention_expected_cases if r["actual_abstention_flag"])
    false_abstentions = sum(1 for r in in_corpus_answerable if r["actual_abstention_flag"])

    abstention_gaps = [
        {
            "query_id": r["query_id"],
            "coverage_expectation": r["coverage_expectation"],
            "archetypes": r["archetypes"],
            "actual_coverage_status": r["actual_coverage_status"],
        }
        for r in abstention_expected_cases
        if not r["actual_abstention_flag"]
    ]

    ranking_misses_at_1 = [
        {
            "query_id": r["query_id"],
            "canonical_domain": r["canonical_domain"],
            "retrieved_domains": r["retrieved_domains"],
            "first_relevant_rank": r["first_relevant_rank"],
        }
        for r in in_corpus_answerable
        if r["hit_at_1"] < 1.0
    ]

    return {
        "dataset_version": ds.dataset_version,
        "total_queries": len(per_query_records),
        "by_canonical_domain_count": by_domain_counts,
        "by_archetype_count": by_archetype_counts,
        "in_corpus_answerable_count": len(in_corpus_answerable),
        "abstention_expected_count": len(abstention_expected_cases),
        "retrieval_metrics_in_corpus": {
            "recall_at_1": _avg(in_corpus_answerable, "hit_at_1"),
            "recall_at_3": _avg(in_corpus_answerable, "hit_at_3"),
            "recall_at_4": _avg(in_corpus_answerable, "hit_at_4"),
            "mrr": _avg(in_corpus_answerable, "reciprocal_rank"),
            "precision_at_1": _avg(in_corpus_answerable, "precision_at_1"),
            "precision_at_3": _avg(in_corpus_answerable, "precision_at_3"),
        },
        "abstention_metrics": {
            "overall_abstention_recall": round(total_expected_abstained / max(len(abstention_expected_cases), 1), 4),
            "out_of_corpus_abstention_rate": round(ood_abstained / max(len(ood_cases), 1), 4),
            "out_of_corpus_counts": f"{ood_abstained}/{len(ood_cases)}",
            "partial_coverage_abstention_rate": round(partial_abstained / max(len(partial_cases), 1), 4),
            "partial_coverage_counts": f"{partial_abstained}/{len(partial_cases)}",
            "incomplete_facts_abstention_rate": round(incomplete_abstained / max(len(incomplete_cases), 1), 4),
            "incomplete_facts_counts": f"{incomplete_abstained}/{len(incomplete_cases)}",
            "false_abstention_rate_on_answerable": round(false_abstentions / max(len(in_corpus_answerable), 1), 4),
        },
        "citation_correctness_rate": round(citation_integrity_passes / max(len(per_query_records), 1), 4),
        "documented_abstention_gaps": abstention_gaps,
        "documented_top1_ranking_misses": ranking_misses_at_1,
    }


if __name__ == "__main__":
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from app.database import Base
    import app.models  # noqa: F401
    from app.intelligence.source_inventory import summarize_inventory_coverage

    mem_engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(bind=mem_engine)
    MemSession = sessionmaker(bind=mem_engine, future=True)
    session = MemSession()
    try:
        output = {
            "inventory_summary": summarize_inventory_coverage(),
            "evaluation_benchmark": evaluate_retrieval_benchmark(session),
        }
        print(json.dumps(output, indent=2))
    finally:
        session.close()
        mem_engine.dispose()
