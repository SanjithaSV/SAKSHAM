# SAKSHAM — Phase 2A.1 Critical Defect Correction & Stabilisation Report

**Date:** 2026-12-10 · **Baseline:** commit `dcc260b` (Phase 2A audit) · **Backup:** `brain/.../scratch/backup_pre_phase2a_1` (full source, `saksham.db`, `storage/documents`)

Scope: the critical/high-priority defects in `docs/PHASE_2A_AUDIT_REPORT.md`. No corpus expansion, no model fine-tuning, no new client features, no destructive schema migration. All 24 table schemas are unchanged.

---

## 1. Defects Addressed

| # | Defect (from Phase 2A audit) | Status after 2A.1 |
|---|---|---|
| D1 | Local storage wrote raw document bytes; `extracted_text` stored as plaintext in SQLite | **VERIFIED FIXED.** AES-256-GCM for both files and extracted text |
| D2 | *Maya Gopinathan v. Anoop S.B.* cited as `2024 INSC 343` | **VERIFIED FIXED.** Now `2024 INSC 334` in all 3 occurrences; existing DB rows are synced in place |
| D3 | Seeded 82-d embeddings mixed with 1536-d OpenAI embeddings | **VERIFIED FIXED.** Embedding space is tracked per chunk, mismatched comparisons are refused, and re-indexing is controlled |
| D4 | Wills query ranked the wrong provision; weak abstention for out-of-corpus statutes | **VERIFIED FIXED** for the regression queries (intent-aware boosts plus corpus-coverage analysis) |
| D5 | `LEGAL_NOTICE` containing "Survey No." classified as `PROPERTY_DOCUMENT` | **VERIFIED FIXED.** Weighted multi-indicator scoring with an ambiguity flag |
| D6 | Re-verify SEC-FIX-1 / SEC-FIX-2 and access control | **VERIFIED** with synthetic data while encrypted storage is active |
| D7 | Missing PostgreSQL driver; undocumented SQLite limitations | **PARTIAL (by design).** `psycopg[binary]==3.2.4` added and limitations/plan documented. pgvector SQL retrieval is **not** implemented |

## 2. Source Files Modified

**New:** `backend/app/crypto.py`, `backend/app/migrate_encryption.py`, `backend/tests/conftest.py`, `backend/tests/test_phase2a_1_corrections.py`, this report.

**Backend modified:** `app/config.py`, `app/storage.py`, `app/main.py`, `app/seed_demo.py`, `app/routers/documents.py`, `app/intelligence/corpus_data.py`, `app/intelligence/providers.py`, `app/intelligence/rag.py`, `app/intelligence/evidence_pipeline.py`, `requirements.txt` (`cryptography==44.0.1`, `psycopg[binary]==3.2.4`), `tests/test_saksham_api.py` (now uses the isolated conftest DB and no longer writes to `saksham.db`).

**Frontend modified:** `context/AuthContext.tsx`, `pages/LandingPage.tsx`, `pages/ClientDocumentsPage.tsx`, `pages/ClientCasesPage.tsx`, `pages/LawyerCasesWorkspacePage.tsx`, `pages/LawyerToolsPages.tsx`.

**Docs/config:** `README.md`, `.env.example`.

## 3. Architectural Changes

### 3.1 Encryption at rest (`crypto.py`, `storage.py`, `migrate_encryption.py`)
- **AES-256-GCM** (`cryptography` AESGCM) with a random 96-bit nonce per object.
- **Files:** envelope `SKM1\x01 | key_id | nonce | ciphertext+tag`, with AAD = `key_id` + `storage_key`. Writes are atomic (`.tmp` + `os.replace`).
- **Extracted text:** stored in the existing `documents.extracted_text` column as `ENC:AES256GCM:v1:<key_id>:<b64url>`, with AAD = `key_id` + `document_id`. Because of the AAD, a ciphertext cannot be swapped onto a different row.
- **Key:** `DOCUMENT_ENCRYPTION_KEY` (32 bytes, base64/hex) is loaded only from the environment. The default is empty and the key is never logged. Statuses: `AES256_GCM_READY` / `KEY_MISSING` / `KEY_INVALID`.
- **Fail-closed:** if the key is missing or invalid, upload returns `HTTP 503` and no plaintext is written. Decrypting with the wrong key returns `503` (GCM tag failure). Listing still works and returns no preview text and no ciphertext. Audit events are recorded with `outcome=ERROR` and contain no key material.
- **Legacy records:** `migrate_legacy_unencrypted_records()` runs at startup when a valid key is present, and can also be run manually with `python -m app.migrate_encryption`. It is idempotent and non-destructive. Legacy plaintext files stay readable until they are migrated.
- **Disclosure:** `/api/v1/health` reports `storage_security`. The landing page and My Documents show the actual configured mode, and My Documents shows a warning banner when encryption is inactive.

### 3.2 Provider-aware embeddings (`providers.py`, `rag.py`)
- An `EmbeddingDescriptor(provider, model, dimensions)` is stored in each chunk's `metadata_json`.
- `compute_validated_chunk_similarity` raises `EmbeddingSpaceMismatchError` if the provider, model or dimensions differ. `cosine_similarity` raises on a dimension mismatch. Mismatches are never silently scored as 0.0.
- `reindex_corpus_embeddings(db, force=False)` re-embeds chunks whose space differs from the active provider, or whose embedding is missing.
- If the external embedding API fails, retrieval falls back to **explicit lexical-only scoring** instead of comparing vectors from different spaces.

### 3.3 Retrieval and abstention (`rag.py`, `providers.py`)
- `_compute_legal_intent_boost` separates five intents: Will execution/attestation (ISA s.59/61/63), testamentary succession, coparcenary (HSA s.6), intestate self-acquired property (HSA s.8), and transfer/relinquishment/registration. It also handles negated "will" phrasing ("died intestate", "without a will").
- `analyze_query_corpus_coverage` sorts the statutes named in a query into indexed, `PARTIAL_COVERAGE` (cross-referenced only, e.g. Special Marriage Act) and `MISSING_SOURCE` (e.g. Karnataka PTCL Act 1978, Land Reforms Act, or any generic "<Name> Act" that is not in the corpus). For missing statutes it dampens tangential scores, sets `insufficient_information_flag`, and makes the answer state the gap explicitly. Unfamiliar statute names are **not** blanket-rejected.

### 3.4 Document classification (`evidence_pipeline.py`)
- All 8 rules are scored (primary indicator = 3.0, secondary = 1.0, +0.25 tie-break toward the declared category). Close scores set `is_ambiguous`.
- `supporting_indicators`, `candidate_scores` and `ambiguous_candidates` are exposed in the API and the UI.
- OCR is **not implemented**. Images and blank PDFs get `OCR_REQUIRED` with the notice "OCR is not currently enabled". `.doc/.docx` are stored without text extraction.

## 4. Security Implications
- **Positive:** if the disk or the DB file is copied, it no longer exposes document contents or extracted text. The ciphertext is tamper-evident (GCM tag plus AAD binding). Uploads cannot silently downgrade to plaintext.
- **Residual risks:**
  - The key lives in a process environment variable; there is no KMS/HSM.
  - Only one active key is supported, so rotation needs a manual dual-key re-encryption pass (not built yet).
  - Other sensitive fields are still plaintext in SQLite: entity values, `DocumentMetadata` summaries, case narratives, and messages.
  - The S3 backend relies on SSE-AES256, not client-side GCM.
  - Search over encrypted text decrypts in memory, which is O(n) per user.
- Losing `DOCUMENT_ENCRYPTION_KEY` makes encrypted documents **unrecoverable**. Back the key up separately from the data.

## 5. Tests Executed
- Backend: `pytest -v` (16 tests). It runs outside the sandbox because of a Windows sandbox `asyncio` socketpair limitation. Each test gets an isolated temporary SQLite DB, temporary storage, and a per-test random `os.urandom(32)` key.
- New suite `test_phase2a_1_corrections.py`:
  1. Encrypted upload: disk magic header, no plaintext on disk or in the DB, byte-exact decrypted download, search over decrypted text.
  2. Missing, invalid and wrong keys: 503 responses, health status, no key leakage in responses or audit logs.
  3. Legacy migration, including idempotency and download after migration.
  4. Citation: `2024 INSC 343` absent from sources, provisions and chunks; `334` present.
  5. Embedding spaces: 82-d metadata, mismatch errors, re-indexing after a simulated switch to 1536-d OpenAI, repair of a missing vector.
  6. RAG: Wills query ranks ISA first; coparcenary → HSA s.6; intestate → HSA s.8; release deed → Registration Act; PTCL → `MISSING_SOURCE`; SMA → `PARTIAL_COVERAGE`.
  7. Classification: legal notice with a Survey No.; ambiguous Will + Sale Deed; PNG OCR notice.
  8. Security: unshared document not leaked to the lawyer, download 200/403, cross-client 403, appointment IDOR 403, revocation 403.
- Existing suites re-run: `test_phase2a_audit_suite.py` (5) and `test_saksham_api.py` (3).
- Frontend: `npm run build` (`tsc -b && vite build`).

## 6. Test Results (actual)

| Suite | Result |
|---|---|
| `test_phase2a_1_corrections.py` | **8/8 passed** |
| `test_phase2a_audit_suite.py` | **5/5 passed** (includes Alembic upgrade/downgrade, 24 tables, on SQLite) |
| `test_saksham_api.py` | **3/3 passed** |
| **Total backend** | **16 passed in 34.39 s** |
| TypeScript `tsc -b` | 0 errors |
| Vite production build | Built in 6.39 s (JS 377.51 kB / 99.65 kB gzip) |

Note: the first run of the new suite had 6 failures. All six were mistakes in the test code (wrong field names, constants and message wording), not defects in the implementation. The assertions were corrected to match the actual API contract, and no implementation code was changed to make them pass.

## 7. Remaining Limitations
- **Database:** runtime and tests are SQLite only. PostgreSQL was **not** run, and pgvector SQL retrieval (`<=>`, HNSW) is **not implemented**. The Alembic revision uses `create_all` rather than explicit DDL, and the `vector(1536)` column is fixed and does not follow the active embedding dimension.
- **Retrieval:** improvements are verified only on the regression queries. The corpus is small (11 provisions / 22 chunks) and ranking still relies on heuristic boosts, so this is not a general relevance benchmark.
- **Legal content:** apart from the citation fix, legal content is unchanged. Items marked as needing verification in the Phase 2A report remain unverified.
- **Not integrated:** OCR, `.docx` extraction, OpenNyAI, InLegalBERT.
- **Not tested:** the OpenAI and compatible providers with live credentials (only mocked).
- **Frontend:** browser automation was still unavailable, so the frontend changes are verified by compilation and build only, not by interactive browser testing.

## 8. Recommendations for Phase 2B
1. Stand up PostgreSQL 15 + pgvector (e.g. Docker). Write explicit Alembic migrations, make the vector column dimension match the active embedding descriptor, implement and test SQL ANN retrieval, then retire the in-Python cosine path.
2. Key management: dual-key rotation (`PREVIOUS_DOCUMENT_ENCRYPTION_KEY`), a KMS/Vault option, and field-level encryption for case narratives, messages and extracted entities.
3. Legal knowledge engineering: verify every corpus entry against India Code and official judgments with provenance fields, then expand it with Karnataka statutes (PTCL, Land Reforms, KLR rules) using the coverage analyser as the gap tracker.
4. Build a labelled retrieval evaluation set (≥50 queries across domains) with recall@k/MRR tracked in CI.
5. Add an OCR adapter (Tesseract/IndicOCR for Kannada) behind the existing `OCR_REQUIRED` status.
6. Re-attempt browser end-to-end tests (Playwright) for all 21 routes.
