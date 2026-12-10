"""
Phase 2A.1 Critical Defect Correction & Stabilisation Regression Suite.

Covers all 8 mandated verification areas:
1. AES-256-GCM authenticated encryption at rest for local document files AND extracted_text in SQLite.
2. Safe handling of missing, invalid, and rotated/mismatched DOCUMENT_ENCRYPTION_KEY (HTTP 503, zero key/plaintext leakage).
3. Controlled, idempotent migration of legacy unencrypted files and plaintext extracted_text records.
4. Authoritative legal citation fix for Maya Gopinathan v. Anoop S.B. (2024 INSC 334, zero instances of 2024 INSC 343).
5. Provider-aware embedding space management (provider, model, dimensions tracking, mismatch rejection, automatic re-indexing across 82-d and 1536-d, and missing-embedding handling).
6. RAG Wills retrieval ranking fix & out-of-corpus / partial-coverage statutory abstention (Karnataka PTCL Act 1978, Special Marriage Act 1954).
7. Weighted multi-indicator document classification (LEGAL_NOTICE containing Survey No. & Rs. amount NOT misclassified as PROPERTY_DOCUMENT, ambiguity flagging, honest non-OCR notice).
8. Security regressions (SEC-FIX-1 unshared document non-leakage in dual_explanation, SEC-FIX-2 appointment IDOR rejection, revoked lawyer permissions, cross-client isolation, download guards).
"""
import asyncio
import base64
import os
from pathlib import Path

import httpx
import pytest

from app.config import settings
from app.crypto import (
    BINARY_ENVELOPE_MAGIC,
    TEXT_ENVELOPE_PREFIX,
    is_encrypted_document_blob,
    is_encrypted_text,
)
from app.intelligence.evidence_pipeline import classify_document_text_detailed
from app.intelligence.providers import (
    EmbeddingDescriptor,
    EmbeddingSpaceMismatchError,
    compute_validated_chunk_similarity,
    cosine_similarity,
)
from app.intelligence.rag import (
    answer_legal_query_with_rag,
    embedding_provider,
    hybrid_retrieve_provisions,
    reindex_corpus_embeddings,
)
from app.main import app
from app.migrate_encryption import migrate_legacy_unencrypted_records
from app.models import AuditLog, Document, LegalDocumentChunk, LegalProvision, LegalSource


def _run(coro):
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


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


def test_encrypted_document_upload_disk_storage_db_ciphertext_and_decryption(
    ephemeral_encryption_and_isolated_db,
):
    """Verifies AES-256-GCM encryption at rest on disk AND in SQLite extracted_text, plus authorized decryption."""
    env = ephemeral_encryption_and_isolated_db

    async def _scenario():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            health = (await client.get("/api/v1/health")).json()
            assert health["storage_security"]["encryption_at_rest_active"] is True
            assert health["storage_security"]["security_mode_code"] == "LOCAL_AES256_GCM"

            c_login = await client.post(
                "/api/v1/auth/login",
                json={"email": "ananya.demo@saksham.example", "password": "SakshamDemo@123"},
            )
            c_h = {"Authorization": f"Bearer {c_login.json()['access_token']}"}

            secret_marker = "CONFIDENTIAL-STRIDHAN-LOCKER-998877"
            pdf_bytes = _build_digital_pdf(
                [
                    "JEWELLERY INVOICE & LOCKER RECEIPT",
                    f"Marker: {secret_marker}",
                    "Dated 18/08/2023 in Bengaluru for Rs. 6,80,000",
                ]
            )
            up = await client.post(
                "/api/v1/documents/upload",
                headers=c_h,
                files={"file": ("locker_receipt.pdf", pdf_bytes, "application/pdf")},
                data={"category": "FINANCIAL_RECORD"},
            )
            assert up.status_code == 201, up.text
            doc_json = up.json()
            doc_id = doc_json["id"]

            # API response to authorized owner decrypts preview cleanly and reports AES-256-GCM status
            assert secret_marker in doc_json["extracted_text_preview"]
            assert TEXT_ENVELOPE_PREFIX not in doc_json["extracted_text_preview"]
            assert doc_json["encryption_at_rest"]["file_encrypted"] is True
            assert doc_json["encryption_at_rest"]["extracted_text_encrypted"] is True

            # Inspect raw SQLite row and raw disk file directly
            db = env["Session"]()
            try:
                raw_doc = db.query(Document).filter(Document.id == doc_id).first()
                assert raw_doc is not None
                assert is_encrypted_text(raw_doc.extracted_text) is True
                assert raw_doc.extracted_text.startswith(TEXT_ENVELOPE_PREFIX)
                assert secret_marker not in raw_doc.extracted_text

                disk_path = Path(env["storage_dir"]) / raw_doc.storage_key
                raw_disk_bytes = disk_path.read_bytes()
                assert is_encrypted_document_blob(raw_disk_bytes) is True
                assert raw_disk_bytes.startswith(BINARY_ENVELOPE_MAGIC)
                assert b"%PDF" not in raw_disk_bytes
                assert secret_marker.encode("ascii") not in raw_disk_bytes
            finally:
                db.close()

            # Authorized binary download decrypts back to exact original PDF bytes
            dl = await client.get(f"/api/v1/documents/{doc_id}/download", headers=c_h)
            assert dl.status_code == 200
            assert dl.content == pdf_bytes

            # Full-text ?q= search matches decrypted text in memory for authorized owner
            search_res = await client.get(
                "/api/v1/documents",
                params={"q": secret_marker},
                headers=c_h,
            )
            assert search_res.status_code == 200
            assert any(d["id"] == doc_id for d in search_res.json()["documents"])

    _run(_scenario())


def test_missing_invalid_and_mismatched_encryption_keys_handled_safely(
    ephemeral_encryption_and_isolated_db, monkeypatch
):
    """Verifies missing, malformed, and wrong 32-byte keys fail closed with HTTP 503 and zero key/ciphertext leaks."""
    env = ephemeral_encryption_and_isolated_db

    async def _scenario():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            c_login = await client.post(
                "/api/v1/auth/login",
                json={"email": "ananya.demo@saksham.example", "password": "SakshamDemo@123"},
            )
            c_h = {"Authorization": f"Bearer {c_login.json()['access_token']}"}

            # Upload 1 valid encrypted document under initial key K1
            payload = b"Sale Deed Reg No: MYS-2020-1122 dated 10/10/2020 Vendor Sri. Ram Purchaser Smt. Ananya"
            up_ok = await client.post(
                "/api/v1/documents/upload",
                headers=c_h,
                files={"file": ("deed_k1.txt", payload, "text/plain")},
                data={"category": "SALE_DEED"},
            )
            assert up_ok.status_code == 201
            doc_id = up_ok.json()["id"]

            # Case A: Missing key ("")
            monkeypatch.setattr(settings, "document_encryption_key", "")
            h_missing = (await client.get("/api/v1/health")).json()
            assert h_missing["storage_security"]["encryption_at_rest_active"] is False
            assert h_missing["storage_security"]["key_status"] == "KEY_MISSING"

            up_missing = await client.post(
                "/api/v1/documents/upload",
                headers=c_h,
                files={"file": ("blocked.txt", b"should not write", "text/plain")},
                data={"category": "OTHER_EVIDENCE"},
            )
            assert up_missing.status_code == 503

            dl_missing = await client.get(f"/api/v1/documents/{doc_id}/download", headers=c_h)
            assert dl_missing.status_code == 503

            # Listing documents still works without crashing AND never exposes raw ciphertext
            list_missing = await client.get("/api/v1/documents", headers=c_h)
            assert list_missing.status_code == 200
            listed_doc = next(d for d in list_missing.json()["documents"] if d["id"] == doc_id)
            assert listed_doc["extracted_text_preview"] is None
            assert listed_doc["encryption_at_rest"]["decryption_status"] == "KEY_MISSING"

            # Case B: Invalid / malformed key string
            bad_secret = "not-a-valid-32-byte-aes-key-value"
            monkeypatch.setattr(settings, "document_encryption_key", bad_secret)
            h_invalid = (await client.get("/api/v1/health")).json()
            assert h_invalid["storage_security"]["encryption_at_rest_active"] is False
            assert h_invalid["storage_security"]["key_status"] == "KEY_INVALID"

            up_invalid = await client.post(
                "/api/v1/documents/upload",
                headers=c_h,
                files={"file": ("blocked2.txt", b"should not write", "text/plain")},
                data={"category": "OTHER_EVIDENCE"},
            )
            assert up_invalid.status_code == 503
            assert bad_secret not in up_invalid.text

            # Case C: Rotated / wrong 32-byte key (GCM tag authentication failure -> HTTP 503)
            wrong_valid_key = base64.urlsafe_b64encode(os.urandom(32)).decode("ascii")
            monkeypatch.setattr(settings, "document_encryption_key", wrong_valid_key)
            dl_wrong = await client.get(f"/api/v1/documents/{doc_id}/download", headers=c_h)
            assert dl_wrong.status_code == 503
            assert wrong_valid_key not in dl_wrong.text

            # Verify audit logs recorded ERROR events without leaking any key material
            db = env["Session"]()
            try:
                err_logs = db.query(AuditLog).filter(AuditLog.outcome == "ERROR").all()
                assert len(err_logs) >= 3
                serialized_logs = str([e.safe_metadata_json for e in err_logs])
                assert bad_secret not in serialized_logs
                assert wrong_valid_key not in serialized_logs
            finally:
                db.close()

    _run(_scenario())


def test_controlled_legacy_unencrypted_migration_preserves_data(
    ephemeral_encryption_and_isolated_db,
):
    """Verifies legacy plaintext disk files and plaintext extracted_text rows migrate non-destructively to AES-256-GCM."""
    env = ephemeral_encryption_and_isolated_db
    db = env["Session"]()
    try:
        sample_doc = db.query(Document).first()
        assert sample_doc is not None
        legacy_storage_key = "legacy_unencrypted_rtc.txt"
        legacy_bytes = b"Legacy Plaintext RTC Extract for Survey No. 19/3 in Mysuru"
        legacy_text = legacy_bytes.decode("utf-8")

        legacy_path = Path(env["storage_dir"]) / legacy_storage_key
        legacy_path.write_bytes(legacy_bytes)

        legacy_doc = Document(
            owner_user_id=sample_doc.owner_user_id,
            case_id=sample_doc.case_id,
            original_filename="legacy_unencrypted_rtc.txt",
            storage_key=legacy_storage_key,
            mime_type="text/plain",
            file_size_bytes=len(legacy_bytes),
            sha256_hash="0" * 64,
            category="PROPERTY_DOCUMENT",
            processing_status="PROCESSED",
            extracted_text=legacy_text,
            is_demo=False,
        )
        db.add(legacy_doc)
        db.commit()
        legacy_id = legacy_doc.id

        # Run controlled migration
        report1 = migrate_legacy_unencrypted_records(db)
        assert report1["migrated"] is True
        assert report1["files_encrypted"] >= 1
        assert report1["texts_encrypted"] >= 1

        db.refresh(legacy_doc)
        assert is_encrypted_text(legacy_doc.extracted_text) is True
        assert "Survey No. 19/3" not in legacy_doc.extracted_text
        assert is_encrypted_document_blob(legacy_path.read_bytes()) is True
        assert b"Survey No. 19/3" not in legacy_path.read_bytes()

        # Idempotent second run migrates 0 records
        report2 = migrate_legacy_unencrypted_records(db)
        assert report2["files_encrypted"] == 0
        assert report2["texts_encrypted"] == 0
    finally:
        db.close()

    # Confirm migrated legacy record downloads identically over the authenticated API
    async def _check_download():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            c_login = await client.post(
                "/api/v1/auth/login",
                json={"email": "ananya.demo@saksham.example", "password": "SakshamDemo@123"},
            )
            c_h = {"Authorization": f"Bearer {c_login.json()['access_token']}"}
            dl = await client.get(f"/api/v1/documents/{legacy_id}/download", headers=c_h)
            assert dl.status_code == 200
            assert dl.content == b"Legacy Plaintext RTC Extract for Survey No. 19/3 in Mysuru"

    _run(_check_download())


def test_maya_gopinathan_legal_citation_corrected_to_2024_insc_334(
    ephemeral_encryption_and_isolated_db,
):
    """Verifies Maya Gopinathan v. Anoop S.B. uses 2024 INSC 334 everywhere and 2024 INSC 343 is completely absent."""
    db = ephemeral_encryption_and_isolated_db["Session"]()
    try:
        sources = db.query(LegalSource).all()
        provisions = db.query(LegalProvision).all()
        chunks = db.query(LegalDocumentChunk).all()

        for s in sources:
            blob = f"{s.title} {s.version_or_amendment_note}"
            assert "2024 INSC 343" not in blob

        for p in provisions:
            blob = f"{p.section_or_citation} {p.heading} {p.plain_language_explanation} {p.legal_text_or_principle}"
            assert "2024 INSC 343" not in blob

        for c in chunks:
            assert "2024 INSC 343" not in c.content

        stridhan_prov = (
            db.query(LegalProvision)
            .filter(LegalProvision.domain_category == "stridhan_property")
            .first()
        )
        assert stridhan_prov is not None
        assert "2024 INSC 334" in stridhan_prov.section_or_citation
        assert "2024 INSC 334" in stridhan_prov.legal_text_or_principle
        assert "2024 INSC 334" in stridhan_prov.legal_source.title
    finally:
        db.close()


def test_provider_aware_embedding_compatibility_reindexing_and_missing_vectors(
    ephemeral_encryption_and_isolated_db, monkeypatch
):
    """Verifies provider/model/dimension tracking, mismatch rejection, 82-d -> 1536-d re-indexing, and missing-vector safety."""
    db = ephemeral_encryption_and_isolated_db["Session"]()
    try:
        chunks = db.query(LegalDocumentChunk).all()
        assert len(chunks) == 22
        for c in chunks:
            meta = c.metadata_json or {}
            assert meta["embedding_provider"] == "local-domain-bow"
            assert meta["embedding_model"] == "saksham-legal-vocab-82-v1"
            assert meta["embedding_dimensions"] == 82
            assert len(c.embedding_vector) == 82

        # 1. Incompatible dimensions MUST raise EmbeddingSpaceMismatchError (never silently return 0.0)
        with pytest.raises(EmbeddingSpaceMismatchError):
            cosine_similarity([0.1] * 82, [0.1] * 1536)

        # 2. Same dimensions but different provider/model MUST also raise EmbeddingSpaceMismatchError
        fake_desc = EmbeddingDescriptor(provider="other-provider", model="other-82d", dimensions=82)
        with pytest.raises(EmbeddingSpaceMismatchError):
            compute_validated_chunk_similarity(
                [0.1] * 82,
                fake_desc,
                chunks[0].embedding_vector,
                chunks[0].metadata_json,
            )

        # 3. Missing chunk embedding returns None safely (never crashes or compares garbage)
        active_desc = embedding_provider.describe_active_space()
        assert (
            compute_validated_chunk_similarity(
                [0.1] * 82, active_desc, None, chunks[0].metadata_json
            )
            is None
        )

        # 4. Simulate switching to a 1536-dimensional OpenAI embedding provider and verify automatic re-indexing
        openai_desc = EmbeddingDescriptor(
            provider="openai", model="text-embedding-3-small", dimensions=1536
        )

        def _mock_describe():
            return openai_desc

        def _mock_embed_with_meta(text: str):
            # Deterministic synthetic 1536-d vector encoding keyword signal for test verification
            tl = (text or "").lower()
            vec = [0.001] * 1536
            if "will" in tl or "testamentary" in tl or "section 63" in tl:
                vec[0] = 0.95
            if "stridhan" in tl or "jewellery" in tl:
                vec[1] = 0.95
            return vec, openai_desc

        monkeypatch.setattr(embedding_provider, "describe_active_space", _mock_describe)
        monkeypatch.setattr(embedding_provider, "embed_with_metadata", _mock_embed_with_meta)

        # Trigger retrieval -> should detect 82-d vs 1536-d space mismatch and re-index all 22 chunks cleanly
        results = hybrid_retrieve_provisions(
            db, "Father died leaving an unregistered Will under Section 63", top_k=3
        )
        assert len(results) >= 1
        assert results[0]["domain_category"] == "wills_testamentary"

        reindexed_chunks = db.query(LegalDocumentChunk).all()
        for rc in reindexed_chunks:
            assert len(rc.embedding_vector) == 1536
            assert rc.metadata_json["embedding_provider"] == "openai"
            assert rc.metadata_json["embedding_model"] == "text-embedding-3-small"
            assert rc.metadata_json["embedding_dimensions"] == 1536

        # 5. Clear one chunk's vector -> controlled reindex repairs missing embedding
        reindexed_chunks[0].embedding_vector = None
        db.commit()
        summary = reindex_corpus_embeddings(db)
        assert summary["chunks_updated"] == 1
        db.refresh(reindexed_chunks[0])
        assert len(reindexed_chunks[0].embedding_vector) == 1536
    finally:
        db.close()


def test_rag_wills_ranking_intent_separation_and_out_of_corpus_abstention(
    ephemeral_encryption_and_isolated_db,
):
    """
    Verifies:
    - Wills execution / testamentary succession query ranks ISA Sec 59/61/63 #1 (fixing Phase 2A defect).
    - Intestate self-acquired vs ancestral coparcenary vs unregistered release deed distinguish properly.
    - Unindexed Karnataka statutes (Karnataka PTCL Act 1978) flag MISSING_SOURCE + insufficient_information_flag=True.
    - Partial cross-references (Special Marriage Act 1954) flag PARTIAL_COVERAGE + insufficient_information_flag=True.
    """
    db = ephemeral_encryption_and_isolated_db["Session"]()
    try:
        # 1. Exact Phase 2A audit Wills query -> MUST rank wills_testamentary #1
        wills_q = (
            "My brother suddenly produced an unregistered Will claiming our father left everything "
            "only to him under questionable circumstances."
        )
        wills_ans = answer_legal_query_with_rag(db, wills_q, audience="CLIENT")
        assert len(wills_ans["retrieved_sources"]) >= 1
        assert wills_ans["retrieved_sources"][0]["domain_category"] == "wills_testamentary"
        assert "Indian Succession Act" in wills_ans["retrieved_sources"][0]["section_or_citation"]

        # 2. Ancestral coparcenary query -> ranks HSA Section 6 #1
        coparcenary_res = hybrid_retrieve_provisions(
            db,
            "My brothers say as a married daughter I have no coparcenary share in ancestral HUF property",
            top_k=3,
        )
        assert coparcenary_res[0]["domain_category"] == "inheritance_succession"
        assert "Section 6" in coparcenary_res[0]["section_or_citation"]

        # 3. Intestate self-acquired property without a will -> ranks HSA Section 8 #1
        intestate_res = hybrid_retrieve_provisions(
            db,
            "Father died intestate without a will leaving self-acquired house purchased from his salary",
            top_k=3,
        )
        assert intestate_res[0]["domain_category"] == "ancestral_self_acquired"
        assert "Sections 8" in intestate_res[0]["section_or_citation"]

        # 4. Unregistered release / partition paper -> ranks Registration Act Section 17 & 49 #1
        partition_res = hybrid_retrieve_provisions(
            db,
            "Relatives made me sign an unregistered release relinquishment paper on stamp paper to give up my share",
            top_k=3,
        )
        assert partition_res[0]["domain_category"] == "joint_ownership_partition"
        assert "Registration Act" in partition_res[0]["section_or_citation"]

        # 5. Out-of-corpus Karnataka statute -> Karnataka PTCL Act, 1978
        ptcl_q = (
            "Can SC/ST granted land sold without government permission be restored to the daughter "
            "under the Karnataka PTCL Act, 1978?"
        )
        ptcl_ans = answer_legal_query_with_rag(db, ptcl_q, audience="CLIENT")
        assert ptcl_ans["insufficient_information_flag"] is True
        assert ptcl_ans["corpus_coverage"]["coverage_status"] == "MISSING_SOURCE"
        assert any("PTCL" in s for s in ptcl_ans["corpus_coverage"]["missing_sources"])
        assert "does **not** yet contain authoritative" in ptcl_ans["answer_markdown"]

        # 6. Partial cross-reference -> Special Marriage Act, 1954
        sma_q = "How does inheritance work for two Hindus married under the Special Marriage Act, 1954?"
        sma_ans = answer_legal_query_with_rag(db, sma_q, audience="LAWYER")
        assert sma_ans["insufficient_information_flag"] is True
        assert sma_ans["corpus_coverage"]["coverage_status"] == "PARTIAL_COVERAGE"
        assert any("Special Marriage Act" in s for s in sma_ans["corpus_coverage"]["partial_sources"])
    finally:
        db.close()


def test_document_classification_hierarchy_ambiguity_and_honest_ocr_notice(
    ephemeral_encryption_and_isolated_db,
):
    """
    Verifies:
    - LEGAL_NOTICE mentioning Survey No. and Rs. amount classifies as LEGAL_NOTICE (fixing Phase 2A defect).
    - Supporting indicators and candidate scores are inspectable.
    - Genuinely ambiguous multi-type text sets is_ambiguous=True.
    - Scanned image / blank PDF reports OCR_REQUIRED without claiming OCR is active.
    """
    # 1. Direct classifier regression test for LEGAL_NOTICE mentioning Survey No.
    notice_text = (
        "REGISTERED POST A.D. LEGAL NOTICE\n"
        "Under instructions from my client Smt. Ananya Rao, notice is hereby given to Noticee Sri. Mahesh Rao "
        "calling upon you within 15 days to partition ancestral agricultural land bearing Survey No. 77/1 and "
        "Khata No. 18 valued at Rs. 45,00,000 failing which civil suit will be instituted."
    )
    cls_res = classify_document_text_detailed("notice_letter.txt", notice_text, "OTHER_EVIDENCE")
    assert cls_res["inferred_type"] == "LEGAL_NOTICE"
    assert cls_res["is_ambiguous"] is False
    assert "legal notice" in cls_res["supporting_indicators"]
    assert cls_res["candidate_scores"]["LEGAL_NOTICE"] > cls_res["candidate_scores"].get("PROPERTY_DOCUMENT", 0)

    # 2. Ambiguous document containing equal primary indicators for WILL and SALE_DEED
    ambig_text = (
        "Document referencing a Last Will and Testament by Testator alongside a Sale Deed between Vendor and Purchaser."
    )
    ambig_res = classify_document_text_detailed("mixed_annexure.txt", ambig_text, "OTHER_EVIDENCE")
    assert ambig_res["is_ambiguous"] is True
    assert len(ambig_res["ambiguous_candidates"]) == 2

    # 3. End-to-end API upload check for LEGAL_NOTICE with Survey No. + PNG OCR honesty notice
    async def _api_check():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            c_login = await client.post(
                "/api/v1/auth/login",
                json={"email": "ananya.demo@saksham.example", "password": "SakshamDemo@123"},
            )
            c_h = {"Authorization": f"Bearer {c_login.json()['access_token']}"}

            up_notice = await client.post(
                "/api/v1/documents/upload",
                headers=c_h,
                files={"file": ("advocate_notice.txt", notice_text.encode("utf-8"), "text/plain")},
                data={"category": "LEGAL_NOTICE"},
            )
            assert up_notice.status_code == 201
            meta = up_notice.json()["metadata"]
            assert meta["inferred_document_type"] == "LEGAL_NOTICE"
            assert meta["is_ambiguous_classification"] is False
            assert len(meta["supporting_indicators"]) >= 2

            # Upload synthetic PNG image -> must flag OCR_REQUIRED and explicitly state OCR is NOT enabled
            png_stub = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" + (b"\x00" * 32)
            up_img = await client.post(
                "/api/v1/documents/upload",
                headers=c_h,
                files={"file": ("scanned_rtc_photo.png", png_stub, "image/png")},
                data={"category": "PROPERTY_DOCUMENT"},
            )
            assert up_img.status_code == 201
            img_body = up_img.json()
            assert img_body["processing_status"] == "OCR_REQUIRED"
            assert "OCR is not currently enabled" in img_body["extraction_notice"]

    _run(_api_check())


def test_phase2a_security_fixes_regression_with_synthetic_data(
    ephemeral_encryption_and_isolated_db,
):
    """
    Re-verifies all 5 mandated security regression invariants under encrypted storage:
    1. Unshared document facts never leak in lawyer dual_explanation.
    2. Revoked lawyer permissions immediately block case & document access.
    3. Appointment scheduling requires a matching authorised case (blocks IDOR).
    4. Cross-client access remains blocked.
    5. Document download permissions remain strictly enforced.
    """
    async def _scenario():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            # Register synthetic Client X, Client Y, and Lawyer L
            cx = (
                await client.post(
                    "/api/v1/auth/register/client",
                    json={"full_name": "Deepa Shetty", "email": "deepa.sec@example.com", "password": "SafePassword123"},
                )
            ).json()
            cx_h = {"Authorization": f"Bearer {cx['access_token']}"}

            cy = (
                await client.post(
                    "/api/v1/auth/register/client",
                    json={"full_name": "Rekha Nair", "email": "rekha.sec@example.com", "password": "SafePassword123"},
                )
            ).json()
            cy_h = {"Authorization": f"Bearer {cy['access_token']}"}

            lw = (
                await client.post(
                    "/api/v1/auth/register/lawyer",
                    json={
                        "full_name": "Adv. Priya Rao",
                        "email": "priya.adv@example.com",
                        "password": "SafePassword123",
                        "bar_council_number": "KAR/9911/2020",
                        "office_city": "Mangaluru",
                    },
                )
            ).json()
            lw_h = {"Authorization": f"Bearer {lw['access_token']}"}
            lw_id = lw["user"]["id"]

            # Client X creates case and uploads 1 shared doc + 1 private unshared doc
            case_x = (
                await client.post(
                    "/api/v1/cases",
                    headers=cx_h,
                    json={
                        "title": "Mangaluru Ancestral House Share",
                        "domain_category": "inheritance_succession",
                        "summary": "Seeking partition of ancestral house in Mangaluru.",
                        "district": "Dakshina Kannada",
                    },
                )
            ).json()
            case_x_id = case_x["id"]

            shared_up = (
                await client.post(
                    "/api/v1/documents/upload",
                    headers=cx_h,
                    files={
                        "file": (
                            "shared_mangaluru_rtc.txt",
                            b"Bhoomi RTC Pahani Survey No. 55/2 in Mangaluru dated 01/11/2025",
                            "text/plain",
                        )
                    },
                    data={"category": "PROPERTY_DOCUMENT", "case_id": case_x_id},
                )
            ).json()

            private_marker = "PRIVATE_UNSHARED_SBI_LOCKER_7744.txt"
            private_up = (
                await client.post(
                    "/api/v1/documents/upload",
                    headers=cx_h,
                    files={
                        "file": (
                            private_marker,
                            b"Bank Statement Fixed Deposit Policy No: SECRET-7744 for Rs. 15,00,000",
                            "text/plain",
                        )
                    },
                    data={"category": "FINANCIAL_RECORD", "case_id": case_x_id},
                )
            ).json()

            # Client X consults Lawyer L sharing ONLY shared_up (NOT private_up)
            creq = (
                await client.post(
                    "/api/v1/lawyers/consultations",
                    headers=cx_h,
                    json={
                        "case_id": case_x_id,
                        "lawyer_user_id": lw_id,
                        "client_message": "Please review the Mangaluru RTC.",
                        "shared_document_ids": [shared_up["id"]],
                        "explicit_consent_confirmed": True,
                    },
                )
            ).json()
            await client.post(
                f"/api/v1/lawyers/consultations/{creq['id']}/respond",
                headers=lw_h,
                json={"decision": "ACCEPTED", "response_note": "Accepted."},
            )

            # 1. Unshared document filename/facts MUST NOT appear anywhere in lawyer case view or dual_explanation
            lw_case = await client.get(f"/api/v1/cases/{case_x_id}", headers=lw_h)
            assert lw_case.status_code == 200
            assert private_marker not in lw_case.text
            assert "SECRET-7744" not in lw_case.text

            # 2. Download permissions: shared -> 200, unshared -> 403
            assert (await client.get(f"/api/v1/documents/{shared_up['id']}/download", headers=lw_h)).status_code == 200
            assert (await client.get(f"/api/v1/documents/{private_up['id']}/download", headers=lw_h)).status_code == 403

            # 3. Cross-client isolation: Client Y blocked from Client X's case & documents
            assert (await client.get(f"/api/v1/cases/{case_x_id}", headers=cy_h)).status_code == 403
            assert (await client.get(f"/api/v1/documents/{shared_up['id']}/download", headers=cy_h)).status_code == 403

            # 4. Appointment scheduling requires matching authorised case (blocks IDOR against Client Y)
            appt_ok = await client.post(
                "/api/v1/cases/workspace/appointments",
                headers=lw_h,
                json={
                    "case_id": case_x_id,
                    "client_user_id": cx["user"]["id"],
                    "title": "Initial Partition Review",
                    "scheduled_iso": "2026-12-28T11:00:00Z",
                },
            )
            assert appt_ok.status_code == 201

            appt_idor = await client.post(
                "/api/v1/cases/workspace/appointments",
                headers=lw_h,
                json={
                    "case_id": case_x_id,
                    "client_user_id": cy["user"]["id"],
                    "title": "Cross-Client Spoof",
                    "scheduled_iso": "2026-12-28T12:00:00Z",
                },
            )
            assert appt_idor.status_code == 403

            # 5. Revoking lawyer permissions immediately blocks case & previously shared document download
            rev = await client.post(
                f"/api/v1/lawyers/permissions/cases/{case_x_id}/revoke",
                headers=cx_h,
                json={"lawyer_user_id": lw_id},
            )
            assert rev.status_code == 200
            assert (await client.get(f"/api/v1/cases/{case_x_id}", headers=lw_h)).status_code == 403
            assert (await client.get(f"/api/v1/documents/{shared_up['id']}/download", headers=lw_h)).status_code == 403

    _run(_scenario())
