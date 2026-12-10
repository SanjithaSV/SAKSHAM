# SAKSHAM — REST API Documentation

Base URL (Development): `http://127.0.0.1:8000/api/v1`  
Interactive OpenAPI / Swagger Docs: `http://127.0.0.1:8000/docs`

Protected endpoints require header: `Authorization: Bearer <access_token>`

---

## 1. System Status
- `GET /health` — Public health check returning environment, storage adapter, NLP provider, and active `ai_provider` / `ai_is_demo_mode` status.

## 2. Authentication, Profiles & Consent Audit (`/auth`)
- `POST /auth/register/client` — Register a new `CLIENT` account (no Aadhaar required) and create `ClientProfile` + initial `ConsentRecord`.
- `POST /auth/register/lawyer` — Register a new `LAWYER` account; creates `LawyerProfile` and `LawyerVerification` strictly in `PENDING_VERIFICATION` state.
- `POST /auth/login` — Authenticate with email & password; returns JWT `access_token` and serialized user/profile bundle.
- `POST /auth/logout` — Records logout event in `AuditLog`.
- `POST /auth/password-recovery` — Initiates privacy-preserving password recovery workflow.
- `GET /auth/me` — Fetch authenticated user and role profile.
- `PUT /auth/me/client-profile` — Update client preferences, Karnataka district, language, and Quick-Exit safety button setting.
- `PUT /auth/me/lawyer-profile` — Update advocate practice cities, experience, bio, fee structure, and Legal Aid referral preference.
- `GET /auth/me/privacy-and-consents` — View active/revoked `ConsentRecord` entries and privacy-safe `AuditLog` history.

## 3. Public Legal Knowledge, Guided Intake & RAG (`/knowledge`)
*(Accessible without mandatory registration; enriches intake with private documents when authenticated)*
- `GET /knowledge/domains` — List all 10 initial legal coverage domains.
- `GET /knowledge/provisions?q=&domain=` — Search or filter curated statutory & Supreme Court reference guides with provenance metadata.
- `GET /knowledge/legal-aid?level=` — List verified NALSA, Karnataka State Legal Services Authority (KSLSA), District Legal Services Authorities (DLSAs), Taluk Legal Services Committees, and Section 12(c)/13 eligibility guidance.
- `POST /knowledge/intake/evaluate` — Progressive conversational intake step: returns the single next contextual question plus separated `user_stated_facts`, `document_extracted_facts`, `unestablished_information`, and `preliminary_ai_interpretations`.
- `POST /knowledge/rag/query` — Execute hybrid semantic + statutory-section RAG synthesis (`audience`: `CLIENT` or `LAWYER`).

## 4. Private Document Vault & Evidence Pipeline (`/documents`)
- `GET /documents/categories` — List all 9 supported legal document categories.
- `POST /documents/upload` — Multipart upload (`file`, `category`, `description`, `case_id`); validates file, computes SHA-256, extracts PDF/text content, runs OpenNyAI-compatible entity extraction, and creates unverified metadata (`is_legally_verified: false`).
- `GET /documents?category=&case_id=&q=` — Returns owned documents for `CLIENT` (with sharing status), or **strictly client-consented** documents (`DOCUMENT_READ`) for `LAWYER`.
- `GET /documents/{document_id}` — Fetch document metadata, extracted entities, and text preview (guarded by `verify_document_access`).
- `GET /documents/{document_id}/download` — Permission-checked binary download stream (returns `403 Forbidden` and logs `DENIED` audit event if unconsented).
- `PUT /documents/{document_id}/link-case/{case_id}` — Link an existing client vault document to a case and trigger case-evidence synthesis.

## 5. Lawyer Discovery, Consultations & Granular Permissions (`/lawyers`)
- `GET /lawyers/directory?q=&district=&specialisation=&legal_aid_only=` — Public lawyer discovery listing verification badges and explicit `[DEMO PROFILE]` disclaimers.
- `POST /lawyers/consultations` — (`CLIENT` only) Send consultation request requiring `explicit_consent_confirmed: true`; creates `ConsentRecord`, `CASE_SUMMARY` permission, and `DOCUMENT_READ` permissions **only** for `shared_document_ids`.
- `GET /lawyers/consultations` — List sent (`CLIENT`) or received (`LAWYER`) consultation requests.
- `POST /lawyers/consultations/{request_id}/respond` — (`LAWYER` only) `ACCEPTED` upgrades case permission to `CASE_COLLABORATE`; `DECLINED` immediately revokes temporary consultation permissions.
- `POST /lawyers/permissions/document-toggle` — (`CLIENT` only) Grant or revoke a lawyer's read access to an individual document at any time.
- `POST /lawyers/permissions/cases/{case_id}/revoke` — (`CLIENT` only) Immediately revoke all case and document permissions granted to a lawyer on a case.

## 6. Dashboards, Shared Case Workspace & Lawyer AI Tools (`/cases`)
- `GET /cases/dashboard/client` — Supportive client dashboard summary, active matters, pending lawyer document requests, appointments, and notifications.
- `GET /cases/dashboard/lawyer` — Advocate KPI metrics, consented cases, incoming consultation requests, tasks, and appointments.
- `GET /cases` — List client's cases or lawyer's actively consented cases.
- `POST /cases` — (`CLIENT` only) Save a Guided Intake session as a structured `Case` with initial `CaseFact` and `CaseTimelineEvent` records.
- `GET /cases/{case_id}` — Full case workspace returning facts, timeline, consented documents, evidence items, research references, messages, tasks, appointments, and synchronized **Dual Explanation** (`client_explanation` + `lawyer_explanation`).
- `POST /cases/{case_id}/facts` — Add client fact or advocate structured investigation note.
- `POST /cases/{case_id}/facts/{fact_id}/verify` — (`LAWYER` only) Toggle counsel verification status on a case fact.
- `POST /cases/{case_id}/timeline` — Add chronological timeline event.
- `POST /cases/{case_id}/research-references` — (`LAWYER` only) Save verified statutory/precedent research note to case.
- `POST /cases/{case_id}/request-client-item` — (`LAWYER` only) Dispatch a document or information request to the client's dashboard, task list, and case thread.
- `POST /cases/{case_id}/messages` — Send case-scoped communication message.
- `POST /cases/workspace/tasks` & `POST /cases/workspace/tasks/{task_id}/toggle` — Create and complete tasks/deadlines.
- `POST /cases/workspace/appointments` — (`LAWYER` only) Schedule consultation appointment with client notification.
- `POST /cases/workspace/drafting` — (`LAWYER` only) Generate case-fact-grounded working draft (`PARTITION_LEGAL_NOTICE`, `REVENUE_MUTATION_OBJECTION`, `PWDVA_RESIDENCE_STRIDHAN_OUTLINE`) with mandatory advocate-verification banner.
