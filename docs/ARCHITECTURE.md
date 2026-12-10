# SAKSHAM — System & Security Architecture

## 1. Three-Layer Architectural Model

```mermaid
flowchart LR
    subgraph LayerA["Layer A: Client Application (Priority UX)"]
        A1["Public Landing & Open Rights Hub"]
        A2["Progressive Guided Intake (Get Legal Help)"]
        A3["Private Document Vault (My Documents)"]
        A4["My Cases & Per-File Consent Toggles"]
        A5["Lawyer Discovery & Legal Aid (Sec 12(c))"]
    end

    subgraph LayerB["Layer B: Lawyer Application"]
        B1["Advocate Dashboard & Verification Banner"]
        B2["11-Section Case Workspace"]
        B3["Consented Evidence Repository"]
        B4["Hybrid RAG Legal Research & Drafting Studio"]
    end

    subgraph LayerC["Layer C: Shared Intelligence & Security Core"]
        C1["RBAC + ConsentRecord + AccessPermission Guard"]
        C2["Hybrid RAG (Semantic Vector + Statutory Keyword)"]
        C3["Dual Explanation Service (Client vs Lawyer Brief)"]
        C4["Evidence Pipeline (pypdf + Legal NER + Timeline)"]
        C5["Privacy-Safe AuditLog & Private Storage Adapter"]
    end

    LayerA --> C1
    LayerB --> C1
    C1 --> C2
    C1 --> C3
    C1 --> C4
    C1 --> C5
```

## 2. Relational Data Architecture (24 Entities)

Implemented in `backend/app/models.py` and migrated via Alembic (`0001_initial_saksham_schema.py`):

1. **`User`**: Core authentication identity (`CLIENT`, `LAWYER`, `ADMIN`), bcrypt password hash, language preference, `is_demo` flag.
2. **`ClientProfile`**: State/Karnataka district, taluk/city, contact preference, optional `safety_quick_exit_enabled` flag.
3. **`LawyerProfile`**: Bar enrolment number, State Bar Council, practice districts/courts, specialisations, languages, `verification_status` (`REGISTERED`, `PENDING_VERIFICATION`, `VERIFIED`, `REJECTED`).
4. **`LawyerVerification`**: Verification submission audit trail and reviewer status.
5. **`Case`**: Human-readable reference (`SKM-KA-2026-XXXX`), client owner, optional assigned lawyer, domain category, personal-law context, property-type context, missing-information tracker.
6. **`CaseParticipant`**: Tracks client, assigned lawyer, co-heirs, or opposing parties and active workspace access state.
7. **`ConsultationRequest`**: Links client, lawyer, case, selected `shared_document_ids`, and underlying `ConsentRecord`.
8. **`CaseFact`**: Tagged strictly with `source_type` (`USER_STATED`, `DOCUMENT_EXTRACTED`, `UNESTABLISHED`, `PRELIMINARY_AI_INTERPRETATION`, `LAWYER_NOTE`) and `verified_by_lawyer`.
9. **`CaseTimelineEvent`**: Chronological case events derived from client intake, document dates, workflow events, or counsel notes.
10. **`Document`**: Private storage key, SHA-256 hash, MIME type, 9 legal document categories, `processing_status`, extracted text, and non-verification notice.
11. **`DocumentMetadata`**: Page count, inferred classification & confidence, detected dates/references/parties, and `is_legally_verified` (always `False` on automated extraction).
12. **`ExtractedEntity`**: OpenNyAI-compatible legal entities (`PROPERTY_SURVEY_REF`, `REGISTRATION_NUMBER`, `DATE`, `PERSON`, `MONETARY_AMOUNT`, `STATUTE_REF`, `LOCATION`) tagged `EXTRACTED_UNVERIFIED`.
13. **`EvidenceItem`**: Tracks available evidence vs items `REQUESTED_FROM_CLIENT` by counsel.
14. **`LegalSource`**: Provenance registry distinguishing `STATUTE`, `SUPREME_COURT_JUDGMENT`, and `LEGAL_AID_CHARTER` with authority tiers, amendment notes, and official URLs.
15. **`LegalProvision`**: Domain-categorised statutory/judicial entries storing both plain-language client summaries and technical statutory holdings, personal-law scope, and Karnataka notes.
16. **`LegalDocumentChunk`**: Chunked text, lexical search keywords, portable JSON embedding vector, and PostgreSQL `pgvector` support.
17. **`ResearchReference`**: Case-pinned statutory and precedent analysis notes verified by the advocate.
18. **`Message`**: Case-scoped communication and structured `DOCUMENT_REQUEST` / `INFO_REQUEST` notices.
19. **`Appointment`**: Scheduled video, phone, or in-person consultations.
20. **`Task`**: Client document-upload requests and advocate filing/research deadlines.
21. **`Notification`**: User-scoped activity alerts.
22. **`ConsentRecord`**: Immutable purpose-bound record of client consent grants and revocations.
23. **`AccessPermission`**: Enforces separate `CASE_SUMMARY` / `CASE_COLLABORATE` and per-document `DOCUMENT_READ` permissions.
24. **`AuditLog`**: Privacy-safe security audit trail recording actor role, action, resource ID, and outcome—never logging confidential personal narratives or raw document contents.

## 3. Security, Privacy & Legal Safeguards

- **Zero Automatic Document Exposure**: In `verify_document_access` (`backend/app/security.py`), even an assigned lawyer on an active case receives `HTTP 403 Forbidden` if attempting to view or download a document on that case for which the client has not granted an active `DOCUMENT_READ` `AccessPermission`. Furthermore, `GET /cases/{id}` filters out `DOCUMENT_EXTRACTED` facts and timeline events originating from unshared documents when viewed by a lawyer.
- **Instant Revocation**: Calling `POST /api/v1/lawyers/permissions/cases/{case_id}/revoke` or toggling off a single document immediately deactivates the corresponding `AccessPermission` and `ConsentRecord` rows.
- **No Public Document URLs**: Files are stored outside any static web root (`storage/documents` or private encrypted S3 bucket) under UUID keys and streamed exclusively through `GET /api/v1/documents/{id}/download` after JWT + `AccessPermission` verification.
- **No Mandatory Aadhaar**: Registration and legal-aid preparation never require Aadhaar numbers.
- **Non-Uniform Personal Law Awareness**: Both the corpus and guided intake explicitly account for plural Indian succession frameworks (Hindu Succession Act 1956 + 2005 Amendment, Indian Succession Act 1925, Muslim Personal Law (Shariat) Application Act 1937, Special Marriage Act 1954) and refuse to compute binding inheritance fractions without verified genealogical and title proof.
