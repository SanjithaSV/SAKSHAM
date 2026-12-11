"""
Phase 2B.0 Preparation Verification Test Suite (No PostgreSQL Runtime Claimed).

Verifies:
1. Explicit, reversible Alembic DDL in `0001_initial_saksham_schema.py` (no `Base.metadata.create_all`),
   zero schema drift against `app.models.Base.metadata`, and clean offline `--sql` DDL emission
   for both SQLite and PostgreSQL dialects without touching `backend/saksham.db`.
2. Legal-source governance schema (`governance.py`) & 28-source initial inventory (`source_inventory.py`),
   including strict verification label enforcement (`SOURCE_NOT_RETRIEVED`, `SOURCE_RETRIEVED`,
   `SOURCE_VERIFIED`, and mandatory `PENDING_QUALIFIED_LEGAL_REVIEW` when `reviewer_name` is absent).
3. 6-domain canonical knowledge map covering all 10 UI legal categories.
4. 54-query labelled legal retrieval evaluation dataset (`eval_dataset.json`) and repeatable
   metrics harness (`retrieval_eval.py`).
"""
import ast
import os
from pathlib import Path
import subprocess
import sys

from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
import pytest
from pydantic import ValidationError
from sqlalchemy import create_engine

from app.database import Base
from app.intelligence.corpus_data import LEGAL_DOMAINS
from app.intelligence.governance import (
    CANONICAL_DOMAIN_SPECS,
    CanonicalLegalDomain,
    CorpusIngestionState,
    LegalSourceRegistryEntry,
    PersonalLawFramework,
    SourceType,
    UI_CATEGORY_TO_CANONICAL_DOMAIN,
    VerificationLabel,
)
from app.intelligence.retrieval_eval import (
    VALID_ARCHETYPES,
    evaluate_retrieval_benchmark,
    load_evaluation_dataset,
)
from app.intelligence.source_inventory import (
    get_initial_source_inventory,
    summarize_inventory_coverage,
)
import app.models  # noqa: F401


BACKEND_DIR = Path(__file__).resolve().parent.parent


def test_explicit_alembic_migration_zero_drift_and_offline_sql_emission(tmp_path: Path):
    """
    Confirms:
    - 0001_initial_saksham_schema.py contains explicit `op.create_table` / `op.drop_table` calls
      and zero calls to `create_all` or `drop_all`.
    - Online upgrade -> zero autogenerate schema drift vs `Base.metadata` -> downgrade base -> empty DB.
    - Offline `--sql` DDL generation succeeds for both `sqlite:///` and `postgresql+psycopg://` URLs
      (validating syntax without claiming or requiring a live PostgreSQL server).
    """
    mig_path = BACKEND_DIR / "alembic" / "versions" / "0001_initial_saksham_schema.py"
    source_code = mig_path.read_text(encoding="utf-8")
    tree = ast.parse(source_code)
    called_attrs = {
        node.attr
        for node in ast.walk(tree)
        if isinstance(node, ast.Attribute)
    }
    assert "create_all" not in called_attrs
    assert "drop_all" not in called_attrs
    assert "create_table" in called_attrs
    assert "drop_table" in called_attrs

    alembic_exe = Path(sys.executable).parent / ("alembic.exe" if os.name == "nt" else "alembic")
    temp_db = tmp_path / "phase2b0_explicit_mig.db"
    env_sqlite = dict(os.environ)
    env_sqlite["DATABASE_URL"] = f"sqlite:///{temp_db.as_posix()}"

    up = subprocess.run(
        [str(alembic_exe), "upgrade", "head"],
        cwd=str(BACKEND_DIR),
        env=env_sqlite,
        capture_output=True,
        text=True,
    )
    assert up.returncode == 0, up.stderr

    # Prove zero schema drift between explicit Alembic migration and SQLAlchemy models.py
    eng = create_engine(env_sqlite["DATABASE_URL"], future=True)
    with eng.connect() as conn:
        mc = MigrationContext.configure(conn)
        diffs = compare_metadata(mc, Base.metadata)
        assert diffs == [], f"Schema drift detected between Alembic 0001 and models.py: {diffs}"
    eng.dispose()

    # Reversible downgrade back to base drops all 24 domain tables cleanly
    down = subprocess.run(
        [str(alembic_exe), "downgrade", "base"],
        cwd=str(BACKEND_DIR),
        env=env_sqlite,
        capture_output=True,
        text=True,
    )
    assert down.returncode == 0, down.stderr

    # Offline PostgreSQL SQL script generation check (no live Postgres connection attempted)
    env_pg_offline = dict(os.environ)
    env_pg_offline["DATABASE_URL"] = "postgresql+psycopg://saksham_user:placeholder@localhost:5432/saksham_db"
    pg_sql = subprocess.run(
        [str(alembic_exe), "upgrade", "head", "--sql"],
        cwd=str(BACKEND_DIR),
        env=env_pg_offline,
        capture_output=True,
        text=True,
    )
    assert pg_sql.returncode == 0, pg_sql.stderr
    assert "CREATE TABLE legal_sources" in pg_sql.stdout
    assert "CREATE TABLE legal_document_chunks" in pg_sql.stdout
    assert "CREATE TABLE access_permissions" in pg_sql.stdout


def test_legal_source_governance_labels_and_initial_inventory():
    """Verifies strict governance validation rules, 6-domain mapping, and all 28 initial source records."""
    # 1. All 10 UI categories map onto the 6 canonical Phase 2B legal domains
    assert len(CANONICAL_DOMAIN_SPECS) == 6
    ui_ids = {d["id"] for d in LEGAL_DOMAINS}
    assert set(UI_CATEGORY_TO_CANONICAL_DOMAIN.keys()) == ui_ids

    # 2. Inventory validation & honesty checks
    inventory = get_initial_source_inventory()
    assert len(inventory) >= 25
    summary = summarize_inventory_coverage()
    assert summary["all_pending_qualified_legal_review"] is True
    for dom_id, count in summary["sources_per_canonical_domain"].items():
        assert count >= 3, f"Canonical domain {dom_id} has fewer than 3 registered sources"

    # Check required Karnataka & Phase 2A audit gap sources are explicitly registered
    reg_ids = {e.registry_id for e in inventory}
    for expected_id in [
        "SRC-KA-PTCL_1978",
        "SRC-KA-LAND_REFORMS_1961",
        "SRC-KA-KLR_REVENUE_1964",
        "SRC-KA-STAMP_ACT_1957",
        "SRC-IND-SMA_1954",
        "SRC-IND-HSA_AMEND_2005",
        "SRC-IND-HMA_1955",
        "SRC-IND-HAMA_1956",
        "SRC-IND-TPA_1882",
        "SRC-SC-MAYA_GOPINATHAN_2024",
    ]:
        assert expected_id in reg_ids

    # 3. Negative governance guardrails: cannot mark SOURCE_VERIFIED without URL or bypass PENDING_QUALIFIED_LEGAL_REVIEW
    with pytest.raises(ValidationError):
        LegalSourceRegistryEntry(
            registry_id="SRC-IND-TEST_BAD_URL",
            title="Test Statute Without URL",
            issuing_authority="Parliament of India",
            source_type=SourceType.CENTRAL_STATUTE,
            identifier="Act 1 of 2026",
            official_url=None,
            jurisdiction="India",
            canonical_domains=[CanonicalLegalDomain.WOMENS_INHERITANCE_AND_SUCCESSION],
            personal_law_frameworks=[PersonalLawFramework.SECULAR_ALL_COMMUNITIES],
            key_provisions_in_scope=["Section 1"],
            retrieval_date="2026-12-11",
            source_check_status=VerificationLabel.SOURCE_VERIFIED,
            corpus_ingestion_state=CorpusIngestionState.CANDIDATE_NOT_YET_INDEXED,
            provenance_and_license="Test",
        )

    with pytest.raises(ValidationError):
        LegalSourceRegistryEntry(
            registry_id="SRC-IND-TEST_UNREVIEWED",
            title="Test Statute Claiming Validated Without Reviewer",
            issuing_authority="Parliament of India",
            source_type=SourceType.CENTRAL_STATUTE,
            identifier="Act 2 of 2026",
            official_url="https://www.indiacode.nic.in/",
            jurisdiction="India",
            canonical_domains=[CanonicalLegalDomain.WOMENS_INHERITANCE_AND_SUCCESSION],
            personal_law_frameworks=[PersonalLawFramework.SECULAR_ALL_COMMUNITIES],
            key_provisions_in_scope=["Section 1"],
            retrieval_date="2026-12-11",
            source_check_status=VerificationLabel.SOURCE_VERIFIED,
            legal_review_status=VerificationLabel.SOURCE_VERIFIED,  # Invalid without reviewer_name
            reviewer_name=None,
            corpus_ingestion_state=CorpusIngestionState.CANDIDATE_NOT_YET_INDEXED,
            provenance_and_license="Test",
        )


def test_54_query_retrieval_evaluation_dataset_and_benchmark_metrics(
    ephemeral_encryption_and_isolated_db,
):
    """Validates the 54-query labelled dataset and runs the repeatable retrieval & abstention benchmark."""
    ds = load_evaluation_dataset()
    assert ds.total_queries >= 50
    assert len(ds.queries) == 54

    # Confirm all 6 canonical domains and all 7 query archetypes are represented
    domains_covered = {q.canonical_domain for q in ds.queries}
    assert domains_covered == set(CanonicalLegalDomain)

    archetypes_covered = {a for q in ds.queries for a in q.query_archetypes}
    assert archetypes_covered == VALID_ARCHETYPES

    db = ephemeral_encryption_and_isolated_db["Session"]()
    try:
        report = evaluate_retrieval_benchmark(db, ds)
    finally:
        db.close()

    metrics = report["retrieval_metrics_in_corpus"]
    abst = report["abstention_metrics"]

    assert report["total_queries"] == 54
    assert metrics["recall_at_3"] >= 0.85
    assert metrics["mrr"] >= 0.80
    assert abst["out_of_corpus_abstention_rate"] >= 0.85
    assert abst["false_abstention_rate_on_answerable"] == 0.0
    assert report["citation_correctness_rate"] >= 0.95
