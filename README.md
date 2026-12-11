# SAKSHAM
### AI-Assisted Legal Empowerment and Case Management Platform for Women in India
**"Understand your rights. Organise your evidence. Find the help you need."**

SAKSHAM is a unified three-layer legal empowerment, evidence-management, and professional case-collaboration ecosystem designed primarily for women in India (initial regional implementation: **Karnataka**).

Rather than acting as an ungrounded legal chatbot or static lawyer directory, SAKSHAM connects:
1. **Layer A — Client Application**: A calm, jargon-free, mobile-responsive experience guiding women through progressive situational intake, plain-language legal rights, private document storage, free legal-aid referrals (Section 12(c)), and granular file-by-file lawyer consent controls.
2. **Layer B — Lawyer Application**: A high-density professional workspace for Bar-enrolled advocates featuring structured fact provenance, chronological timelines, consented evidence intelligence, statutory/precedent RAG research, and case-grounded drafting outlines.
3. **Layer C — Shared Intelligence & Evidence Infrastructure**: A modular AI orchestration layer, curated Indian statutory & Supreme Court corpus with hybrid retrieval, OpenNyAI/InLegalBERT-ready document entity extraction, and a Dual Explanation Engine serving tailored outputs to clients and advocates from the same case state.

---

## Project Directory Tree

```text
e:\SAKHSAM\
├── .env.example                          # Environment configuration template (DB, Storage, AI, Redis/Celery)
├── .gitignore
├── README.md                             # Setup, execution, feature matrix, limitations & roadmap
├── docs\
│   ├── ARCHITECTURE.md                   # 3-layer architecture, 24-entity schema, RAG & consent design
│   ├── API_DOCUMENTATION.md              # Full REST API reference & RBAC rules
│   ├── PHASE_2A_AUDIT_REPORT.md          # Phase 2A technical, security & legal-knowledge audit
│   ├── PHASE_2A_1_CORRECTION_REPORT.md   # Phase 2A.1 defect correction & stabilisation report
│   └── PHASE_2B_0_PREPARATION_REPORT.md  # Phase 2B.0 migration architecture, source registry & 54-query eval
├── storage\
│   └── documents\                        # Private non-public local object storage directory (dev default)
├── backend\
│   ├── alembic.ini                       # Alembic database migration configuration
│   ├── pytest.ini
│   ├── requirements.txt                  # Python 3.11+ backend dependencies
│   ├── alembic\
│   │   ├── env.py
│   │   ├── script.py.mako
│   │   └── versions\
│   │       └── 0001_initial_saksham_schema.py  # 24-entity DDL + PostgreSQL pgvector extension support
│   ├── app\
│   │   ├── config.py                     # Pydantic Settings environment loader
│   │   ├── crypto.py                     # NIST AES-256-GCM binary & database text authenticated encryption
│   │   ├── database.py                   # SQLAlchemy 2.0 engine & session management
│   │   ├── migrate_encryption.py         # Controlled non-destructive legacy plaintext -> AES-256-GCM migrator
│   │   ├── models.py                     # All 24 relational entities (Users, Cases, Consent, RAG, Audit)
│   │   ├── schemas.py                    # Pydantic v2 request/response validation schemas
│   │   ├── security.py                   # Bcrypt hashing, JWT auth, RBAC, Case/Document consent guards, AuditLog
│   │   ├── storage.py                    # LocalPrivateStorageAdapter & S3StorageAdapter
│   │   ├── tasks.py                      # Celery + Redis dispatcher with inline dev fallback
│   │   ├── seed_demo.py                  # Explicitly badged [DEMO] users, lawyers & Mysuru case seed
│   │   ├── main.py                       # FastAPI application entrypoint & lifespan initialization
│   │   ├── intelligence\
│   │   │   ├── corpus_data.py            # Curated statutes, Supreme Court holdings & Legal Aid directory (10 domains)
│   │   │   ├── governance.py             # Phase 2B.0 legal-source registry schema, 6-domain map & verification rules
│   │   │   ├── source_inventory.py       # Phase 2B.0 28-source atomic inventory & Karnataka/Central gap catalogue
│   │   │   ├── eval_dataset.json         # Phase 2B.0 54-query labelled retrieval & abstention benchmark dataset
│   │   │   ├── retrieval_eval.py         # Repeatable Recall@k, MRR, Precision@k & abstention evaluation runner
│   │   │   ├── providers.py              # Modular LLM/Embedding providers + heuristic legal regex NER
│   │   │   ├── rag.py                    # Ingestion chunker + Hybrid semantic & statutory-section RAG engine
│   │   │   ├── intake_and_dual.py        # Progressive Guided Intake + Dual Explanation + Lawyer Drafting Studio
│   │   │   └── evidence_pipeline.py      # PDF/Text extraction, classification, entity NER & missing-info detector
│   │   └── routers\
│   │       ├── auth.py                   # Client/Lawyer registration, login, recovery, profile & consent audit
│   │       ├── public_knowledge.py       # Public domains, Understand My Rights, Legal Aid, Intake & RAG
│   │       ├── documents.py              # Upload, metadata/entity inspection & permission-checked private download
│   │       ├── lawyers_and_consent.py    # Lawyer directory, consultations & granular revocable permissions
│   │       └── cases_and_workspace.py    # Client/Lawyer dashboards, 11-panel case workspace, tasks & drafting
│   └── tests\
│       ├── conftest.py                   # Isolated temp SQLite DB + dynamic ephemeral AES-256-GCM key fixture
│       ├── test_saksham_api.py           # End-to-end API, RAG, PDF extraction & consent-isolation tests
│       ├── test_phase2a_audit_suite.py   # Phase 2A Alembic, security IDOR/leak, 6-doc & persistence tests
│       ├── test_phase2a_1_corrections.py # Phase 2A.1 encryption, key error, embedding space & RAG regressions
│       └── test_phase2b_0_preparation.py # Phase 2B.0 explicit Alembic DDL, source governance & 54-query eval tests
└── frontend\
    ├── index.html
    ├── package.json
    ├── postcss.config.js
    ├── tailwind.config.js                # SAKSHAM palette (Deep Indigo, Muted Teal, Warm Gold, Lavender, Warm Off-White)
    ├── tsconfig.json
    ├── vite.config.ts                    # Vite config with /api dev proxy to FastAPI
    └── src\
        ├── main.tsx
        ├── App.tsx                       # Role-protected & publicly explorable React Router configuration
        ├── index.css
        ├── api\client.ts                 # Authenticated fetch wrapper & private document stream downloader
        ├── context\AuthContext.tsx       # Auth, role state, system AI mode health & language state
        ├── i18n\translations.ts          # English, Kannada (UI Preview), Hindi (UI Preview) i18n dictionary
        ├── components\
        │   ├── DesignSystem.tsx          # Epistemic badges, verification badges, legal safeguard banners & icons
        │   └── AppShell.tsx              # Public header + persistent desktop sidebar & mobile drawer
        └── pages\
            ├── LandingPage.tsx           # Public landing page with dual Client / Lawyer entry points
            ├── AuthPage.tsx              # Sign in, Client/Lawyer registration, recovery & 1-click Demo sign-in
            ├── ClientDashboardPage.tsx   # Supportive Personal Legal Assistance Centre
            ├── GetLegalHelpPage.tsx      # Progressive one-question-at-a-time intake & 4-bucket epistemic summary
            ├── UnderstandRightsPage.tsx  # Searchable 10-domain rights library + live grounded RAG assistant
            ├── ClientDocumentsPage.tsx   # Private document vault with upload, entity preview & sharing status
            ├── ClientCasesPage.tsx       # Case timeline, plain-language legal brief & per-file lawyer access toggles
            ├── FindLawyerPage.tsx        # Filterable directory ([DEMO] labelled) & granular-consent request modal
            ├── LegalAidPage.tsx          # NALSA, KSLSA, Karnataka DLSAs, TLSCs & Section 12(c)/13 explanation
            ├── ClientProfilePage.tsx     # Preferences, Quick-Exit safety button toggle & live consent/audit log
            ├── LawyerDashboardPage.tsx   # Advocate overview, KPIs, pending consultations, tasks & appointments
            ├── LawyerCasesWorkspacePage.tsx # 11-component professional workspace (facts, evidence, RAG, drafting)
            └── LawyerToolsPages.tsx      # Consultations, Evidence Repo, Research, Drafting, Comms, Calendar, Tasks, Profile
```

---

## Quick Start Instructions

### 1. Environment Configuration & Encryption-at-Rest Key Setup
Copy `.env.example` to `.env` in the project root (`e:\SAKHSAM\.env`) or `backend\.env`.

Out of the box, SAKSHAM runs using SQLite and **Grounded RAG Demonstration Mode** (no paid AI API keys required). However, to protect sensitive client documents and extracted text, **local document uploads require an AES-256-GCM encryption key** loaded strictly from the environment (never hardcoded):

```powershell
# Generate a fresh 32-byte URL-safe base64 AES-256-GCM key:
python -c "import os, base64; print(base64.urlsafe_b64encode(os.urandom(32)).decode())"
```

Set `DOCUMENT_ENCRYPTION_KEY=<generated-key>` (and optional `DOCUMENT_ENCRYPTION_KEY_ID=k1`) in `.env`:
- **How storage encryption works**: Every uploaded file on local disk is encrypted with **AES-256-GCM** (`SKM1\x01` envelope, random 96-bit nonce, AAD bound to `key_id` + `storage_key`). Every `documents.extracted_text` value in SQLite is encrypted separately (`ENC:AES256GCM:v1:<key_id>:...`, AAD bound to `key_id` + `document_id`).
- **Missing or invalid key behaviour**: Public legal guides, intake, and login continue to work, and `/api/v1/health` + the UI accurately report that encryption at rest is unconfigured (`KEY_MISSING` / `KEY_INVALID`). Document uploads and encrypted downloads fail closed with `HTTP 503` rather than writing plaintext to disk or leaking keys/ciphertext.
- **Migrating legacy unencrypted records**: When a valid `DOCUMENT_ENCRYPTION_KEY` is configured, startup automatically upgrades any legacy unencrypted files and plaintext `extracted_text` rows in-place. You can also run the idempotent migration manually:
  ```powershell
  cd e:\SAKHSAM\backend
  .\.venv\Scripts\python.exe -m app.migrate_encryption
  ```
- **Key rotation limitation**: Each encrypted envelope records its `key_id` (`DOCUMENT_ENCRYPTION_KEY_ID`), and decryption currently validates against the single active `DOCUMENT_ENCRYPTION_KEY`. Rotating to a new key requires a dual-key (`PREVIOUS_DOCUMENT_ENCRYPTION_KEY` -> `DOCUMENT_ENCRYPTION_KEY`) re-encryption pass before retiring the old key; swapping the active key without re-encrypting existing blobs causes authenticated GCM tag verification to fail safely with `HTTP 503`.

### 2. Backend Setup & Execution (FastAPI + Python 3.11+)
```powershell
cd e:\SAKHSAM\backend

# Activate existing virtual environment (or create one with: python -m venv .venv)
.\.venv\Scripts\Activate.ps1

# Install dependencies (already installed in backend/.venv)
pip install -r requirements.txt

# Run Alembic database migrations
alembic upgrade head

# Start FastAPI server on http://127.0.0.1:8000
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
- Interactive OpenAPI Swagger UI: `http://127.0.0.1:8000/docs`
- Health & AI Provider Status: `http://127.0.0.1:8000/api/v1/health`

### 3. Frontend Setup & Execution (React + TypeScript + Vite)
Open a second terminal:
```powershell
cd e:\SAKHSAM\frontend

# Install Node dependencies (already installed in frontend/node_modules)
npm install

# Start Vite dev server on http://localhost:5173
npm run dev
```
Open `http://localhost:5173` in your browser.

---

## Clearly Labelled Demonstration Accounts

On startup, SAKSHAM seeds clearly badged `[DEMO]` profiles (never fabricating real advocates or Bar credentials) so you can evaluate both interconnected experiences immediately:

| Role | Email | Password | What It Demonstrates |
| :--- | :--- | :--- | :--- |
| **Demo Client** | `ananya.demo@saksham.example` | `SakshamDemo@123` | Mysuru inheritance & RTC mutation case (`SKM-KA-DEMO-0001`), 1 shared RTC document, 1 private unshared FD document, lawyer document request, and per-file consent toggles. |
| **Demo Verified Lawyer** | `meera.kulkarni.demo@saksham.example` | `SakshamDemo@123` | Consented access to `SKM-KA-DEMO-0001` & shared RTC extract (strictly blocked from Ananya's private unshared FD note!), structured facts, statutory research, and Partition Notice drafting. |
| **Demo Unassigned Lawyer** | `suresh.gowda.demo@saksham.example` | `SakshamDemo@123` | Demonstrates strict case isolation (cannot view `SKM-KA-DEMO-0001` unless Ananya sends a consultation request with explicit consent). |

---

## Database Architecture: Current SQLite Limitations & PostgreSQL + `pgvector` Migration Plan

### Current Local SQLite Limitations
1. **Concurrency**: SQLite uses database-level write locking (`check_same_thread=False`), which is suitable for single-node local development and testing but unsuitable for concurrent multi-user writes or multi-worker Gunicorn/Uvicorn deployments.
2. **In-Python Vector Similarity**: In SQLite mode, `legal_document_chunks.embedding_vector` is stored as a JSON float array accompanied by provider metadata (`embedding_provider`, `embedding_model`, `embedding_dimensions`), and cosine similarity is evaluated in Python across the curated corpus rather than via SQL ANN indexes.
3. **Full-Text Search over Encrypted Extracts**: Because `documents.extracted_text` is encrypted at rest with AES-256-GCM, `?q=` document search decrypts only the authenticated user's authorised documents in memory rather than using an unencrypted SQL `FTS5` index.

### Planned PostgreSQL + `pgvector` Migration Roadmap (Prepared in Phase 2B.0 — Pending Live PostgreSQL Validation)
In Phase 2B.0, `alembic/versions/0001_initial_saksham_schema.py` was upgraded from `Base.metadata.create_all` to **100% explicit, reversible `op.create_table` / `op.drop_table` DDL** across all 24 baseline entities (with zero schema drift verified via `compare_metadata`, and offline PostgreSQL SQL emission verified via `alembic upgrade head --sql`).

**Important Honesty Note:** Docker and PostgreSQL are not installed on the current Windows development host, so **live PostgreSQL execution and SQL-level `pgvector` similarity retrieval (`<=>` operator and HNSW indexing) have NOT been executed or claimed**. When Docker Desktop (`pgvector/pgvector:pg16`) is provisioned in Phase 2B.1:
1. Configure `.env` with `DATABASE_URL=postgresql+psycopg://saksham_user:strong_password@localhost:5432/saksham_db`, `AUTO_CREATE_SCHEMA_ON_STARTUP=false`, and `ENABLE_PGVECTOR=true`.
2. Apply baseline `0001_initial_saksham` + staged governance/pgvector migrations (`0002_legal_source_governance`, `0003_pgvector_configurable_index` aligning `vector(N)` with active `EmbeddingDescriptor.dimensions` and creating a partial HNSW `vector_cosine_ops` index).
3. Run the repeatable 54-query retrieval benchmark (`python -m app.intelligence.retrieval_eval`) before and after enabling SQL `pgvector` retrieval to verify parity and improvement.

---

## Feature Implementation Status Matrix

### Fully Implemented (Initial Foundation Milestone)
- **Public Landing Page & Unauthenticated Exploration**: Dual role entry points, 10 legal assistance areas, Legal Aid Section 12(c) overview, privacy commitments, and open access to *Understand My Rights*, *Legal Aid*, *Find a Lawyer*, and *Get Legal Help* without forced sign-up.
- **Authentication, Profiles & Role-Based Routing**: Client & Lawyer registration, login, logout, password recovery UI/endpoint, client safety "Quick Exit" toggle, and automatic `PENDING_VERIFICATION` status for newly registered advocates.
- **Guided Conversational Intake (`Get Legal Help`)**: Progressive one-question-at-a-time contextual intake across domains, inline document attachment, session draft persistence across registration, and strict 4-bucket epistemic separation (`USER_STATED`, `DOCUMENT_EXTRACTED`, `UNESTABLISHED`, `PRELIMINARY_AI_INTERPRETATION`).
- **24-Entity Relational Schema & Granular Revocable Consent**: Case-level and file-by-file `AccessPermission` + `ConsentRecord` enforcement; lawyers never automatically gain access to all client documents, and revocation terminates access immediately.
- **Private Document Vault & Evidence Intelligence**: File validation, SHA-256 hashing, non-public storage (`LocalPrivateStorageAdapter` + `S3StorageAdapter`), `pypdf` PDF text extraction, 9-category classification, Indian legal entity extraction (Survey/Khata numbers, dates, parties, amounts), and explicit `is_legally_verified = false` safeguards.
- **Curated Indian/Karnataka Legal Corpus, Hybrid RAG & Dual Explanation System**: 10 domains covering Hindu, Muslim, Christian, Special Marriage, PWDVA, BNSS Maintenance, Stridhan, Nominations, Civil/Revenue Remedies, and Legal Aid, generating synchronized plain-language Client views and technical Lawyer briefs.
- **11-Component Lawyer Case Workspace, Research & Drafting Studio**: Structured fact verification, timeline builder, missing-info indicators, client document request dispatch, RAG statutory research, and Partition Notice / KLR Sec 129 Objection / PWDVA Outline drafting templates.

### Partially Implemented (Interfaces & Foundations Ready)
- **Multilingual UI (`en`, `kn`, `hi`)**: Language selector and core navigation/hero strings implemented for English, Kannada, and Hindi with an explicit `UI Preview` honesty badge; full certified legal translation of statutory summaries is pending human legal-linguistic review.
- **OCR for Scanned Images / Non-Text PDFs**: Scanned files are validated, stored securely, and flagged `OCR_REQUIRED` with adapter hooks ready for Tesseract / cloud OCR workers.
- **External LLM & Legal NLP Connectors**: `OpenAIChatProvider`, `compatible` OSS LLM provider, provider-aware embedding space management (`local-domain-bow` 82-d, `openai` 1536-d/3072-d, `compatible`), and heuristic Indian legal regex entity extraction (`heuristic-regex-ner-v1.1`) are implemented and configurable via `.env`. **Note:** `OpenNyAI` and `InLegalBERT` are **not** integrated yet and remain planned future adapters; the system defaults honestly to `GroundedDemonstrationProvider` and deterministic regex extraction when external credentials are not configured.
- **Password Recovery Email Delivery**: Privacy-preserving endpoint and audit workflow implemented; requires production SMTP provider credentials to dispatch live emails.

### Pending Future Milestones
1. **Official Bar Council Verification Workflow**: Admin verification console & Karnataka State Bar Council roll cross-verification pipeline before lifting `PENDING_VERIFICATION` on real advocate accounts.
2. **Authoritative Bulk Corpus Ingestion**: Scheduled ingestion pipelines for India Code XML/PDFs, eCourts / High Court of Karnataka judgments, andamendment diff tracking with `pgvector` HNSW indexing.
3. **Production OCR & Multilingual Vernacular Intake**: Kannada/Hindi voice-to-text and Tesseract/IndicOCR pipeline for scanned Kannada revenue records (Bhoomi RTC / Mutation Register / Sub-Registrar deeds).
4. **End-to-End Encrypted Real-Time Video/Audio Consultations**: WebRTC integration for low-bandwidth consultations.
