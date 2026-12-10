# SAKSHAM — PHASE 2A: IMPLEMENTATION AUDIT, VALIDATION AND QUALITY ASSURANCE REPORT

**Audit Date:** 10 December 2026  
**Workspace Audited:** `e:\SAKHSAM`  
**Audit Scope:** Full-stack code inspection, database & migration verification, RBAC/IDOR & storage security testing, statutory & case-law citation verification, empirical RAG & synthetic document-processing benchmarks, frontend route/code/build verification, and automated QA execution.

### Classification Taxonomy Used Throughout This Report
- **`VERIFIED`** — Implemented, empirically executed, and confirmed accurate against specification.
- **`FUNCTIONAL BUT LIMITED`** — Works end-to-end in tested scenarios, but relies on deterministic heuristics, narrow coverage, or non-production constraints.
- **`PARTIALLY IMPLEMENTED`** — Schema, UI, or partial code path exists, but critical runtime wiring, driver support, or error handling is incomplete.
- **`DEMONSTRATION ONLY`** — Explicitly badged sample/curated/template behavior standing in for an external service or real verification workflow.
- **`NOT IMPLEMENTED`** — Declared in configuration, documentation, or roadmap, with no active execution logic.
- **`FAILED VALIDATION`** — Tested behavior contradicted claims, failed accuracy/ranking expectations, or exhibited a defect under validation.

---

## 1. Executive Summary

SAKSHAM currently provides a **working, cohesive full-stack foundation** running on **FastAPI + SQLAlchemy 2.0 + SQLite** (`backend/`) and **React 18 + TypeScript + Vite + Tailwind CSS** (`frontend/`). All **24 relational tables** create and persist cleanly on SQLite, **40 REST API endpoints** register and serve requests, the frontend compiles cleanly (`tsc -b && vite build` with 0 errors), and core client-first workflows—progressive one-question-at-a-time intake, 4-bucket epistemic separation, private authenticated document downloads, and granular per-document lawyer consent & revocation—execute end-to-end.

At the same time, **rigorous source inspection and empirical validation uncovered critical distinctions between architectural intent and actual runtime reality**:

1. **Two Critical Access-Control / Consent-Leak Vulnerabilities Discovered & Patched in Isolation (Section 5 & Section 10)**:
   - **`intake_and_dual.py` (`generate_dual_case_explanation`)**: Previously iterated over all `case.facts` without filtering `source_document_id` against consented documents, leaking filenames and extracted summaries of **unshared private client documents** inside `dual_explanation.lawyer_explanation`. *(Patched in isolation & verified via live HTTP + `pytest`).*
   - **`cases_and_workspace.py` (`schedule_appointment`)**: Previously allowed an authenticated lawyer to omit `case_id` (or pass a mismatched `client_user_id`), enabling cross-client IDOR appointment/notification injection and unconsented client name enumeration. *(Patched in isolation & verified via live HTTP + `pytest`).*
2. **Database Reality vs Documentation**: All runtime testing uses **SQLite (`saksham.db`)**. PostgreSQL is **not** installed locally, `psycopg` / `psycopg2` is **missing from `backend/requirements.txt`** (`FAILED VALIDATION` for out-of-the-box PostgreSQL connectivity), and `pgvector` SQL similarity queries are **`NOT IMPLEMENTED`** in `models.py` / `rag.py` (all vector similarity currently runs in Python memory over JSON float arrays).
3. **Document Encryption at Rest**: Local storage (`LocalPrivateStorageAdapter` in `storage.py`) writes **unencrypted raw bytes** to `storage/documents/` and stores plaintext `extracted_text` in `saksham.db`. UI copy calling the local vault an *"encrypted vault"* overstates current local-mode security (`NOT IMPLEMENTED` locally; `PARTIALLY IMPLEMENTED` via `ServerSideEncryption="AES256"` in unconfigured S3 mode).
4. **Legal Knowledge & Citation Audit**: Core principles across the 11 curated provisions are substantively sound, **except**:
   - **Citation Typo (`FAILED VALIDATION`)**: *Maya Gopinathan v. Anoop S.B.* is cited in `corpus_data.py` as `2024 INSC 343` instead of the actual Supreme Court neutral citation **`2024 INSC 334`** (decided 24 April 2024).
   - **Overbroad Special Marriage Act Statement (`PARTIALLY IMPLEMENTED`)**: `ISA_1925` states Indian Succession Act applies to persons married under the Special Marriage Act, 1954 without noting the **Section 21A SMA (1976 Amendment)** exception preserving the Hindu Succession Act where both spouses are Hindus, Buddhists, Sikhs, or Jains.
   - **Substantive Coverage Gaps**: `Hindu Marriage Act, 1955`, `Hindu Adoptions and Maintenance Act, 1956`, `Transfer of Property Act, 1882`, and `Special Marriage Act, 1954` appear only as brief cross-references without standalone provisions (omitting HAMA Sec 19 widowed daughter-in-law rights, HMA Sec 27, TPA Sec 39/44, HSA 2005 repeal of Sec 23 dwelling-house bar, and Karnataka PTCL Act 1978 / Land Reforms Act 1961).
5. **AI, RAG & Document Pipeline**:
   - `InLegalBERT` is **`NOT IMPLEMENTED`** (`inlegalbert_endpoint_url` is never referenced in code); `OpenNyAI` is a raw HTTP stub (`PARTIALLY IMPLEMENTED`) falling back to regex heuristics.
   - Switching `AI_PROVIDER=openai` on an already-seeded DB causes a silent **vector dimension mismatch (`1536 != 82`)** in `cosine_similarity`, zeroing out semantic scores (`FAILED VALIDATION`).
   - Empirical RAG testing exposed a **Wills retrieval ranking defect** (`rag.py:130-135` boosts `"father"`/`"brother"` for inheritance/partition but lacks a `"will"` boost for `wills_testamentary`, pushing `ISA Sec 63` out of top-4) and **out-of-corpus false confidence** on Karnataka PTCL Act queries (`score: 0.936`, `insufficient_information_flag: False`).
   - Document classification has a **rule-ordering short-circuit bug** (`evidence_pipeline.py:97-113`) that misclassifies a `LEGAL_NOTICE` mentioning a Survey Number as `PROPERTY_DOCUMENT`, `.doc`/`.docx` uploads have **no text extractor** (`NOT IMPLEMENTED`), and OCR is **`NOT IMPLEMENTED`** (status-flagged `OCR_REQUIRED` only).

---

## 2. Existing Architecture Verification

| Architectural Layer | Key Source Files | Audit Classification | Verification Summary |
| :--- | :--- | :--- | :--- |
| **Layer A: Client Frontend** | `frontend/src/pages/LandingPage.tsx`, `GetLegalHelpPage.tsx`, `UnderstandRightsPage.tsx`, `ClientDashboardPage.tsx`, `ClientDocumentsPage.tsx`, `ClientCasesPage.tsx`, `FindLawyerPage.tsx`, `LegalAidPage.tsx`, `ClientProfilePage.tsx` | **`VERIFIED`** | Cohesive React SPA connected to live FastAPI endpoints; progressive intake, epistemic badges, private blob downloads, and per-file consent toggles work end-to-end. |
| **Layer B: Lawyer Frontend** | `frontend/src/pages/LawyerDashboardPage.tsx`, `LawyerCasesWorkspacePage.tsx`, `LawyerToolsPages.tsx` | **`FUNCTIONAL BUT LIMITED`** | 10 lawyer navigation screens implemented and API-connected; `LawyerCommunicationPage` acts as a case-thread directory linking into `LawyerCasesWorkspacePage` rather than a standalone chat view, and several sub-forms lack `try/catch` UI error banners. |
| **Layer C: FastAPI & RBAC Core** | `backend/app/main.py`, `security.py`, `models.py`, `schemas.py`, `routers/*.py` | **`VERIFIED`** *(post-patch)* | 40 OpenAPI routes across 5 modular routers; role guards and granular `ConsentRecord` + `AccessPermission` checks enforced directly at the API layer. |
| **Layer C: Legal RAG & Dual Engine** | `backend/app/intelligence/corpus_data.py`, `providers.py`, `rag.py`, `intake_and_dual.py` | **`FUNCTIONAL BUT LIMITED`** | Deterministic local RAG & Dual Explanation engine works without hallucination, but uses an 82-term vocabulary vector locally and has specific ranking/provider defects detailed in Section 7. |
| **Layer C: Evidence Pipeline** | `backend/app/intelligence/evidence_pipeline.py`, `backend/app/storage.py` | **`FUNCTIONAL BUT LIMITED`** | Digital PDF (`pypdf`) and `.txt` extraction + regex Indian legal NER + unverified tagging work; OCR, `.docx` extraction, magic-byte validation, and local disk encryption are not implemented. |
| **Async Background Workers** | `backend/app/tasks.py` | **`PARTIALLY IMPLEMENTED`** | `celery_app` and `dispatch_task` wrapper exist in `backend/app/tasks.py`, **but `dispatch_task` is never imported or called by any router or pipeline**; all document processing executes synchronously inside `POST /documents/upload`. |

---

## 3. Database and Backend Findings

### Direct Answers to the Six Database Audit Questions

1. **Which database was actually used during migration testing?**
   - **SQLite 3** (`sqlite:///E:/SAKHSAM/backend/saksham.db`, 643 KB on disk), configured as the default in `backend/app/config.py:17`.
2. **Does the application currently work with PostgreSQL?**
   - **`FAILED VALIDATION` (Out-of-the-box) / `PARTIALLY IMPLEMENTED` (ORM DDL)**:
     - Neither PostgreSQL server nor `psql` / `pg_isready` is installed in the current environment.
     - Critically, `backend/requirements.txt` **omits any PostgreSQL Python driver (`psycopg[binary]` or `psycopg2-binary`)**. Importing `psycopg` or `psycopg2` inside `backend/.venv` raises `ModuleNotFoundError`. Setting `DATABASE_URL=postgresql+psycopg://...` as instructed in `.env.example:15` and `README.md:133` will crash on startup until `psycopg[binary]` is installed.
3. **Is `pgvector` genuinely configured?**
   - **`PARTIALLY IMPLEMENTED` (Migration stub only) / `NOT IMPLEMENTED` (ORM & Retrieval path)**:
     - Package `pgvector==0.3.6` is installed, and `backend/alembic/versions/0001_initial_saksham_schema.py:24-35` conditionally runs `CREATE EXTENSION IF NOT EXISTS vector` and `ALTER TABLE legal_document_chunks ADD COLUMN IF NOT EXISTS embedding_pgvector vector(1536)` on PostgreSQL when `ENABLE_PGVECTOR=true`.
     - **However**, `LegalDocumentChunk` (`backend/app/models.py:407-426`) never maps `embedding_pgvector`, and `hybrid_retrieve_provisions` (`backend/app/intelligence/rag.py:102-116`) loads all chunks via `.all()` into Python memory and computes `cosine_similarity` over the JSON `embedding_vector` column. No SQL `pgvector` distance query (`<=>`) or HNSW/IVFFlat index exists anywhere in the codebase.
4. **Can all 24 entities be created successfully?**
   - **`VERIFIED`** on SQLite. `scratch/audit_db.py` and `test_alembic_migration_upgrade_downgrade_and_24_entities` confirmed all **24 domain tables** (+ `alembic_version`) create, downgrade, and re-upgrade cleanly:
     `access_permissions`, `appointments`, `audit_logs`, `case_facts`, `case_participants`, `case_timeline_events`, `cases`, `client_profiles`, `consent_records`, `consultation_requests`, `document_metadata`, `documents`, `evidence_items`, `extracted_entities`, `lawyer_profiles`, `lawyer_verifications`, `legal_document_chunks`, `legal_provisions`, `legal_sources`, `messages`, `notifications`, `research_references`, `tasks`, `users`.
5. **Are foreign keys, relationships and constraints correct?**
   - **`FUNCTIONAL BUT LIMITED`**:
     - `PRAGMA foreign_keys=ON` is explicitly enforced on every SQLite connection (`backend/app/database.py:19-23`), and `PRAGMA foreign_key_check` returned **`[]` (zero violations)** across all 24 tables (`scratch/audit_db.py`).
     - Cascade rules (`ondelete="CASCADE"` on child entities, `ondelete="SET NULL"` on optional `case_id` / `source_document_id` references) and composite index `ix_access_perm_lookup` (`models.py:561`) are properly defined.
     - **Limitations identified**:
       - `0001_initial_saksham_schema.py:27` uses `Base.metadata.create_all(bind=bind)` instead of explicit Alembic `op.create_table(...)` directives, limiting granular schema-diff auditing in future revisions.
       - `_next_case_number` (`backend/app/routers/cases_and_workspace.py:50-52`) uses `db.query(Case).count() + 1`, which is vulnerable to unique-constraint race conditions under concurrent case creation or after row deletion.
       - Role/status enumerations (`User.role`, `Case.status`, `LawyerProfile.verification_status`, `AccessPermission.permission_type`) are plain `String` columns without DB-level `CheckConstraint`s.
       - `Notification.related_case_id` (`models.py:515`) lacks a `ForeignKey("cases.id", ondelete="SET NULL")` constraint (`AuditLog.actor_user_id` intentionally omits FK so immutable audit entries survive account deletion).
6. **Can the application restart without losing persisted data?**
   - **`VERIFIED`**. Confirmed via `test_database_persistence_and_idempotent_startup_across_restarts` (`backend/tests/test_phase2a_audit_suite.py`): after full SQLAlchemy `engine.dispose()` and cold re-initialization running `ingest_curated_legal_knowledge` and `seed_demonstration_data`, custom case records persist intact with zero duplicate provisions (`11`) or duplicate demo users.
   - **Note on earlier `test_saksham_api.py`**: That initial test file lacked a `get_db` dependency override, so running `pytest` wrote test accounts directly into `backend/saksham.db` (addressed for Phase 2A tests via the `isolated_env` `tmp_path` fixture in `test_phase2a_audit_suite.py`).

---

## 4. Frontend Functionality Findings

### Browser Automation Transparency Note
During Phase 2A, both live servers were booted (`Uvicorn` on `http://127.0.0.1:8000` and `Vite` on `http://127.0.0.1:5173`), and the `browser` subagent attempted to attach via Chrome DevTools. Connection halted because Chrome remote debugging was not active on the host (`C:\Users\sanji\AppData\Local\Google\Chrome\User Data\DevToolsActivePort` missing). In strict compliance with audit rules, **interactive browser click-testing is NOT claimed where Chrome DevTools could not attach**. Instead, every route was audited through:
1. **Live HTTP execution (`scratch/probe_live_servers.py`)** verifying `20/20` SPA URL paths (`HTTP 200 OK`) and live Vite `/api/v1/*` proxy pass-through to FastAPI.
2. **Production TypeScript & Vite bundle compilation (`npm run build` -> `tsc -b && vite build`)** succeeding with **0 errors**.
3. **Line-by-line React component source audit** of all **21 functional views** (mapped across 20 routes, with `/auth` handling both Client and Lawyer auth workflows).

### Route-by-Route Audit Matrix (21 Views)

| # | View / Screen | Route & Component File | API Endpoints Connected | Classification | Audit Notes (Validation, Loading, Errors, Responsiveness) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | **Public Landing Page** | `/` (`LandingPage.tsx`) | `/api/v1/health` (via `AuthContext`) | **`VERIFIED`** | Dual CTAs, 10 domain links, Legal Aid Sec 12(c) card, language switcher (`en`/`kn`/`hi` with honest `UI Preview` badge). **Responsive gap**: `PublicHeader` (`AppShell.tsx:40`) hides top nav links below `md:` (`<768px`) without a mobile hamburger menu for unauthenticated visitors. |
| 2 | **Client Registration & Login** | `/auth?role=CLIENT` (`AuthPage.tsx`) | `POST /auth/login`, `POST /auth/register/client`, `POST /auth/password-recovery` | **`VERIFIED`** | HTML5 `required`, `type="email"`, `minLength={8}`, loading disable state (`submitting`), red error banner (`error`), recovery confirmation banner, and 1-click `[DEMO]` sign-in. |
| 3 | **Lawyer Registration & Login** | `/auth?role=LAWYER` (`AuthPage.tsx`) | `POST /auth/login`, `POST /auth/register/lawyer` | **`VERIFIED`** | Validates Bar enrolment number, State Bar Council, city, years of experience, specialisation chips, Legal Aid checkbox; explicitly informs registrant of `Pending Verification` status. |
| 4 | **Client Dashboard** | `/client/dashboard` (`ClientDashboardPage.tsx`) | `GET /cases/dashboard/client` | **`VERIFIED`** | Loading state, error banner, active matters, pending lawyer document request alerts with pre-filled upload deep-links, appointments, activity feed, Legal Aid card. |
| 5 | **Guided Legal Intake** | `/get-help` (`GetLegalHelpPage.tsx`) | `POST /knowledge/intake/evaluate`, `POST /documents/upload`, `POST /cases` | **`VERIFIED`** | Progressive 1-question-at-a-time UX, 4 epistemic badges, inline upload, `sessionStorage` draft preservation across registration redirect. |
| 6 | **Understand My Rights** | `/rights` (`UnderstandRightsPage.tsx`) | `GET /knowledge/provisions`, `POST /knowledge/rag/query` | **`VERIFIED`** | Topic pills across all 10 domains, keyword search + live RAG summary card, statutory citations, FAQs, Karnataka notes, official source links. |
| 7 | **Document Management** | `/client/documents` (`ClientDocumentsPage.tsx`) | `POST /documents/upload`, `GET /documents`, `GET /documents/{id}/download` | **`FUNCTIONAL BUT LIMITED`** | Upload validation, 9 categories, search/filter, entity badges, preview modal, authenticated blob download. **Gaps**: Download errors are uncaught in UI; `PUT /documents/{id}/link-case/{case_id}` exists on backend but has no post-upload "Link to Case" button in UI; no delete document button; label says *"Encrypted Evidence Vault"* despite unencrypted local disk storage. |
| 8 | **My Cases (Client)** | `/client/cases` (`ClientCasesPage.tsx`) | `GET /cases`, `GET /cases/{id}`, `POST /cases/{id}/messages`, `POST /lawyers/permissions/document-toggle`, `POST /lawyers/permissions/cases/{id}/revoke` | **`VERIFIED`** | Plain-language Dual Explanation view, timeline, message thread, per-file share/revoke toggle buttons, and 1-click *"Revoke All Lawyer Access"*. (`allMyDocs` state fetched on line 30 is unused). |
| 9 | **Lawyer Discovery** | `/find-lawyer` (`FindLawyerPage.tsx`) | `GET /lawyers/directory`, `POST /lawyers/consultations` | **`VERIFIED`** | District, specialisation & Legal-Aid-friendly filters, prominent `[Demo Profile]` & verification badges, granular per-document consent modal with mandatory consent checkbox. |
| 10 | **Legal Aid** | `/legal-aid` (`LegalAidPage.tsx`) | `GET /knowledge/legal-aid` | **`VERIFIED`** | Authority-level filter (`NATIONAL`, `STATE`, `DISTRICT`, `TALUK`, `SUPPORT_CENTRE`), NALSA 15100 & 181/112 helplines, Section 12(c) entitlement + Section 13 non-guarantee clarification. *(Lacks error banner if API call fails).* |
| 11 | **Client Profile & Settings** | `/client/profile` (`ClientProfilePage.tsx`) | `PUT /auth/me/client-profile`, `GET /auth/me/privacy-and-consents` | **`FUNCTIONAL BUT LIMITED`** | Saves profile, language, and **Quick Exit** red safety button (`AppShell.tsx:266-275`), and displays live `ConsentRecord` + `AuditLog` history. **Gaps**: No UI `catch` error state on save failure; no self-service data export/account deletion button. |
| 12 | **Lawyer Dashboard** | `/lawyer/dashboard` (`LawyerDashboardPage.tsx`) | `GET /cases/dashboard/lawyer`, `POST /cases/workspace/tasks/{id}/toggle` | **`VERIFIED`** | High-density KPI cards, consented cases list, incoming consultation alerts, interactive task checkboxes, upcoming appointments, loading & error handling. |
| 13 | **Consultation Requests** | `/lawyer/consultations` (`LawyerConsultationsPage.tsx`) | `GET /lawyers/consultations`, `POST /lawyers/consultations/{id}/respond` | **`FUNCTIONAL BUT LIMITED`** | Displays client message & shared doc count; Accept upgrades access and Decline revokes temporary permissions. **Gap**: Missing loading indicator and `try/catch` error banner. |
| 14 | **Lawyer Case Workspace** | `/lawyer/cases` (`LawyerCasesWorkspacePage.tsx`) | `GET /cases/{id}`, `POST .../facts`, `.../verify`, `.../timeline`, `.../request-client-item`, `.../research-references`, `.../drafting`, `.../messages`, `.../tasks` | **`VERIFIED`** | Complete 11-section workspace across 5 tabs; fact verification toggles, client document request dispatch, entity display, RAG authorities, editable working drafts, messaging & tasks all persist to DB. *(Sub-action handlers should wrap `await apiRequest` in `try/catch` to populate `setError`).* |
| 15 | **Evidence Repository** | `/lawyer/evidence` (`LawyerEvidenceRepositoryPage.tsx`) | `GET /documents?q=`, `GET /documents/{id}/download` | **`FUNCTIONAL BUT LIMITED`** | Searches strictly across client-consented documents and displays extracted entities. **Gap**: No text-preview modal (unlike Client Documents) and no loading/error banner. |
| 16 | **Legal Research** | `/lawyer/research` (`LawyerResearchPage.tsx`) | `POST /knowledge/rag/query` (`audience: "LAWYER"`) | **`VERIFIED`** | Runs hybrid RAG search on load and on form submit, displays mode banner, advocate synthesis, relevance scores, authority tiers, and Karnataka notes. |
| 17 | **Drafting Assistant** | `/lawyer/drafting` (`LawyerDraftingPage.tsx`) | `GET /cases`, `POST /cases/workspace/drafting` | **`FUNCTIONAL BUT LIMITED`** | Grounds 3 legal templates in consented case facts (or blank statutory mode) with mandatory verification warning and editable textarea. **Gap**: Edits inside the textarea are ephemeral (no *"Save Draft to Case"* or export button). |
| 18 | **Client Communication** | `/lawyer/communication` (`LawyerCommunicationPage.tsx`) | `GET /cases` | **`FUNCTIONAL BUT LIMITED`** | Lists active client cases with an *"Open Thread"* button linking to `/lawyer/cases?caseId=...`, **but** has no inline message view and does not auto-select Tab 5 (`comms_tasks`) upon navigation. |
| 19 | **Appointments** | `/lawyer/appointments` (`LawyerAppointmentsPage.tsx`) | `GET /cases/dashboard/lawyer`, `GET /cases`, `POST /cases/workspace/appointments` | **`FUNCTIONAL BUT LIMITED`** | Schedules new consultations and persists notifications to client dashboard. **Gap**: No cancel/reschedule UI action; missing `try/catch` error display. |
| 20 | **Tasks and Deadlines** | `/lawyer/tasks` (`LawyerTasksPage.tsx`) | `GET /cases/dashboard/lawyer`, `POST /cases/workspace/tasks`, `POST /cases/workspace/tasks/{id}/toggle` | **`FUNCTIONAL BUT LIMITED`** | Creates tasks with priority/due labels and toggles completion. **Gap**: Tasks created from this standalone page omit `case_id` (`null`), and lack edit/delete controls. |
| 21 | **Professional Profile** | `/lawyer/profile` (`LawyerProfilePage.tsx`) | `PUT /auth/me/lawyer-profile` | **`FUNCTIONAL BUT LIMITED`** | Displays read-only Bar enrolment & verification status; persists bio, city, experience, fee note, and Legal Aid preference. **Gap**: Does not expose editing `specialisations` or `languages` arrays post-registration (even though backend `PUT /auth/me/lawyer-profile` supports them). |

*Static-only pages found:* **None** — every single one of the 21 views makes real authenticated or public REST API calls against FastAPI and SQLite.

---

## 5. Authentication and Security Findings

### Security Control Matrix

| Security Control | Source Location | Classification | Technical Finding |
| :--- | :--- | :--- | :--- |
| **Password Hashing** | `backend/app/security.py:18-27` | **`VERIFIED`** | Uses `bcrypt` (`rounds=12`); plaintext passwords are never stored or returned. |
| **Role-Based Access Control** | `security.py:70-80`, `App.tsx:28-47` | **`VERIFIED`** | Enforced independently on backend (`require_role("CLIENT")`, `require_role("LAWYER")`) and frontend (`ProtectedRoute`). Tested via direct HTTP requests (`401` unauthenticated, `403` wrong role). |
| **Cross-Client Data Isolation** | `cases_and_workspace.py`, `documents.py`, `security.py:107-184` | **`VERIFIED`** | Client B attempting direct `GET /cases/{clientA_case}`, `GET /documents/{clientA_doc}`, or `GET /documents/{clientA_doc}/download` receives `403 Forbidden` and triggers a `DENIED` `AuditLog` entry. |
| **Granular Per-Document Lawyer Consent** | `lawyers_and_consent.py:167-178, 396-471`, `security.py:148-184` | **`VERIFIED`** | Consulting or assigning a lawyer grants `CASE_SUMMARY` / `CASE_COLLABORATE` on the case and `DOCUMENT_READ` **only** on `shared_document_ids`. Unshared files on the same case return `403 Forbidden` to the assigned lawyer. |
| **Instant Access Revocation** | `lawyers_and_consent.py:448-544` | **`VERIFIED`** | Both per-document revocation (`grant_access: false`) and full case revocation (`/permissions/cases/{id}/revoke`) immediately deactivate `AccessPermission` + `ConsentRecord`; subsequent API requests return `403 Forbidden`. |
| **Private Non-Public Document Delivery** | `storage.py:22-52`, `documents.py:218-252` | **`VERIFIED`** | No FastAPI `StaticFiles` mount exposes `storage/documents/`; UUID storage keys prevent path traversal (`_safe_path`), and downloads require Bearer JWT + active `verify_document_access`. |
| **Privacy-Safe Audit Logging** | `security.py:82-105`, `models.py:565-578` | **`VERIFIED`** | Records actor ID, role, action, resource ID, case ID, and `SUCCESS`/`DENIED` outcome without logging confidential personal narratives or document contents. |
| **Document Encryption at Rest** | `storage.py:33-40, 69-79`, `models.py:270` | **`NOT IMPLEMENTED`** *(local)* / **`PARTIALLY IMPLEMENTED`** *(S3)* | `LocalPrivateStorageAdapter` writes **raw unencrypted bytes** to local disk (`target.write_bytes(content)`), and `Document.extracted_text` is stored in plaintext in SQLite. Only `S3StorageAdapter` passes `ServerSideEncryption="AES256"`. Frontend labels claiming an *"Encrypted Evidence Vault"* (`ClientDocumentsPage.tsx:108`, `LandingPage.tsx:206`) are inaccurate in default local mode. |
| **JWT Session Invalidation & Storage** | `security.py:30-57`, `auth.py:199-203`, `api/client.ts:3-13` | **`FUNCTIONAL BUT LIMITED`** | Stateless HS256 JWT (`480 min` expiry) stored in `localStorage`. `POST /auth/logout` logs an audit event, **but no server-side token denylist/revocation table exists**, so a stolen token remains valid via API until expiry. Also `config.py:12` has a fallback dev `secret_key` without a startup guard rejecting default secrets when `APP_ENV=production`. |
| **Pre-Acceptance `CASE_SUMMARY` Write Scope** | `security.py:107-131`, `cases_and_workspace.py:622-828` | **`FUNCTIONAL BUT LIMITED`** | When a consultation request is `PENDING`, the lawyer receives `CASE_SUMMARY` permission so they can inspect the request. Because write endpoints (`add_case_fact`, `request-client-item`, `post_case_message`) call `verify_case_access` without asserting `permission_type == "CASE_COLLABORATE"`, a pending lawyer could write to the case before formally clicking *Accept*. |
| **File Upload Content Verification** | `evidence_pipeline.py:35-65` | **`FUNCTIONAL BUT LIMITED`** | Enforces extension whitelist (`.pdf`, `.txt`, `.png`, `.jpg`, `.jpeg`, `.doc`, `.docx`), non-empty check, and `15 MB` cap, **but does not inspect file magic bytes** or sanitize embedded PDF scripts. |
| **Authentication Rate Limiting** | `routers/auth.py` | **`NOT IMPLEMENTED`** | `/auth/login`, `/auth/register/*`, and `/auth/password-recovery` have no brute-force or IP rate-limiting middleware. |

### Documentation of Two Isolated Critical Security Fixes Applied During Phase 2A
Per Section 9 of the audit directive (*"If you discover a critical security vulnerability, fix it only when the correction is isolated and safe. Document the change."*), two critical broken-access-control defects were patched and verified:

1. **Fix SEC-FIX-1 — Prevention of Unshared Private Document Fact Leakage in Dual Explanation (`backend/app/intelligence/intake_and_dual.py:353-364`)**:
   - *Vulnerability*: `GET /api/v1/cases/{case_id}` filtered unshared documents out of `facts`, `timeline`, `documents`, and `evidence_items`, **but** `generate_dual_case_explanation(db, case, accessible_docs)` read unfiltered `case.facts`, exposing `DOCUMENT_EXTRACTED` facts (filename + extracted summary, e.g., `demo_private_fd_notes_unshared.txt` and `Rs. 8,50,000`) inside `dual_explanation.lawyer_explanation.structured_facts.document_extracted_unverified`.
   - *Change*: Filtered `visible_facts` inside `generate_dual_case_explanation` so any fact with `source_document_id` not in `{d.id for d in documents}` is excluded.
2. **Fix SEC-FIX-2 — Prevention of Cross-Client IDOR & Unconsented Client Enumeration in Appointment Scheduling (`backend/app/routers/cases_and_workspace.py:884-897`)**:
   - *Vulnerability*: `POST /api/v1/cases/workspace/appointments` only called `verify_case_access` `if payload.case_id:` and never verified `payload.client_user_id == case.client_user_id`, allowing any lawyer to schedule an appointment with `case_id: null` against any arbitrary `client_user_id` (injecting notifications and leaking the unconsented client's `full_name` on `/cases/dashboard/lawyer`).
   - *Change*: Required a valid consented `payload.case_id` and enforced `payload.client_user_id == case.client_user_id` (`HTTP 403` otherwise).

---

## 6. Legal Knowledge Accuracy and Completeness

### Complete Source & Provision Audit of `backend/app/intelligence/corpus_data.py`

All **11 `CURATED_LEGAL_SOURCES`** and **11 `CURATED_LEGAL_PROVISIONS`** are SAKSHAM-authored reference summaries grounded in primary Indian legislation and Supreme Court decisions (explicitly disclosed via `demonstration_corpus_notice` in `public_knowledge.py:29-33`). They are **not** raw verbatim statutory text ingested from official India Code Gazette XML.

| # | Source Code & Provision Citation | Domain | Accuracy Verification | Audit Classification & Specific Notes |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `HSA_1956` + `SC_VINEETA_SHARMA_2020` — *HSA 1956 Sec 6 (as amended by Act 39 of 2005) & Vineeta Sharma v. Rakesh Sharma, (2020) 9 SCC 1* | `inheritance_succession` | **Substantively Accurate** | **`VERIFIED` (Summary)**. Accurately states coparcenary right by birth w.e.f. `09-09-2005`, `20-12-2004` registered partition/decree proviso (`Sec 6(1)` & `Sec 6(5)`), ratio of *Vineeta Sharma*, and override of Karnataka Act 23 of 1994 (`Sec 6A(d)` `30-07-1994` married-daughter exclusion). |
| 2 | `HSA_1956` — *HSA 1956 Sections 8, 9, 10, 14(1), 15 & Class I Schedule; Arunachala Gounder v. Ponnusamy, (2022) 11 SCC 520* | `ancestral_self_acquired` | **Substantively Accurate** | **`VERIFIED` (Summary)**. Accurately summarizes male intestate devolution (`Sec 8`), woman's full ownership (`Sec 14(1)`), *Arunachala Gounder* `(2022) 11 SCC 520` (verified Jan 20, 2022 decision), and fiscal nature of Karnataka Khata/RTC entries. *Omits `Sec 14(2)` restricted-grant exception and `Sec 15(1)` vs `15(2)` devolution details.* |
| 3 | `ISA_1925` + `SHARIAT_1937` — *Indian Succession Act, 1925 Sec 32, 33(a), 36, 37; Muslim Personal Law (Shariat) Application Act, 1937 Sec 2* | `inheritance_succession` | **Partially Imprecise on SMA** | **`PARTIALLY IMPLEMENTED` (Requires Verification/Refinement)**. Christian (`Sec 33(a)`, `Sec 37`) and Sunni/Shia Quranic widow/daughter shares & 1/3rd bequest rule are accurate, **but line 300 broadly groups "persons married under the Special Marriage Act" under ISA 1925 without citing Section 21A SMA (1976)**, under which two Hindus marrying under SMA remain governed by the Hindu Succession Act, 1956. |
| 4 | `REG_ACT_1908` — *Registration Act, 1908 Sec 17(1)(b) & Sec 49; Partition Act, 1893* | `joint_ownership_partition` | **Substantively Accurate** | **`VERIFIED` (Summary)**. Accurately states compulsory registration for non-testamentary relinquishment/release of immovable property `>= Rs. 100`, `Sec 49` inadmissibility, and *Kale v. Deputy Director of Consolidation* family-arrangement nuance. |
| 5 | `ISA_1925` — *ISA 1925 Sec 59, 61 & 63(c); HSA Sec 30; BSA 2023 Sec 67 (ex-IEA Sec 68); H. Venkatachala Iyengar (AIR 1959 SC 443)* | `wills_testamentary` | **Substantively Accurate** | **`VERIFIED` (Summary)**. Verified `Section 67` of Bharatiya Sakshya Adhiniyam, 2023 accurately replaces former `Section 68` IEA requiring examination of at least one attesting witness even for registered Wills; Karnataka non-mandatory probate note (`Sec 57/213 ISA`) and `Sec 18` Registration Act optionality are accurate. |
| 6 | `BNSS_MAINTENANCE_2023` — *Section 144 BNSS, 2023 (ex-Sec 125 CrPC); HMA Sec 24/25; Rajnesh v. Neha, (2021) 2 SCC 324* | `marriage_divorce_maintenance` | **Substantively Accurate** | **`VERIFIED` (Summary)**. Verified `Section 144` BNSS (effective `01-07-2024`), 60-day interim maintenance proviso, mandatory Enclosure-I Affidavit of Assets & Liabilities under *Rajnesh v. Neha*, and Karnataka Family Court / JMFC jurisdiction. |
| 7 | `SC_STRIDHAN_PRECEDENTS` — *Sec 14 HSA; PWDVA Sec 19(8); Sec 316 BNS (ex-Sec 406 IPC); Pratibha Rani (1985) 2 SCC 370 & Maya Gopinathan* | `stridhan_property` | **Citation Typo Identified** | **`FAILED VALIDATION` (Citation String) / `VERIFIED` (Substantive Ratio)**. Ratio of *Pratibha Rani*, *Maya Gopinathan* (preponderance of probabilities, trusteeship), `PWDVA Sec 19(8)`, and `Section 316 BNS` (verified replacement of `Sec 406 IPC`) are accurate, **but `corpus_data.py:162, 436, 447` cites `2024 INSC 343` instead of the correct neutral citation `2024 INSC 334`**. |
| 8 | `PWDVA_2005` — *PWDVA 2005 Sec 2(s), 17(1), 17(2), 19(1)(f), 23; Satish Chander Ahuja (2021) 1 SCC 414; Prabha Tyagi (2022) 8 SCC 90* | `matrimonial_residence` | **Substantively Accurate** | **`VERIFIED` (Summary)**. Accurately states secular shared-household residence right irrespective of title, overruling of *S.R. Batra*, alternate accommodation under `Sec 19(1)(f)`, and Karnataka Protection Officer / Sakhi OSC / 181 workflow. |
| 9 | `SC_NOMINATION_PRECEDENTS` — *Insurance Act Sec 39(7) (2015 Amendment); Banking Reg Act Sec 45ZA; Companies Act Sec 72; Sarbati Devi (1984) 1 SCC 424; Shakti Yezdani (2024) 4 SCC 642* | `financial_assets_nominations` | **Substantively Accurate** | **`VERIFIED` (Summary)**. Verified *Shakti Yezdani v. Jayanand Jayant Salgaonkar* `[(2024) 4 SCC 642 / 2023 INSC 1076]` (decided 14 Dec 2023, reported 2024 SCC), fiduciary custodian rule, and crucial distinction for post-2015 `Insurance Act Sec 39(7)` beneficial nominees and `EPF Para 61`. |
| 10 | `CPC_REMEDIES_1908` — *Order XXXIX Rules 1 & 2 CPC; TPA Sec 52; Karnataka Land Revenue Act, 1964 Sec 128, 129, 136(2)/(3)* | `property_disputes_remedies` | **Substantively Accurate** | **`VERIFIED` (Summary)**. Accurately distinguishes fiscal revenue appeals (Tahsildar / Assistant Commissioner under `KLR Act Sec 129 & 136(2)`) from civil title/partition suits and temporary injunctions (`Order 39 Rules 1 & 2 CPC`). |
| 11 | `LSA_ACT_1987` + `LEGAL_AID_INSTITUTIONS` (9 entries) — *Legal Services Authorities Act, 1987 Sec 12(c) & Sec 13(1)* | `free_legal_aid` | **Substantively Accurate** | **`VERIFIED` (Summary & Directory)**. Accurately explains income-independent woman's eligibility under `Sec 12(c)` alongside `Sec 13(1)` prima facie scrutiny (no false guarantee of automatic representation), NALSA Helpline `15100`, and KSLSA *Nyaya Degula* Bengaluru address. |

### Statutory Audit Checklist (11 Specified Statutes) & Identified Gaps

1. **Hindu Succession Act, 1956**: Covered (`Sec 6, 8, 9, 10, 14(1), 15, 30`). *Gaps*: `Sec 14(2)` exception; detailed `Sec 15(1)` vs `Sec 15(2)` rules for intestate succession to a Hindu woman's own estate.
2. **Hindu Succession (Amendment) Act, 2005**: Covered (`Sec 6`). *Gap*: Does not mention the 2005 repeal of former `Section 23` (which previously barred daughters from demanding partition of a family dwelling-house) and `Section 24`.
3. **Indian Succession Act, 1925**: Covered (`Sec 32, 33, 36, 37, 57, 59, 61, 63, 213`, `Part X`). *Gap*: Parsi intestacy (`Sec 50–56`) and exact `Part X` sections (`Sec 370–381`) lack standalone explanation.
4. **Special Marriage Act, 1954**: **Major Gap (`PARTIALLY IMPLEMENTED`)** — No standalone source/provision; lacks `Section 21` vs `Section 21A` distinction and divorce/alimony details (`Sec 27, 36, 37`).
5. **Protection of Women from Domestic Violence Act, 2005**: Covered (`Sec 2(s), 12, 17, 19, 19(8), 20, 23`). *Gap*: `Sec 18` protection orders, `Sec 21` child custody orders, and `Sec 22` compensation orders are only mentioned in passing.
6. **Hindu Marriage Act, 1955**: **Gap (`PARTIALLY IMPLEMENTED`)** — Only `Sec 24/25` cross-referenced; lacks standalone coverage of divorce grounds (`Sec 13/13B`) and `Section 27` (joint matrimonial property disposal).
7. **Hindu Adoptions and Maintenance Act, 1956**: **Gap (`PARTIALLY IMPLEMENTED`)** — Only `Sec 18` mentioned once; omits **`Section 19` (widowed daughter-in-law's right to maintenance from father-in-law/coparcenary estate)** and `Sec 20/22` (maintenance of daughters/dependants from estate).
8. **Transfer of Property Act, 1882**: **Gap (`PARTIALLY IMPLEMENTED`)** — Only `Sec 52` (*lis pendens*) cited; omits **`Section 39` (enforcement of woman's maintenance charge against property transferees)**, **`Section 44` (protection of undivided family dwelling-house against stranger purchasers)**, `Sec 54` (Sale), and `Sec 122/123` (Gift deeds).
9. **Registration Act, 1908**: Covered (`Sec 17(1)(b), 18, 49`).
10. **Karnataka Land & Revenue Legislation**: `KLR Act, 1964 (Sec 128, 129, 136)` and `Karnataka Act 23 of 1994` covered. *Gaps*: Bundled under `CPC_REMEDIES_1908` instead of its own `LegalSource`; omits **Karnataka Stamp Act, 1957** (family partition/release stamp rules), **Karnataka Land Reforms Act, 1961** (tenancy/occupancy inheritance), and **Karnataka PTCL Act, 1978** (SC/ST granted land alienation protections).
11. **Legal Services Authorities Act, 1987**: Covered (`Sec 12(c), 13(1)` + NALSA/KSLSA/DLSA/TLSC directory).

### Separation of Legal Material Categories
- **Verified Official Institutional Directory**: `LEGAL_AID_INSTITUTIONS` (NALSA, KSLSA Nyaya Degula Bengaluru, DLSAs, Helpline `15100`, Women Helpline `181`).
- **Curated Reference Summaries (Substantively Verified, Not Verbatim Gazette Text)**: 9 of the 11 `CURATED_LEGAL_PROVISIONS` (`HSA Sec 6`, `HSA Sec 8/14`, `Reg Act Sec 17/49`, `ISA Sec 59/63 Wills`, `BNSS Sec 144 Maintenance`, `PWDVA Sec 17/19 Residence`, `Nomination Precedents`, `CPC Order 39 / KLR Act Sec 129/136`, `LSA Act Sec 12(c)/13`).
- **Material Requiring Correction / Verification Before Production**:
  1. `SC_STRIDHAN_PRECEDENTS` neutral citation typo (`2024 INSC 343` -> `2024 INSC 334`).
  2. `ISA_1925` Special Marriage Act summary (must add `Section 21A SMA` exception for Hindu-to-Hindu marriages).
  3. Metadata flag `is_authoritative: True` on `CURATED_LEGAL_SOURCES` (should distinguish *authoritative underlying statute* from *SAKSHAM-authored summary text*, and replace generic `https://main.sci.gov.in/` homepage URLs with exact judgment/handle links).
- **Demonstration Material**: Seeded case `SKM-KA-DEMO-0001`, demo documents (`demo_mysuru_rtc_sy48_2.txt`, `demo_private_fd_notes_unshared.txt`), and 3 `[DEMO PROFILE]` lawyer records in `backend/app/seed_demo.py`.

---

## 7. AI / RAG Integration Findings

### Provider & Adapter Audit (`backend/app/intelligence/providers.py`, `rag.py`, `intake_and_dual.py`)

| Component | Classification | Code-Level Reality |
| :--- | :--- | :--- |
| **`GroundedDemonstrationProvider`** (`AI_PROVIDER=demo`) | **`VERIFIED`** | Default active provider. Explicitly discloses `DEMONSTRATION MODE` in `mode_banner` and composes answers strictly from retrieved `CURATED_LEGAL_PROVISIONS` without hallucinating citations. |
| **`OpenAIChatProvider`** (`AI_PROVIDER=openai`) | **`PARTIALLY IMPLEMENTED` / `FAILED VALIDATION` on hot-switch** | Valid HTTP integration to `https://api.openai.com/v1/chat/completions` and `/v1/embeddings`, **but**: (1) switching to `openai` after seeding in `demo` mode compares a `1536-dim` query vector against `82-dim` stored DB vectors (`cosine_similarity` returns `0.0` for all chunks!); (2) `resp.raise_for_status()` (`providers.py:135`) lacks error catching, causing HTTP 500 on invalid keys or network errors. |
| **Compatible OSS Provider** (`AI_PROVIDER=compatible`) | **`PARTIALLY IMPLEMENTED`** | Configurable `COMPATIBLE_LLM_BASE_URL` / `MODEL` for chat completions, **but** `EmbeddingProvider.embed_text` (`providers.py:48`) only checks `ai_provider == "openai"`, so `compatible` mode falls back to the 82-word local vocabulary vector and has no network error fallback on `raise_for_status()`. |
| **`OpenNyAI` Adapter** (`LEGAL_NLP_PROVIDER=opennyai`) | **`DEMONSTRATION ONLY`** | `providers.py:285-295` is a 10-line `httpx.post` placeholder expecting pre-normalized JSON; `opennyai` is not installed. Active engine is deterministic regex (`LegalNLPAdapter`). |
| **`InLegalBERT` Adapter** (`INLEGALBERT_ENDPOINT_URL`) | **`NOT IMPLEMENTED`** | Defined in `config.py:47` and `.env.example:47`, **never referenced anywhere in `backend/app/`**. |
| **Hybrid Semantic + Keyword Search** (`rag.py:87-197`) | **`FUNCTIONAL BUT LIMITED`** | Combines `0.52 * cosine_similarity` (over an **82-term domain vocabulary vector**, not neural embeddings, in local mode) + `0.48 * lexical token overlap` + hardcoded `exact_boost` rules. |
| **Dual Client/Lawyer Explanations** (`intake_and_dual.py:348-437`) | **`FUNCTIONAL BUT LIMITED`** | Generates distinct audience-appropriate Client plain-language and Lawyer statutory/fact/gap briefs from identical case state, **but** uses deterministic template assembly rather than invoking `get_llm_provider()`, and `DOMAIN_QUESTION_FLOWS` covers 5 of 10 domains directly (falling back to `inheritance_succession` questions for the other 5). |

### Empirical RAG Benchmark Results (8 Representative & Edge-Case Queries)
*(Executed via `scratch/validate_rag_and_docs.py`; full output recorded in `.system_generated/steps/206/output.txt`)*

| # | User Question | Top Retrieved Provisions (`Score`) | Answer & Attribution Quality | Missing Facts Identified? | Audit Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | *"My father died in Mysuru and my brothers say married daughters have no share in ancestral property."* | 1. `HSA Sec 8, 14, 15` (`0.629`)<br>2. `HSA Sec 6 & Vineeta Sharma` (`0.592`)<br>3. `Reg Act Sec 17 & 49` (`0.461`) | Grounded & cited; includes *Vineeta Sharma* as secondary block, though self-acquired `Sec 8` ranked slightly above ancestral `Sec 6` (#1 vs #2). | **Yes** (`6` unestablished items via intake: location, personal law, Will, property nature, transfer status, genealogy). | **`FUNCTIONAL BUT LIMITED`** *(minor #1/#2 rank inversion)* |
| 2 | *"My late father bought a house in Bengaluru on his own salary and brothers changed BBMP Khata into their name."* | 1. `HSA Sec 8, 14, 15` (`0.527`)<br>2. `PWDVA Sec 17 & 19` (`0.446`)<br>3. `HSA Sec 6` (`0.392`) | Accurately explains `Sec 8` Class I equal shares on self-acquired intestate property and that Karnataka BBMP Khata mutation does not extinguish title. | **Yes** (`6` unestablished items + Will caveat). | **`VERIFIED`** |
| 3 | *"My brother suddenly produced an unregistered Will claiming our father left everything only to him."* | 1. `HSA Sec 8, 14, 15` (`0.417`)<br>2. `Reg Act Sec 17 & 49` (`0.394`)<br>3. `HSA Sec 6` (`0.356`)<br>4. `ISA Sec 32-37` (`0.352`) | **Ranking Defect**: Intake detected `wills_testamentary`, **but RAG pushed `ISA Sec 59, 61 & 63 (Wills)` out of Top-4** because `rag.py:130` gave `+0.22` boost to inheritance/partition on `"father"`/`"brother"` with no boost for `"will"`. | **Yes** (`6` unestablished items). | **`FAILED VALIDATION`** *(retrieval ranking defect)* |
| 4 | *"My husband and mother-in-law kept my 400 grams wedding gold jewellery in their bank locker and refuse to return it."* | 1. `Stridhan: Sec 14 HSA; PWDVA Sec 19(8); Pratibha Rani & Maya Gopinathan` (`0.914`) | Top-1 (`0.914`) directly on point; explains trusteeship, `PWDVA Sec 19(8)` return order, and corroborative evidence. *(Contains `2024 INSC 343` typo).* | **Yes** (`4` unestablished items). | **`VERIFIED`** *(subject to citation typo fix)* |
| 5 | *"My husband left me and our 6-year-old daughter without financial support. I earn Rs 8,000 which is not enough for rent and school."* | 1. `Sec 144 BNSS; HMA Sec 24/25; Rajnesh v. Neha` (`0.342`) | Top-1 directly addresses secular `Sec 144 BNSS` maintenance, *Rajnesh v. Neha* asset disclosure, and modest income not barring support. | **Yes** (`4` unestablished items). | **`VERIFIED`** |
| 6 | *"I have no money to pay a private advocate in Dharwad. Can I get a free government lawyer as a woman?"* | 1. `LSA Act, 1987 — Sec 12(c) & 13` (`0.549`) | Top-1 accurately explains `Sec 12(c)` income-independent eligibility, `Sec 13` prima facie scrutiny, KSLSA/DLSA, and `15100`. | **Yes** (qualifies non-guarantee under `Sec 13`). | **`VERIFIED`** |
| 7 | *"My husband and I are both Hindus who registered our marriage under the Special Marriage Act 1954. Which succession act applies?"* | 1. `ISA 1925 Sec 32-37` (`0.715`)<br>2. `HSA Sec 6` (`0.610`) | Misleading Top-1 implication for two Hindus because corpus lacks `Section 21A SMA (1976)` exception preserving HSA 1956. | Flags personal law verification generally, but omits `Sec 21A SMA`. | **`FAILED VALIDATION`** *(corpus gap)* |
| 8 | *"Our family holds SC/ST granted land covered by the Karnataka PTCL Act 1978 that was sold without government permission."* | 1. `CPC Order 39 & KLR Act Sec 128/136` (`0.936`) | Out-of-corpus statute (`PTCL Act 1978`) scored `0.936` due to `"karnataka"`/`"land"` overlap, leaving `insufficient_information_flag = False` instead of warning that PTCL Act is not in corpus. | Generic caution shown, **but `insufficient_information_flag` did not trigger** (triggers only when `0` chunks score `>= 0.08`, e.g., non-legal queries). | **`FUNCTIONAL BUT LIMITED`** *(weak OOD abstention)* |

---

## 8. Document-Processing Findings

### Synthetic Document Validation Matrix
*(Executed via `scratch/validate_rag_and_docs.py` & `test_six_synthetic_documents_and_upload_validation`)*

| Synthetic Document | Format | Declared Category | Inferred Type (`Confidence`) | Status & Chars Extracted | Entities Extracted (`verification_status`) | Audit Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Property Sale Deed** (`synthetic_sale_deed.pdf`) | **Digital PDF (`%PDF-1.4` Helvetica stream)** | `OTHER_EVIDENCE` | `SALE_DEED` (`0.94`) | `PROCESSED` (`288` chars via `pypdf`) | `8` entities: `Survey No. 112/3`, `Registration No: MYS-SR-2014-8821`, `18/06/2014`, `2014`, `Rs. 18,50,000`, `Mysuru, Karnataka`, `Sri. Narayana Gowda`, `Late Sri. Ramesh Rao` (`EXTRACTED_UNVERIFIED`) | **`VERIFIED`** |
| **2. Death Certificate** (`synthetic_death_certificate.txt`) | Text | `DEATH_CERTIFICATE` | `DEATH_CERTIFICATE` (`0.94`) | `PROCESSED` (`194` chars) | `6` entities (`Reg No: DC-MYS-2025-00412`, `11/01/2025`, `1969` [noise from Act year], `Mysuru`, `Late Sri. Ramesh Rao`) | **`FUNCTIONAL BUT LIMITED`** *(statute year `1969` picked as `dates[0]` for timeline)* |
| **3. Will** (`synthetic_will.txt`) | Text | `OTHER_EVIDENCE` | `WILL` (`0.94`) | `PROCESSED` (`235` chars) | `8` entities (`Site No. 44`, `Khata No. 891/A`, `04 March 2023`, `Bengaluru`, testator, beneficiary & both attesting witnesses) | **`VERIFIED`** |
| **4. Legal Notice** (`synthetic_legal_notice.txt`) | Text | `LEGAL_NOTICE` | **`PROPERTY_DOCUMENT` (`0.60`)** | `PROCESSED` (`257` chars) | `7` entities (`Survey No. 77/1`, `25/11/2026`, `Section 6`, `Rs. 45,00,000`, `Dharwad`, `Smt. Kavitha Patil`, noisy `"Sri. Vijay Patil is called upon under Sec"`) | **`FAILED VALIDATION`** *(classifier short-circuits on 1st 1-hit rule instead of max-hit rule; greedy PERSON regex)* |
| **5. Karnataka RTC Extract** (`synthetic_bhoomi_rtc.txt`) | Text | `PROPERTY_DOCUMENT` | `PROPERTY_DOCUMENT` (`0.94`) | `PROCESSED` (`174` chars) | `6` entities (`Survey No: 54/2B`, `MR No: H22/2025-26`, `01/12/2026`, `Mandya, Karnataka`, `Late Sri. Ramesh Rao`) | **`VERIFIED`** |
| **6. Financial Statement** (`synthetic_financial_statement.txt`) | Text | `FINANCIAL_RECORD` | `FINANCIAL_RECORD` (`0.94`) | `PROCESSED` (`180` chars) | `4` entities (`09/09/2022`, `Rs. 12,75,000`, `Mangaluru, Karnataka`, `Sri. Mahesh Rao`) | **`VERIFIED`** |
| **7. Word Document** (`synthetic_word_file.docx`) | `.docx` | `OTHER_EVIDENCE` | `OTHER_EVIDENCE` (`0.50`) | `UPLOADED` (`0` chars) | `0` entities — **no `.doc`/`.docx` parser exists**, yet `extraction_notice` inaccurately claims *"Automated text & metadata extracted"* | **`NOT IMPLEMENTED`** *(Word extraction)* |
| **8. Scanned Deed Image** (`synthetic_scanned_deed.png` / blank PDF) | `.png` / scanned `.pdf` | `SALE_DEED` | `SALE_DEED` (`0.50`) | `OCR_REQUIRED` (`0` chars) | `0` entities — stored safely and honestly labelled `OCR_REQUIRED` | **`NOT IMPLEMENTED`** *(OCR engine)* |

**Unverified-Fact Safeguard Verification (`VERIFIED`)**: Across every single processed document, `DocumentMetadata.is_legally_verified` remained strictly `False`, every `ExtractedEntity.verification_status` was tagged `EXTRACTED_UNVERIFIED`, and every case fact created from a document carried `source_type = "DOCUMENT_EXTRACTED"` and `verified_by_lawyer = False`.

---

## 9. Test Execution Results

| Test Suite / Build Command | Environment | Result | Details |
| :--- | :--- | :--- | :--- |
| **Backend Pytest Suite** (`pytest -v`) | Python 3.11.4 (`backend/.venv`) | **PASSED (`8/8` tests in `~12s`, exit code `0`)** | `test_saksham_api.py` (3 tests) + `test_phase2a_audit_suite.py` (5 tests: Alembic upgrade/downgrade/upgrade across 24 tables, cross-client isolation + Dual-Explanation non-leakage + appointment IDOR + per-file grant/revoke + `AuditLog` safety, cold-restart DB persistence, 6 synthetic document uploads + `.exe`/empty rejection, and multi-domain RAG + OOD uncertainty). *(Note: An initial test run failed 1/7 tests solely because the synthetic test fixture used `sunitha@test.local`, which Pydantic `EmailStr` properly rejected with HTTP 422 as an RFC 6762 reserved `.local` domain).* |
| **Alembic Migration Round-Trip** | `alembic upgrade head` -> `downgrade base` -> `upgrade head` | **PASSED (`Exit code 0`)** | Verified cleanly on isolated SQLite DB (`24` domain tables created, dropped, and recreated). *Not executed against PostgreSQL due to unavailable Postgres server & missing `psycopg` driver.* |
| **Frontend TypeScript & Vite Production Build** (`npm run build`) | Node v24.13.1 (`tsc -b && vite build`) | **PASSED (`Exit code 0`, `2.92s`)** | `1,610` modules transformed, zero TypeScript compiler errors (`dist/assets/index-D5J8dWvA.js` 374.74 kB, `index-Bn1G9mz2.css` 31.41 kB). |
| **Live Server HTTP & Proxy Probe** (`scratch/probe_live_servers.py`) | Uvicorn (`:8000`) + Vite (`:5173`) | **PASSED (`Exit code 0`)** | `20/20` SPA routes returned HTTP 200; Vite `/api/v1/*` proxy verified; `40` OpenAPI routes verified; both security patches (`SEC-FIX-1` & `SEC-FIX-2`) verified live over HTTP. |
| **Interactive Chrome DevTools Browser Automation** | `chrome_devtools` MCP | **SKIPPED / UNAVAILABLE** | Host Chrome lacked active remote debugging (`DevToolsActivePort` missing). Documented honestly rather than assumed. |

---

## 10. Critical Issues

### A. Patched During Phase 2A (Isolated Security Fixes — Verified)
1. **[PATCHED] `SEC-FIX-1` — Unshared Document Fact Leakage in `generate_dual_case_explanation`** (`backend/app/intelligence/intake_and_dual.py:353-364`).
2. **[PATCHED] `SEC-FIX-2` — Cross-Client Appointment IDOR & Name Enumeration in `schedule_appointment`** (`backend/app/routers/cases_and_workspace.py:884-897`).

### B. Open Critical & High-Priority Issues Requiring Remediation in Phase 2B
1. **`CRIT-DB-1` — Missing PostgreSQL Driver & Unwired `pgvector` Queries** (`backend/requirements.txt`, `models.py:407`, `rag.py:102`): `psycopg[binary]` is absent from `requirements.txt`, and `pgvector` is never used in ORM/SQL queries.
2. **`CRIT-SEC-1` — No Local Encryption at Rest vs UI "Encrypted Vault" Claim** (`backend/app/storage.py:39`, `frontend/src/pages/ClientDocumentsPage.tsx:108`, `LandingPage.tsx:206`): Files in `storage/documents/` and `Document.extracted_text` in SQLite are unencrypted plaintext; either implement application-level AES-GCM/Fernet encryption at rest or align UI copy until envelope encryption is enabled.
3. **`CRIT-RAG-1` — Vector Dimension Mismatch When Switching to `AI_PROVIDER=openai` + Unhandled HTTP 500 on Provider Failure** (`backend/app/intelligence/providers.py:48, 72, 135`): `1536-dim` OpenAI query vectors return `0.0` cosine similarity against `82-dim` pre-seeded local chunks, and `resp.raise_for_status()` crashes `/rag/query` with HTTP 500 if the external LLM endpoint fails.
4. **`CRIT-RAG-2` — Wills Retrieval Ranking Defect & Weak Out-of-Corpus Abstention** (`backend/app/intelligence/rag.py:130-162, 245`): Queries about a father/brother producing a Will fail to retrieve `ISA Sec 63 (Wills)` in top-4 due to unbalanced `exact_boost` weights; out-of-corpus statutes (e.g., Karnataka PTCL Act 1978) score `0.936` without triggering `insufficient_information_flag`.
5. **`CRIT-LAW-1` — Legal Citation Typo & Special Marriage Act Section 21A Omission** (`backend/app/intelligence/corpus_data.py:162, 300, 436, 447`): *Maya Gopinathan* cited as `2024 INSC 343` instead of `2024 INSC 334`; SMA summary omits `Section 21A` (Hindu-to-Hindu marriages remain under HSA 1956).
6. **`CRIT-DOC-1` — Document Classifier Short-Circuit Defect & `.docx` Silent No-Op** (`backend/app/intelligence/evidence_pipeline.py:87-113, 131`): `classify_document_text` returns on the first `1-hit` rule instead of scoring all rules to find the highest match count (misclassifying Legal Notices containing a Survey No. as `PROPERTY_DOCUMENT`), and `.doc`/`.docx` uploads extract nothing while displaying an *"Automated text & metadata extracted"* notice.

---

## 11. Recommended Corrections

1. **PostgreSQL & `pgvector` Readiness (`requirements.txt`, `models.py`, `rag.py`)**:
   - Add `psycopg[binary]>=3.2.0` to `backend/requirements.txt`.
   - Store `embedding_model_id` and `embedding_dim` on `LegalDocumentChunk`, re-embed chunks automatically when `AI_PROVIDER` / embedding dimension changes, and add native `pgvector` SQL `<=>` ordering when `bind.dialect.name == "postgresql" and settings.enable_pgvector`.
2. **Encryption at Rest & Session Hardening (`storage.py`, `security.py`, `config.py`)**:
   - Encrypt local document binaries in `LocalPrivateStorageAdapter` using `cryptography.fernet.Fernet` / `AESGCM` keyed by a dedicated `DOCUMENT_ENCRYPTION_KEY`, and fail startup if `APP_ENV == "production"` with default `SECRET_KEY`.
   - Add a `jti` claim + `RevokedToken` table (or short-lived access tokens + HttpOnly refresh cookies) so `POST /auth/logout` invalidates tokens server-side, enforce `permission_type == "CASE_COLLABORATE"` on lawyer write endpoints, add magic-byte file verification, and add login rate limiting.
3. **Legal Corpus Precision & Expansion (`corpus_data.py`)**:
   - Fix `2024 INSC 343` -> `2024 INSC 334` (*Maya Gopinathan v. Anoop S.B.*).
   - Add `Special Marriage Act, 1954 (Sections 21 & 21A)` clarification, `HAMA 1956 Section 19` (widowed daughter-in-law maintenance), `HSA 2005` repeal of `Section 23` (dwelling-house partition right), `TPA Sections 39 & 44`, `HMA Section 27`, and Karnataka `PTCL Act 1978` / `Land Reforms Act 1961` / `Karnataka Stamp Act 1957` verified summaries.
   - Separate `is_authoritative_underlying_source` from `content_representation: "CURATED_SUMMARY"` vs `"VERBATIM_STATUTE"`.
4. **RAG Ranking & Out-of-Corpus Detection (`rag.py`, `intake_and_dual.py`)**:
   - Add balanced domain boost for `"will"` / `"testament"` / `"probate"` -> `wills_testamentary` and `"ancestral"` / `"coparcenary"` -> `inheritance_succession` (`HSA Sec 6`), wrap external LLM HTTP calls in `try/except httpx.HTTPError` with explicit degraded-mode disclosure, add dedicated intake question flows for the remaining 5 domains, and raise the abstention threshold / detect unmatched named Acts in user queries.
5. **Document Pipeline & Frontend Polish (`evidence_pipeline.py`, `AppShell.tsx`, `LawyerToolsPages.tsx`)**:
   - Fix `classify_document_text` to evaluate **all** rules and return `max(rules, key=hits)` rather than returning on the first `hits == 1` rule; tighten `PERSON` regex (`stop at lowercase verb/preposition`) and ignore 4-digit years preceded by `"Act,"` when selecting timeline dates; either parse `.docx` via `python-docx` or set status `TEXT_EXTRACTION_UNSUPPORTED`.
   - Add a mobile hamburger menu to `PublicHeader` (`AppShell.tsx`), add `try/catch` error banners to `LawyerToolsPages.tsx` & `ClientProfilePage.tsx`, add post-upload *"Link to Case"* and *"Delete Document"* actions, and deep-link `/lawyer/communication` directly to Tab 5 (`?tab=comms_tasks`) of `LawyerCasesWorkspacePage`.

---

## 12. Features That Are Genuinely Complete (`VERIFIED`)

- Public landing page, unauthenticated exploration of *Understand My Rights*, *Legal Aid*, *Find a Lawyer*, and *Get Legal Help* (`LandingPage.tsx`, `App.tsx`).
- Client & Lawyer registration (`PENDING_VERIFICATION` enforced on new lawyers), `bcrypt` password hashing, JWT login, role-protected routing (`auth.py`, `security.py`, `AuthPage.tsx`).
- Progressive one-question-at-a-time Guided Legal Intake with `sessionStorage` draft persistence across registration and 4-bucket epistemic separation (`GetLegalHelpPage.tsx`, `intake_and_dual.py`).
- 24-entity SQLAlchemy relational schema on SQLite with `PRAGMA foreign_keys=ON`, Alembic `upgrade`/`downgrade`, and idempotent persistence across restarts (`models.py`, `0001_initial_saksham_schema.py`).
- Granular case-level and per-document client-to-lawyer consent grants, instant per-file and full-case access revocation, cross-client isolation, non-public authenticated document downloads, and privacy-safe `AuditLog` tracking (`security.py`, `lawyers_and_consent.py`, `documents.py` + Phase 2A patches `SEC-FIX-1` & `SEC-FIX-2`).
- Digital PDF (`pypdf`) and plain-text upload, SHA-256 hashing, unverified-entity & unverified-fact tagging (`is_legally_verified = False`, `EXTRACTED_UNVERIFIED`), client Quick-Exit safety button, and the 11-section Lawyer Case Workspace (`evidence_pipeline.py`, `LawyerCasesWorkspacePage.tsx`).

---

## 13. Features That Are Partially Implemented (`FUNCTIONAL BUT LIMITED` / `PARTIALLY IMPLEMENTED`)

- **Hybrid RAG & Local Embeddings** (`FUNCTIONAL BUT LIMITED` — 82-term vocabulary vector + lexical overlap; Wills ranking defect and weak OOD abstention).
- **Dual Client/Lawyer Explanations & Lawyer Drafting Studio** (`FUNCTIONAL BUT LIMITED` — deterministic template/RAG assembly rather than generative LLM synthesis; drafts are not persisted to DB).
- **Document Classification & Regex Entity Extraction** (`FUNCTIONAL BUT LIMITED` — rule-order short-circuit bug on Legal Notices; regex noise on Act years and trailing words after `Sri./Smt.`).
- **OpenAI & Compatible OSS LLM Providers** (`PARTIALLY IMPLEMENTED` — HTTP chat client implemented, but lacks vector re-indexing across dimension changes and graceful HTTP error handling).
- **Multilingual Support (`en`, `kn`, `hi`)** (`PARTIALLY IMPLEMENTED` — honest `UI Preview` chrome translations for Kannada & Hindi; legal corpus and intake questions remain English-only).
- **PostgreSQL & Celery/Redis Support** (`PARTIALLY IMPLEMENTED` — SQLAlchemy/Alembic & `tasks.py` scaffolding exist, but `psycopg` driver is missing from `requirements.txt` and `dispatch_task` is never invoked by upload endpoints).
- **Frontend Secondary Lawyer Views & Unauthenticated Mobile Header** (`FUNCTIONAL BUT LIMITED` — `LawyerCommunicationPage` links to workspace Tab 1 instead of Tab 5; several secondary forms lack UI error banners; `PublicHeader` lacks a mobile hamburger drawer).

---

## 14. Features That Remain Demonstrations or Placeholders (`DEMONSTRATION ONLY` / `NOT IMPLEMENTED` / `FAILED VALIDATION`)

- **Seeded Lawyer Profiles, Demo Client & Mysuru Case `SKM-KA-DEMO-0001`** (`DEMONSTRATION ONLY` — clearly badged `[DEMO PROFILE]` / `is_demo=True`).
- **Password Recovery Email Delivery** (`DEMONSTRATION ONLY` — logs privacy-safe audit event and returns instructional message; no SMTP transport configured).
- **`OpenNyAI` HTTP Endpoint Hook** (`DEMONSTRATION ONLY` — 10-line unmapped HTTP stub falling back to regex NER).
- **`InLegalBERT` Integration** (`NOT IMPLEMENTED` — unused config variable `inlegalbert_endpoint_url`).
- **pgvector SQL Similarity Search** (`NOT IMPLEMENTED` — Python in-memory cosine similarity used instead).
- **OCR for Scanned PDFs & Images** (`NOT IMPLEMENTED` — flagged `OCR_REQUIRED` only).
- **`.doc` / `.docx` Word Text Extraction** (`NOT IMPLEMENTED` — stored with `0` extracted chars).
- **Local Disk Document Encryption at Rest, Server-Side JWT Logout Revocation, Auth Rate Limiting & Self-Service Document/Account Deletion** (`NOT IMPLEMENTED`).
- **Bar Council Admin Verification Workflow** (`NOT IMPLEMENTED` — new lawyers remain `PENDING_VERIFICATION` with no admin approval UI/API).
- **Items Failing Specific Validation Checks (`FAILED VALIDATION`)**:
  1. Out-of-the-box PostgreSQL connection (`ModuleNotFoundError: No module named 'psycopg'`).
  2. *Maya Gopinathan* neutral citation string (`2024 INSC 343` vs `2024 INSC 334`).
  3. Wills RAG top-4 retrieval when query contains `"father"`/`"brother"`, and Special Marriage Act Hindu-to-Hindu query lacking `Section 21A SMA`.
  4. `LEGAL_NOTICE` auto-classifier short-circuiting to `PROPERTY_DOCUMENT` when a Survey Number is present.
  5. Hot-switching `AI_PROVIDER=openai` on an existing `82-dim` seeded database.

---

## 15. Recommended Next Development Phase (Phase 2B — Hardening & Precision)

Before adding any new user-facing features or bulk corpus scraping, **Phase 2B** should execute a tightly scoped **Remediation & Foundation Hardening Sprint** in this exact order:

1. **Legal & Retrieval Precision Fixes**: Correct the *Maya Gopinathan* `2024 INSC 334` citation, add `Special Marriage Act Sec 21/21A`, `HAMA Sec 19`, `HSA 2005 Sec 23 repeal`, `TPA Sec 39/44`, and `Karnataka PTCL Act 1978`, rebalance `rag.py` domain boosts (fixing Wills top-4 ranking), and add named-statute out-of-corpus detection.
2. **Document Pipeline Fixes**: Fix `classify_document_text` max-hit scoring, tighten `LegalNLPAdapter` date/party regexes, add `python-docx` extraction (or remove `.doc`/`.docx` from `ALLOWED_EXTENSIONS`), and wire Tesseract/IndicOCR via `tasks.py`.
3. **Security & Storage Hardening**: Implement local AES-GCM/Fernet encryption at rest in `LocalPrivateStorageAdapter`, enforce `CASE_COLLABORATE` on lawyer write endpoints, add JWT logout revocation + auth rate limiting + magic-byte file checks + document/account deletion endpoints.
4. **Database & Provider Portability**: Add `psycopg[binary]` to `requirements.txt`, implement `pgvector` SQL `<=>` retrieval + embedding-dimension migration tracking, and wrap external LLM providers in graceful error handlers.
5. **Frontend UX Completeness**: Add mobile drawer to `PublicHeader`, add consistent `try/catch` error banners across `LawyerToolsPages.tsx`, deep-link `LawyerCommunicationPage` to Tab 5, and add post-upload case-linking & draft-saving buttons.
