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
│   └── API_DOCUMENTATION.md              # Full REST API reference & RBAC rules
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
│   │   ├── database.py                   # SQLAlchemy 2.0 engine & session management
│   │   ├── models.py                     # All 24 relational entities (Users, Cases, Consent, RAG, Audit)
│   │   ├── schemas.py                    # Pydantic v2 request/response validation schemas
│   │   ├── security.py                   # Bcrypt hashing, JWT auth, RBAC, Case/Document consent guards, AuditLog
│   │   ├── storage.py                    # LocalPrivateStorageAdapter & S3StorageAdapter
│   │   ├── tasks.py                      # Celery + Redis dispatcher with inline dev fallback
│   │   ├── seed_demo.py                  # Explicitly badged [DEMO] users, lawyers & Mysuru case seed
│   │   ├── main.py                       # FastAPI application entrypoint & lifespan initialization
│   │   ├── intelligence\
│   │   │   ├── corpus_data.py            # Curated statutes, Supreme Court holdings & Legal Aid directory (10 domains)
│   │   │   ├── providers.py              # Modular LLM/Embedding providers + OpenNyAI/InLegalBERT NLP adapters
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
│       └── test_saksham_api.py           # End-to-end API, RAG, PDF extraction & consent-isolation security tests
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

### 1. Environment Configuration
Copy `.env.example` to `.env` in the project root (`e:\SAKHSAM\.env`) if you wish to customise settings.
Out of the box, SAKSHAM runs in zero-configuration local development mode using SQLite, private local file storage (`storage/documents`), and **Grounded RAG Demonstration Mode** (no paid API keys required).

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

## Production Database Setup (PostgreSQL + `pgvector`)

For production deployments:
1. Provision PostgreSQL 15+ with the `pgvector` extension installed.
2. Create the database and configure `.env`:
   ```env
   DATABASE_URL=postgresql+psycopg://saksham_user:strong_password@localhost:5432/saksham_db
   ENABLE_PGVECTOR=true
   SECRET_KEY=<generate-64-char-random-secret>
   ```
3. Run `alembic upgrade head` inside `backend/`. Migration `0001_initial_saksham` automatically executes `CREATE EXTENSION IF NOT EXISTS vector` and provisions the `embedding_pgvector vector(1536)` column on `legal_document_chunks`.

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
- **External LLM & Legal NLP Connectors**: `OpenAIChatProvider`, `compatible` OSS LLM provider, and `OpenNyAI` / `InLegalBERT` HTTP adapter hooks are implemented and configurable via `.env`; defaults to deterministic local `GroundedDemonstrationProvider` until credentials/endpoints are supplied.
- **Password Recovery Email Delivery**: Privacy-preserving endpoint and audit workflow implemented; requires production SMTP provider credentials to dispatch live emails.

### Pending Future Milestones
1. **Official Bar Council Verification Workflow**: Admin verification console & Karnataka State Bar Council roll cross-verification pipeline before lifting `PENDING_VERIFICATION` on real advocate accounts.
2. **Authoritative Bulk Corpus Ingestion**: Scheduled ingestion pipelines for India Code XML/PDFs, eCourts / High Court of Karnataka judgments, andamendment diff tracking with `pgvector` HNSW indexing.
3. **Production OCR & Multilingual Vernacular Intake**: Kannada/Hindi voice-to-text and Tesseract/IndicOCR pipeline for scanned Kannada revenue records (Bhoomi RTC / Mutation Register / Sub-Registrar deeds).
4. **End-to-End Encrypted Real-Time Video/Audio Consultations**: WebRTC integration for low-bandwidth consultations.
