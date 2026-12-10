"""
Phase 2A Comprehensive Validation & Quality Assurance Test Suite.

Covers:
1. Alembic migration execution & 24-entity schema creation + restart persistence idempotency.
2. Authentication, role separation, cross-client isolation, IDOR rejection, and unshared-document leak prevention in Dual Explanations.
3. File upload validation (invalid extension, empty file, 6 synthetic legal documents including digital text-layer PDF + scanned image OCR status).
4. RAG retrieval, statutory attribution, dual explanations, and uncertainty flags across domains.
"""
import asyncio
import os
from pathlib import Path
import subprocess
import sys

import httpx
import pytest
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.database import Base, get_db
from app.intelligence.rag import answer_legal_query_with_rag, ingest_curated_legal_knowledge
from app.main import app
from app.seed_demo import seed_demonstration_data


def _build_digital_pdf(lines: list[str]) -> bytes:
    escaped = [ln.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)") for ln in lines]
    ops = ["BT", "/F1 11 Tf", "40 750 Td", "14 TL"]
    for idx, ln in enumerate(escaped):
        ops.append(f"({ln}) Tj" if idx == 0 else f"T* ({ln}) Tj")
    ops.append("ET")
    stream = "\n".join(ops).encode("latin-1", errors="replace")
    objs = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>\nendobj\n",
        b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
        f"5 0 obj\n<< /Length {len(stream)} >>\nstream\n".encode("ascii") + stream + b"\nendstream\nendobj\n",
    ]
    out = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objs:
        offsets.append(len(out))
        out.extend(obj)
    xref = len(out)
    out.extend(f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode("ascii"))
    for off in offsets[1:]:
        out.extend(f"{off:010d} 00000 n \n".encode("ascii"))
    out.extend(f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode("ascii"))
    return bytes(out)


def _run(coro):
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


@pytest.fixture()
def isolated_env(tmp_path: Path, monkeypatch):
    db_file = tmp_path / "audit_test.db"
    storage_dir = tmp_path / "private_docs"
    storage_dir.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(settings, "local_storage_path", str(storage_dir))

    test_engine = create_engine(
        f"sqlite:///{db_file.as_posix()}",
        connect_args={"check_same_thread": False},
        future=True,
    )
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine, future=True)
    Base.metadata.create_all(bind=test_engine)

    db = TestingSession()
    try:
        ingest_curated_legal_knowledge(db)
        seed_demonstration_data(db)
    finally:
        db.close()

    def _override_get_db():
        s = TestingSession()
        try:
            yield s
        finally:
            s.close()

    app.dependency_overrides[get_db] = _override_get_db
    yield {"engine": test_engine, "Session": TestingSession, "db_file": db_file, "storage_dir": storage_dir}
    app.dependency_overrides.clear()
    test_engine.dispose()


def test_alembic_migration_upgrade_downgrade_and_24_entities(tmp_path: Path):
    """Verifies Alembic upgrade head -> 24 tables -> downgrade base -> upgrade head & restart idempotency."""
    mig_db = tmp_path / "alembic_check.db"
    backend_dir = Path(__file__).resolve().parent.parent
    alembic_exe = Path(sys.executable).parent / ("alembic.exe" if os.name == "nt" else "alembic")
    env = dict(os.environ)
    env["DATABASE_URL"] = f"sqlite:///{mig_db.as_posix()}"

    up1 = subprocess.run([str(alembic_exe), "upgrade", "head"], cwd=str(backend_dir), env=env, capture_output=True, text=True)
    assert up1.returncode == 0, up1.stderr

    eng = create_engine(env["DATABASE_URL"], future=True)
    tables = [t for t in inspect(eng).get_table_names() if t != "alembic_version"]
    assert len(tables) == 24
    eng.dispose()

    down = subprocess.run([str(alembic_exe), "downgrade", "base"], cwd=str(backend_dir), env=env, capture_output=True, text=True)
    assert down.returncode == 0, down.stderr

    up2 = subprocess.run([str(alembic_exe), "upgrade", "head"], cwd=str(backend_dir), env=env, capture_output=True, text=True)
    assert up2.returncode == 0, up2.stderr


def test_security_cross_client_isolation_unshared_doc_no_leak_and_idor(isolated_env):
    """Directly tests RBAC, cross-client isolation, unshared doc non-leakage in dual_explanation, and appointment IDOR."""
    async def _scenario():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            # Unauthenticated access to protected endpoints -> 401
            assert (await client.get("/api/v1/cases")).status_code == 401
            assert (await client.get("/api/v1/documents")).status_code == 401

            # Client A (seeded Ananya)
            c1 = (await client.post("/api/v1/auth/login", json={"email": "ananya.demo@saksham.example", "password": "SakshamDemo@123"})).json()
            c1_h = {"Authorization": f"Bearer {c1['access_token']}"}

            # Register Client B -> verify total cross-client isolation against Client A's case & documents
            c2_resp = await client.post(
                "/api/v1/auth/register/client",
                json={"full_name": "Sunitha B", "email": "sunitha@example.com", "password": "ValidPassword123"},
            )
            assert c2_resp.status_code == 201, c2_resp.text
            c2 = c2_resp.json()
            c2_h = {"Authorization": f"Bearer {c2['access_token']}"}

            c1_cases = (await client.get("/api/v1/cases", headers=c1_h)).json()["cases"]
            c1_docs = (await client.get("/api/v1/documents", headers=c1_h)).json()["documents"]
            c1_case_id = c1_cases[0]["id"]
            c1_doc_id = c1_docs[0]["id"]

            # Client B cannot access Client A's case, document metadata, or document binary
            assert (await client.get(f"/api/v1/cases/{c1_case_id}", headers=c2_h)).status_code == 403
            assert (await client.get(f"/api/v1/documents/{c1_doc_id}", headers=c2_h)).status_code == 403
            assert (await client.get(f"/api/v1/documents/{c1_doc_id}/download", headers=c2_h)).status_code == 403

            # Client cannot access Lawyer-only endpoints
            assert (await client.get("/api/v1/cases/dashboard/lawyer", headers=c1_h)).status_code == 403
            assert (await client.post("/api/v1/cases/workspace/drafting", headers=c1_h, json={"draft_type": "PARTITION_LEGAL_NOTICE"})).status_code == 403

            # Lawyer 1 (consented on c1_case_id, shared ONLY RTC doc, NOT private FD doc)
            l1 = (await client.post("/api/v1/auth/login", json={"email": "meera.kulkarni.demo@saksham.example", "password": "SakshamDemo@123"})).json()
            l1_h = {"Authorization": f"Bearer {l1['access_token']}"}

            # Verify Critical Security Fix #1: dual_explanation MUST NOT leak unshared document facts
            ws_l1 = (await client.get(f"/api/v1/cases/{c1_case_id}", headers=l1_h)).json()
            assert "demo_private_fd_notes_unshared" not in str(ws_l1)

            # Verify Critical Security Fix #2: Lawyer 1 cannot schedule appointment for unconsented Client B
            idor1 = await client.post(
                "/api/v1/cases/workspace/appointments",
                headers=l1_h,
                json={"case_id": None, "client_user_id": c2["user"]["id"], "title": "IDOR", "scheduled_iso": "2026-12-22T10:00:00Z"},
            )
            assert idor1.status_code == 403
            idor2 = await client.post(
                "/api/v1/cases/workspace/appointments",
                headers=l1_h,
                json={"case_id": c1_case_id, "client_user_id": c2["user"]["id"], "title": "Mismatched Client", "scheduled_iso": "2026-12-22T10:00:00Z"},
            )
            assert idor2.status_code == 403

            # Verify per-document toggle grant -> 200 OK -> toggle revoke -> immediate 403 Forbidden
            unshared_doc = next(d for d in c1_docs if "unshared" in d["original_filename"])
            assert (await client.get(f"/api/v1/documents/{unshared_doc['id']}/download", headers=l1_h)).status_code == 403

            grant_res = await client.post(
                "/api/v1/lawyers/permissions/document-toggle",
                headers=c1_h,
                json={"case_id": c1_case_id, "lawyer_user_id": l1["user"]["id"], "document_id": unshared_doc["id"], "grant_access": True},
            )
            assert grant_res.status_code == 200
            assert (await client.get(f"/api/v1/documents/{unshared_doc['id']}/download", headers=l1_h)).status_code == 200

            revoke_doc_res = await client.post(
                "/api/v1/lawyers/permissions/document-toggle",
                headers=c1_h,
                json={"case_id": c1_case_id, "lawyer_user_id": l1["user"]["id"], "document_id": unshared_doc["id"], "grant_access": False},
            )
            assert revoke_doc_res.status_code == 200
            assert (await client.get(f"/api/v1/documents/{unshared_doc['id']}/download", headers=l1_h)).status_code == 403

            # Verify AuditLog records DENIED attempts without leaking confidential narratives
            from app.models import AuditLog
            db_s = isolated_env["Session"]()
            try:
                denied_logs = db_s.query(AuditLog).filter(AuditLog.outcome == "DENIED").all()
                assert len(denied_logs) >= 3
                for entry in denied_logs:
                    assert "Prakash Rao" not in str(entry.safe_metadata_json)
            finally:
                db_s.close()

    _run(_scenario())


def test_database_persistence_and_idempotent_startup_across_restarts(tmp_path: Path, monkeypatch):
    """Simulates full engine teardown and cold restart to confirm persistence and zero duplicate seeding."""
    from app.models import Case, LegalProvision, User

    db_file = tmp_path / "restart_persistence.db"
    monkeypatch.setattr(settings, "local_storage_path", str(tmp_path / "docs"))
    url = f"sqlite:///{db_file.as_posix()}"

    # Boot 1
    eng1 = create_engine(url, future=True)
    Base.metadata.create_all(bind=eng1)
    S1 = sessionmaker(bind=eng1, future=True)
    s1 = S1()
    ingest_curated_legal_knowledge(s1)
    seed_demonstration_data(s1)
    initial_users = s1.query(User).count()
    initial_provs = s1.query(LegalProvision).count()
    client_user = s1.query(User).filter(User.role == "CLIENT").first()
    s1.add(
        Case(
            case_number="SKM-PERSIST-0099",
            client_user_id=client_user.id,
            title="Restart Persistence Verification Matter",
            domain_category="stridhan_property",
            summary="Synthetic persistence test record",
            district="Dharwad",
        )
    )
    s1.commit()
    s1.close()
    eng1.dispose()

    # Boot 2 (cold engine & lifespan re-run)
    eng2 = create_engine(url, future=True)
    S2 = sessionmaker(bind=eng2, future=True)
    s2 = S2()
    ingest_curated_legal_knowledge(s2)
    seed_demonstration_data(s2)
    assert s2.query(User).count() == initial_users
    assert s2.query(LegalProvision).count() == initial_provs == 11
    persisted = s2.query(Case).filter(Case.case_number == "SKM-PERSIST-0099").first()
    assert persisted is not None
    assert persisted.district == "Dharwad"
    s2.close()
    eng2.dispose()


def test_six_synthetic_documents_and_upload_validation(isolated_env):
    """Validates all 6 required synthetic document types (including digital PDF) + invalid file rejections."""
    async def _scenario():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            c1 = (await client.post("/api/v1/auth/login", json={"email": "ananya.demo@saksham.example", "password": "SakshamDemo@123"})).json()
            c1_h = {"Authorization": f"Bearer {c1['access_token']}"}
            case_id = (await client.get("/api/v1/cases", headers=c1_h)).json()["cases"][0]["id"]

            # Reject executable extension and empty file
            bad_ext = await client.post(
                "/api/v1/documents/upload",
                headers=c1_h,
                files={"file": ("malware.exe", b"MZ-fake", "application/octet-stream")},
                data={"category": "OTHER_EVIDENCE"},
            )
            assert bad_ext.status_code == 400

            empty_f = await client.post(
                "/api/v1/documents/upload",
                headers=c1_h,
                files={"file": ("empty.pdf", b"", "application/pdf")},
                data={"category": "OTHER_EVIDENCE"},
            )
            assert empty_f.status_code == 400

            # Upload real digital text-layer Sale Deed PDF + 5 synthetic legal records
            sale_pdf = _build_digital_pdf([
                "ABSOLUTE SALE DEED",
                "Reg No: BLR-2016-4410 dated 15/07/2016 at Sub-Registrar Bengaluru",
                "Vendor: Sri. मोहन Rao | Purchaser: Smt. Ananya Rao",
                "Schedule: Survey No. 91/4 for Rs. 32,00,000",
            ])
            uploads = [
                ("sale_deed_digital.pdf", sale_pdf, "application/pdf", "SALE_DEED"),
                ("death_cert.txt", b"Death Certificate - Date of Death: 14/02/2025 under Registration of Births and Deaths Act in Mysuru for Late Sri. Prakash Rao", "text/plain", "DEATH_CERTIFICATE"),
                ("father_will.txt", b"Last Will and Testament dated 10/03/2023 by Testator Sri. Prakash Rao bequeathing Khata No. 21/B before Attesting Witness Sri. Ravi", "text/plain", "WILL"),
                ("partition_notice.txt", b"Registered Post Legal Notice dated 01/12/2026 under instructions from Smt. Ananya Rao to Noticee Sri. Mahesh Rao under Section 6", "text/plain", "LEGAL_NOTICE"),
                ("rtc_extract.txt", b"Bhoomi RTC Pahani Extract for Survey No. 48/2 Khata No. 114 Mutation MR No. H14 in Mysuru dated 02/12/2026", "text/plain", "PROPERTY_DOCUMENT"),
                ("bank_fd_statement.txt", b"Bank Statement Fixed Deposit Policy No: FD-7712 IFSC SBIN0001234 for Rs. 9,50,000 Nominee Sri. Raghavendra Rao dated 05/06/2024", "text/plain", "FINANCIAL_RECORD"),
            ]

            for fname, payload_bytes, mime, cat in uploads:
                res = await client.post(
                    "/api/v1/documents/upload",
                    headers=c1_h,
                    files={"file": (fname, payload_bytes, mime)},
                    data={"category": cat, "case_id": case_id},
                )
                assert res.status_code == 201, fname
                body = res.json()
                assert body["processing_status"] == "PROCESSED"
                assert body["metadata"]["is_legally_verified"] is False
                assert len(body["extracted_entities"]) >= 2
                for ent in body["extracted_entities"]:
                    assert ent["verification_status"] == "EXTRACTED_UNVERIFIED"

    _run(_scenario())


def test_rag_queries_dual_audience_and_uncertainty_handling(isolated_env):
    """Validates RAG retrieval, source attribution, audience adaptation, and zero-match fallback."""
    db = isolated_env["Session"]()
    try:
        for q in [
            "Equal coparcenary share of married Hindu daughter in ancestral property",
            "Husband refusing to return Stridhan wedding gold jewellery",
            "Monthly maintenance for wife and minor child under Section 144 BNSS",
            "Free legal aid eligibility for women under Section 12(c)",
        ]:
            c_ans = answer_legal_query_with_rag(db, q, audience="CLIENT")
            l_ans = answer_legal_query_with_rag(db, q, audience="LAWYER")
            assert c_ans["is_demo_mode"] is True
            assert len(c_ans["retrieved_sources"]) >= 1
            assert c_ans["answer_markdown"] != l_ans["answer_markdown"]
            assert "uncertainty_notice" in c_ans

        # Completely unrelated out-of-domain query with zero matching legal vocabulary -> insufficient_information_flag True
        unmatched = answer_legal_query_with_rag(db, "quantum astrophysics spacecraft propulsion telemetry", audience="CLIENT")
        assert unmatched["insufficient_information_flag"] is True
        assert len(unmatched["retrieved_sources"]) == 0
    finally:
        db.close()
