# SAKSHAM — Phase 2B.0 Preparation Report (Migration Architecture, Legal-Source Governance & Retrieval Evaluation)

**Date:** 2026-12-11  
**Baseline Commit & Branch:** `e9e6128` on `main` (*Phase 2A.1: AES-256-GCM encryption at rest, citation fix (2024 INSC 334), provider-aware embeddings, RAG ranking/abstention, weighted doc classification, regression tests and report*)  
**Completed Prerequisite:** Phase 2A.1 (`docs/PHASE_2A_1_CORRECTION_REPORT.md`, 16/16 backend tests + TypeScript/Vite build passing)  
**Deferred Milestone Status:** **Phase 2A.2 has NOT been implemented or claimed complete.** All outstanding Phase 2A.2 production-readiness items are explicitly tracked in Section 10 below.  
**PostgreSQL / Docker Runtime Status:** **NOT AVAILABLE ON HOST (`docker`, `psql`, `pg_ctl` absent from `PATH`).** Zero PostgreSQL or `pgvector` live integration tests were claimed or attempted in Phase 2B.0.

---

## 1. Baseline Commit, Branch & Backup Verification

- **Git Branch & Commit:** `main` @ `e9e6128` (remote `https://github.com/SanjithaSV/SAKSHAM.git`).
- **Pre-Work Non-Destructive Backup:** Created at `scratch/backup_pre_phase2b_0/` containing `saksham.db` (`712,704` bytes, stamped at Alembic revision `0001_initial_saksham` with all 24 domain tables) and `storage/documents/`.
- **SQLite Baseline Preservation:** `backend/saksham.db` was **never executed against, overwritten, or mutated** during Phase 2B.0. All migration tests and benchmark runs executed strictly against isolated `tmp_path` or `:memory:` SQLite databases.

---

## 2. Database Architecture Findings

### 2.1 SQLAlchemy Models (`backend/app/models.py`)
Inspection of all **24 relational entities** (`users`, `client_profiles`, `lawyer_profiles`, `lawyer_verifications`, `cases`, `case_participants`, `consultation_requests`, `case_facts`, `case_timeline_events`, `documents`, `document_metadata`, `extracted_entities`, `evidence_items`, `legal_sources`, `legal_provisions`, `legal_document_chunks`, `research_references`, `messages`, `appointments`, `tasks`, `notifications`, `consent_records`, `access_permissions`, `audit_logs`) confirmed:
- **Primary & Foreign Keys:** All 24 tables use `String(36)` UUID primary keys (`default=new_uuid`), avoiding SQLite vs PostgreSQL `SERIAL`/`IDENTITY` sequence collisions during future cross-database data migration.
- **Timestamps:** All timestamp columns declare `DateTime(timezone=True)` with UTC defaults (`datetime.now(timezone.utc)`), mapping cleanly to PostgreSQL `TIMESTAMP WITH TIME ZONE`.
- **JSON Columns:** Portable `sqlalchemy.JSON` is used across 14 columns (including `legal_document_chunks.embedding_vector` and `metadata_json`), storing JSON text in SQLite and `JSON` (upgradeable to `JSONB` for GIN metadata filtering) in PostgreSQL.
- **Topological Dependency Hierarchy (5 Tiers):**
  - *Tier 0 (Root tables):* `audit_logs`, `legal_sources`, `users`
  - *Tier 1:* `cases`, `client_profiles`, `lawyer_profiles`, `legal_provisions`, `notifications`
  - *Tier 2:* `appointments`, `case_participants`, `consent_records`, `documents`, `lawyer_verifications`, `legal_document_chunks`, `research_references`, `tasks`
  - *Tier 3:* `access_permissions`, `case_facts`, `case_timeline_events`, `consultation_requests`, `document_metadata`, `evidence_items`, `extracted_entities`
  - *Tier 4:* `messages` (references `evidence_items.id` via `ON DELETE SET NULL`)

### 2.2 Alembic Configuration & Migration Defects Identified (`alembic/env.py`, `0001_initial_saksham_schema.py`)
1. **`Base.metadata.create_all` Anti-Pattern in `0001_initial_saksham_schema.py`:**
   - Previously, `upgrade()` executed `Base.metadata.create_all(bind=bind)` and `downgrade()` executed `Base.metadata.drop_all(bind=bind)`.
   - **Defect A (Historical Schema Drift):** `create_all` reflects live Python models at execution time rather than freezing the historical schema of revision `0001_initial_saksham`. Adding any column in a future revision `0002` would cause `0001` to create that column prematurely and break `0002` with `DuplicateColumnError`.
   - **Defect B (Broken Offline `--sql` Mode):** `Base.metadata.create_all(bind=op.get_bind())` cannot emit deterministic Alembic `op.create_table` scripts in offline mode (`alembic upgrade head --sql`).
   - **Defect C (Hardcoded `vector(1536)` Side-Effect):** `0001` previously appended `ALTER TABLE legal_document_chunks ADD COLUMN IF NOT EXISTS embedding_pgvector vector(1536)`, hardcoding 1536 dimensions regardless of whether the active `EmbeddingDescriptor` uses 82-d, 768-d, 1536-d, or 3072-d vectors, and lacked any corresponding `downgrade()` step.
2. **Unconditional Startup `create_all` in `backend/app/main.py`:**
   - `lifespan()` previously ran `Base.metadata.create_all(bind=engine)` unconditionally for every database URL, which would bypass Alembic version governance on PostgreSQL.
3. **Database Access Patterns (`database.py`, `rag.py`, `routers/documents.py`):**
   - `database.py` configures `check_same_thread=False` and `PRAGMA foreign_keys=ON` for SQLite; PostgreSQL pool sizing (`pool_size`, `max_overflow`, `pool_timeout`) is not yet tuned.
   - `rag.py` loads all `LegalDocumentChunk` rows into Python memory (`query.all()`) to compute cosine similarity and token overlap. While fast for 22 chunks, this is $O(N)$ per request and must transition to SQL `pgvector` ANN + PostgreSQL full-text search in Phase 2B.1.

---

## 3. Migration Architecture Refactored & Pending PostgreSQL Boundaries

### 3.1 Implemented & Tested in Phase 2B.0 (SQLite + Offline Dialect DDL)
- **Explicit, Frozen, Reversible Baseline DDL (`backend/alembic/versions/0001_initial_saksham_schema.py`):**
  - Replaced `Base.metadata.create_all` and `Base.metadata.drop_all` with **explicit `op.create_table(...)` and `op.create_index(...)` operations** across all 24 tables in strict 5-tier topological FK order, paired with reverse-topological `op.drop_index(...)` and `op.drop_table(...)` in `downgrade()`.
  - Verified **zero schema drift** (`compare_metadata(mc, Base.metadata) == []`) against `backend/app/models.py`.
  - Preserved revision ID `0001_initial_saksham` with 100% column/index parity so existing `backend/saksham.db` remains untouched and valid.
- **Alembic Environment Hardening (`backend/alembic/env.py`):**
  - Added `compare_type=True`, aligned `render_as_batch=url.startswith("sqlite")` in both offline and online modes, and enabled clean URL overrides for `--sql` offline dialect checks.
  - Verified offline PostgreSQL DDL generation (`DATABASE_URL=postgresql+psycopg://... alembic upgrade head --sql`) exits with code `0`.
- **Startup DDL Guard (`backend/app/config.py`, `backend/app/main.py`):**
  - Added `AUTO_CREATE_SCHEMA_ON_STARTUP` (default `true`, restricted in `main.py` to `sqlite` URLs only) so PostgreSQL deployments strictly use Alembic migrations.

### 3.2 Migrations Explicitly Marked `PENDING` (Cannot Be Validated Without Live PostgreSQL)
Per Phase 2B.0 rules, the following two migrations are **designed and specified, NOT executed or claimed tested**:
1. **`0002_legal_source_governance` (*Pending Phase 2B.1*):** Adds relational `legal_source_registry` columns/table (`issuing_authority`, `identifier`, `enactment_or_decision_date`, `commencement_date`, `retrieval_date`, `source_check_status`, `legal_review_status`, `reviewer_name`, `review_date`, `judgment_decomposition_json`) and structured applicability columns on `legal_provisions` (`canonical_domain`, `personal_law_frameworks_json`, `succession_mode`, `property_classifications_json`).
2. **`0003_pgvector_configurable_index` (*Pending Phase 2B.1 — Requires Live PostgreSQL + `pgvector`*):** Executes `CREATE EXTENSION IF NOT EXISTS vector`, creates an `embedding_spaces` registry table + typed `pgvector` column/table matching the configured `PGVECTOR_DIMENSIONS` / active `EmbeddingDescriptor`, and builds an HNSW `vector_cosine_ops` index.

---

## 4. Legal-Source Registry & Metadata Design (`backend/app/intelligence/governance.py`)

Implemented as a strict Pydantic v2 governance contract (`LegalSourceRegistryEntry`, `JudgmentDecomposition`, `ChunkGovernanceMetadata`) enforcing:

### 4.1 Verification Status Rules
Only the four mandated verification labels exist in `VerificationLabel`:
- `SOURCE_NOT_RETRIEVED`: Identified in coverage map, official text/handle not yet fetched into staging.
- `SOURCE_RETRIEVED`: Citation, Act/case number, and scope checked against official or authoritative summaries; direct pinpointed full-text archival handle/PDF pending.
- `SOURCE_VERIFIED`: Source title, Act/citation identifier, issuing authority, and official repository handle/URL checked directly against the authoritative publication. **Explicitly defined as NOT meaning professional legal validation of SAKSHAM's summary.**
- `PENDING_QUALIFIED_LEGAL_REVIEW`: Mandatory legal-review state enforced by `@model_validator` whenever `reviewer_name is None`.

### 4.2 Judicial Precedent Decomposition (`JudgmentDecomposition`)
Every registered court judgment separates:
1. `facts_context` (specific factual matrix before the Court),
2. `legal_questions` (issues framed),
3. `holding_and_ratio` (binding *ratio decidendi* without overgeneralizing narrow observations),
4. `relevant_provisions`,
5. `court_and_bench`, and
6. `subsequent_treatment`.

### 4.3 Chunk Governance Metadata (`ChunkGovernanceMetadata`)
Defines the target Phase 2B.1 per-chunk metadata contract preserving: `registry_id`, `provision_or_para_id`, `jurisdiction`, `canonical_domain`, `ui_domain_category`, `personal_law_frameworks`, `succession_mode` (`INTESTATE` | `TESTAMENTARY` | `BOTH` | `NON_SUCCESSION`), `property_classifications`, `authority_tier`, `effective_or_decision_date`, `source_check_status`, `legal_review_status`, and provider-aware embedding coordinates (`embedding_provider`, `embedding_model`, `embedding_dimensions`).

---

## 5. Legal-Domain Coverage Matrix (6 Canonical Domains)

| # | Canonical Domain ID & Title | Mapped Existing UI Categories | Personal-Law & Ownership Distinctions Preserved | Current Indexed Coverage vs Staged Gaps |
| :--- | :--- | :--- | :--- | :--- |
| **1** | `womens_inheritance_and_succession`<br>**Women's Inheritance and Succession Rights** | `inheritance_succession`, `wills_testamentary` | Hindu Mitakshara coparcenary (`HSA Sec 6`) vs Hindu Class I/female devolution (`Sec 8, 15`); Muslim Shariat (`Sunni Hanafi` vs `Shia` sharers & `1/3rd` bequest cap); Christian/Parsi (`ISA 1925`); Special Marriage Act (`Sec 21` vs `Sec 21A` Hindu exception); Wills attestation (`ISA Sec 63`, `BSA Sec 67`). | **Indexed (Summaries):** `HSA Sec 6, 8, 15, 30`, *Vineeta Sharma*, `ISA Sec 32-37, 59-63`, `Shariat Act Sec 2`.<br>**Gaps Staged:** `SMA Sec 21A` exception, `HSA 2005` repeal of `Sec 23`, standalone `Sec 15(1)/(2)` female devolution (*Arunachala Gounder*), Parsi intestacy. |
| **2** | `property_ownership_and_classification`<br>**Property Ownership and Classification** | `ancestral_self_acquired` | Ancestral coparcenary vs self-acquired property; female Hindu absolute ownership (`HSA Sec 14(1)`) vs restricted grant (`Sec 14(2)`); individual vs joint ownership; Karnataka SC/ST granted land (`PTCL Act`); Land Tribunal tenancy occupancy (`KLR Reforms Act 1961`). | **Indexed (Summaries):** `HSA Sec 8 & 14(1)`, fiscal nature of Karnataka Khata/RTC.<br>**Gaps Staged:** `HSA Sec 14(2)` exception, **Karnataka PTCL Act, 1978 (incl. 2023 Amendment Act 30 of 2023)**, **Karnataka Land Reforms Act, 1961 (`Sec 24, 48A, 61`)**. |
| **3** | `marriage_related_financial_rights`<br>**Marriage-Related Financial Rights** | `marriage_divorce_maintenance`, `matrimonial_residence`, `financial_assets_nominations` | Secular maintenance (`BNSS Sec 144`) vs personal-law alimony (`HMA Sec 24/25`, `SMA Sec 36/37`); widowed daughter-in-law coparcenary maintenance (`HAMA Sec 19`); joint wedding gifts (`HMA Sec 27`); shared household residence regardless of title (`PWDVA Sec 17/19`); trustee nominees (`Sec 45ZA`) vs insurance beneficial nominees (`Sec 39(7)`). | **Indexed (Summaries):** `BNSS Sec 144`, *Rajnesh v. Neha*, `PWDVA Sec 2(s), 17, 19`, *Satish Chander Ahuja*, *Sarbati Devi*, *Shakti Yezdani*.<br>**Gaps Staged:** **`HAMA Sec 19` (widowed daughter-in-law)**, **`HMA Sec 27` (joint marriage property)**, `PWDVA Sec 18, 20, 21, 22`, Muslim Mahr/divorce maintenance (`1986 Act` / *Danial Latifi*). |
| **4** | `stridhan_gifts_and_individual_property`<br>**Stridhan, Gifts and Individual Property** | `stridhan_property` | Woman's exclusive Stridhan ownership vs groom-specific gifts; trusteeship of husband/in-laws (`PWDVA Sec 19(8)`, `BNS Sec 316`); registered immovable gifts (`TPA Sec 122-123`) vs Muslim oral *Hiba* (`TPA Sec 129`). | **Indexed (Summaries):** `HSA Sec 14`, `PWDVA Sec 19(8)`, *Pratibha Rani*, *Maya Gopinathan* (`2024 INSC 334`), `BNS Sec 316` ref.<br>**Gaps Staged:** **`TPA Sec 122-129` (Gift Deeds)**, Dowry Prohibition Act, 1961 (`Sec 6` statutory trust for bride). |
| **5** | `property_transactions_partition_and_registration`<br>**Property Transactions, Partition and Registration** | `joint_ownership_partition` | Compulsory registration of partition/release deeds `>= Rs. 100` (`Reg Act Sec 17 & 49`); maintenance charge enforcement against transferees (`TPA Sec 39`); family dwelling-house protection against stranger buyers (`TPA Sec 44`, `Partition Act Sec 4`); Karnataka family stamp duty schedules. | **Indexed (Summaries):** `Registration Act Sec 17(1)(b), 18, 49` + `Partition Act` ref.<br>**Gaps Staged:** **`TPA Sec 39`**, **`TPA Sec 44`**, **`Partition Act Sec 4`**, **`HSA Sec 23` repeal**, **Karnataka Stamp Act, 1957 (`Art 28, 39, 45`)**. |
| **6** | `legal_remedies_and_free_legal_aid`<br>**Legal Remedies and Free Legal Aid** | `property_disputes_remedies`, `free_legal_aid` | Civil Partition/Declaration Suits & Temporary Injunctions (`CPC Order 39`, `TPA Sec 52`) vs Karnataka fiscal revenue appeals (`KLR Act 1964 Sec 128, 129, 136(2)`); Assistant Commissioner PTCL restoration (`PTCL Sec 5`); income-independent women's legal aid (`LSA Act Sec 12(c)`) subject to `Sec 13(1)` prima facie review. | **Indexed (Summaries):** `CPC Order 39 Rules 1-2`, `KLR Act 1964 Sec 128, 129, 136`, `LSA Act Sec 12(c) & 13(1)`, 9 verified NALSA/KSLSA/DLSA/Sakhi entries.<br>**Gaps Staged:** Atomic separation of `KLR Act 1964` (`Sec 135` civil-suit proviso), `PTCL Sec 5/5A` AC/DC restoration remedy, `Limitation Act, 1963` (`Art 59, 65, 110`). |

---

## 6. Initial Legal-Source Inventory (`backend/app/intelligence/source_inventory.py`)

Populated and Pydantic-validated with **28 atomic primary legal sources** (`14 SOURCE_VERIFIED`, `13 SOURCE_RETRIEVED`, `1 SOURCE_NOT_RETRIEVED`; **28/28 `PENDING_QUALIFIED_LEGAL_REVIEW`**):

| Registry ID | Title & Identifier | Jurisdiction | Official URL | Source Check Status | Legal Review Status | Corpus State |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `SRC-IND-HSA_1956` | Hindu Succession Act, 1956 (`Act 30 of 1956`) | India (Union) | `https://www.indiacode.nic.in/handle/123456789/1713` | `SOURCE_VERIFIED` | `PENDING_QUALIFIED_LEGAL_REVIEW` | `INDEXED_SUMMARY` |
| `SRC-IND-HSA_AMEND_2005` | Hindu Succession (Amendment) Act, 2005 (`Act 39 of 2005`, incl. Sec 23 repeal) | India (Union) | `https://www.indiacode.nic.in/handle/123456789/1713` | `SOURCE_VERIFIED` | `PENDING_QUALIFIED_LEGAL_REVIEW` | `PARTIAL_CROSS_REFERENCE` |
| `SRC-IND-ISA_1925` | Indian Succession Act, 1925 (`Act 39 of 1925`) | India (Union) | `https://www.indiacode.nic.in/handle/123456789/2385` | `SOURCE_VERIFIED` | `PENDING_QUALIFIED_LEGAL_REVIEW` | `INDEXED_SUMMARY` |
| `SRC-IND-SHARIAT_1937` | Muslim Personal Law (Shariat) Application Act, 1937 (`Act 26 of 1937`) | India (Union) | `https://www.indiacode.nic.in/handle/123456789/2303` | `SOURCE_VERIFIED` | `PENDING_QUALIFIED_LEGAL_REVIEW` | `INDEXED_SUMMARY` |
| `SRC-IND-SMA_1954` | Special Marriage Act, 1954 (`Act 43 of 1954`, Sec 21 & 21A) | India (Union) | `https://www.indiacode.nic.in/` | `SOURCE_RETRIEVED` | `PENDING_QUALIFIED_LEGAL_REVIEW` | `PARTIAL_CROSS_REFERENCE` |
| `SRC-IND-HMA_1955` | Hindu Marriage Act, 1955 (`Act 25 of 1955`, Sec 24, 25, 27) | India (Union) | `https://www.indiacode.nic.in/handle/123456789/1560` | `SOURCE_VERIFIED` | `PENDING_QUALIFIED_LEGAL_REVIEW` | `PARTIAL_CROSS_REFERENCE` |
| `SRC-IND-HAMA_1956` | Hindu Adoptions and Maintenance Act, 1956 (`Act 78 of 1956`, Sec 18-22) | India (Union) | `https://www.indiacode.nic.in/handle/123456789/1574` | `SOURCE_VERIFIED` | `PENDING_QUALIFIED_LEGAL_REVIEW` | `PARTIAL_CROSS_REFERENCE` |
| `SRC-IND-TPA_1882` | Transfer of Property Act, 1882 (`Act 4 of 1882`, Sec 39, 44, 52, 54, 122-123) | India (Union) | `https://www.indiacode.nic.in/handle/123456789/2338` | `SOURCE_VERIFIED` | `PENDING_QUALIFIED_LEGAL_REVIEW` | `PARTIAL_CROSS_REFERENCE` |
| `SRC-IND-REG_ACT_1908` | Registration Act, 1908 (`Act 16 of 1908`, Sec 17, 18, 49) | India (Union) | `https://www.indiacode.nic.in/handle/123456789/15937` | `SOURCE_VERIFIED` | `PENDING_QUALIFIED_LEGAL_REVIEW` | `INDEXED_SUMMARY` |
| `SRC-IND-PARTITION_ACT_1893` | Partition Act, 1893 (`Act 4 of 1893`, Sec 2-4) | India (Union) | *(Not yet fetched)* | `SOURCE_NOT_RETRIEVED` | `PENDING_QUALIFIED_LEGAL_REVIEW` | `PARTIAL_CROSS_REFERENCE` |
| `SRC-IND-PWDVA_2005` | Protection of Women from Domestic Violence Act, 2005 (`Act 43 of 2005`) | India (Union) | `https://www.indiacode.nic.in/handle/123456789/2021` | `SOURCE_VERIFIED` | `PENDING_QUALIFIED_LEGAL_REVIEW` | `INDEXED_SUMMARY` |
| `SRC-IND-BNSS_2023` | Bharatiya Nagarik Suraksha Sanhita, 2023 (`Act 46 of 2023`, Sec 144) | India (Union) | `https://www.indiacode.nic.in/` | `SOURCE_RETRIEVED` | `PENDING_QUALIFIED_LEGAL_REVIEW` | `INDEXED_SUMMARY` |
| `SRC-IND-BSA_2023` | Bharatiya Sakshya Adhiniyam, 2023 (`Act 47 of 2023`, Sec 67) | India (Union) | `https://www.indiacode.nic.in/` | `SOURCE_RETRIEVED` | `PENDING_QUALIFIED_LEGAL_REVIEW` | `PARTIAL_CROSS_REFERENCE` |
| `SRC-IND-BNS_2023` | Bharatiya Nyaya Sanhita, 2023 (`Act 45 of 2023`, Sec 316) | India (Union) | `https://www.indiacode.nic.in/` | `SOURCE_RETRIEVED` | `PENDING_QUALIFIED_LEGAL_REVIEW` | `PARTIAL_CROSS_REFERENCE` |
| `SRC-IND-CPC_1908` | Code of Civil Procedure, 1908 (`Act 5 of 1908`, Order XX R.18, Order XXXIX) | India (Union) | `https://www.indiacode.nic.in/` | `SOURCE_RETRIEVED` | `PENDING_QUALIFIED_LEGAL_REVIEW` | `INDEXED_SUMMARY` |
| `SRC-IND-LSA_ACT_1987` | Legal Services Authorities Act, 1987 (`Act 39 of 1987`, Sec 12(c), 13) | India (Union) | `https://www.indiacode.nic.in/handle/123456789/1908` | `SOURCE_VERIFIED` | `PENDING_QUALIFIED_LEGAL_REVIEW` | `INDEXED_SUMMARY` |
| `SRC-KA-KLR_REVENUE_1964` | Karnataka Land Revenue Act, 1964 (`Karnataka Act 12 of 1964`) | Karnataka | `https://www.indiacode.nic.in/handle/123456789/7815` | `SOURCE_VERIFIED` | `PENDING_QUALIFIED_LEGAL_REVIEW` | `INDEXED_SUMMARY` |
| `SRC-KA-PTCL_1978` | Karnataka SC/ST (Prohibition of Transfer of Certain Lands) Act, 1978 (`Karnataka Act 2 of 1979`, as amended by `Karnataka Act 30 of 2023`) | Karnataka | `https://dpal.kar.nic.in/` | `SOURCE_RETRIEVED` | `PENDING_QUALIFIED_LEGAL_REVIEW` | `CANDIDATE_NOT_YET_INDEXED` |
| `SRC-KA-LAND_REFORMS_1961` | Karnataka Land Reforms Act, 1961 (`Karnataka Act 10 of 1962`) | Karnataka | `https://www.indiacode.nic.in/handle/123456789/7744` | `SOURCE_VERIFIED` | `PENDING_QUALIFIED_LEGAL_REVIEW` | `CANDIDATE_NOT_YET_INDEXED` |
| `SRC-KA-STAMP_ACT_1957` | Karnataka Stamp Act, 1957 (`Karnataka Act 34 of 1957`) | Karnataka | `https://www.indiacode.nic.in/handle/123456789/7936` | `SOURCE_VERIFIED` | `PENDING_QUALIFIED_LEGAL_REVIEW` | `CANDIDATE_NOT_YET_INDEXED` |
| `SRC-SC-VINEETA_SHARMA_2020` | *Vineeta Sharma v. Rakesh Sharma*, `(2020) 9 SCC 1` / `2020 INSC 497` | India (SC) | `https://main.sci.gov.in/` | `SOURCE_RETRIEVED` | `PENDING_QUALIFIED_LEGAL_REVIEW` | `INDEXED_SUMMARY` |
| `SRC-SC-ARUNACHALA_GOUNDER_2022` | *Arunachala Gounder v. Ponnusamy*, `(2022) 11 SCC 520` / `2022 INSC 72` | India (SC) | `https://main.sci.gov.in/` | `SOURCE_RETRIEVED` | `PENDING_QUALIFIED_LEGAL_REVIEW` | `PARTIAL_CROSS_REFERENCE` |
| `SRC-SC-PRATIBHA_RANI_1985` | *Pratibha Rani v. Suraj Kumar*, `(1985) 2 SCC 370` / `1985 INSC 53` | India (SC) | `https://main.sci.gov.in/` | `SOURCE_RETRIEVED` | `PENDING_QUALIFIED_LEGAL_REVIEW` | `INDEXED_SUMMARY` |
| `SRC-SC-MAYA_GOPINATHAN_2024` | *Maya Gopinathan v. Anoop S.B.*, `2024 INSC 334` | India (SC) | `https://main.sci.gov.in/` | `SOURCE_RETRIEVED` | `PENDING_QUALIFIED_LEGAL_REVIEW` | `INDEXED_SUMMARY` |
| `SRC-SC-RAJNESH_NEHA_2021` | *Rajnesh v. Neha*, `(2021) 2 SCC 324` / `2020 INSC 631` | India (SC) | `https://main.sci.gov.in/` | `SOURCE_RETRIEVED` | `PENDING_QUALIFIED_LEGAL_REVIEW` | `INDEXED_SUMMARY` |
| `SRC-SC-SATISH_CHANDER_AHUJA_2021` | *Satish Chander Ahuja v. Sneha Ahuja*, `(2021) 1 SCC 414` / `2020 INSC 596` | India (SC) | `https://main.sci.gov.in/` | `SOURCE_RETRIEVED` | `PENDING_QUALIFIED_LEGAL_REVIEW` | `INDEXED_SUMMARY` |
| `SRC-SC-SHAKTI_YEZDANI_2024` | *Shakti Yezdani v. Jayanand Jayant Salgaonkar*, `(2024) 4 SCC 642` / `2023 INSC 1076` | India (SC) | `https://main.sci.gov.in/` | `SOURCE_RETRIEVED` | `PENDING_QUALIFIED_LEGAL_REVIEW` | `INDEXED_SUMMARY` |
| `SRC-INST-NALSA_KSLSA` | NALSA & Karnataka State Legal Services Authority (KSLSA) Directory | India & KA | `https://kslsa.kar.nic.in/` | `SOURCE_VERIFIED` | `PENDING_QUALIFIED_LEGAL_REVIEW` | `INDEXED_SUMMARY` |

---

## 7. Retrieval Evaluation Dataset & Baseline Metrics (`eval_dataset.json`, `retrieval_eval.py`)

### 7.1 Dataset Composition
- **File:** `backend/app/intelligence/eval_dataset.json` (`phase-2b.0-v1`)
- **Total Labelled Queries:** **54 queries** (`9` queries in each of the `6` canonical legal domains).
- **Archetype Distribution:** `STATUTE_NAMED` (31), `CONFLICTING_OR_CONDITIONAL` (19), `KARNATAKA_SPECIFIC` (17), `STRAIGHTFORWARD` (15), `OUT_OF_CORPUS` (9), `CODE_MIXED_COLLOQUIAL` Hinglish/Kanglish (6), `INCOMPLETE_FACTS` (3).
- **Split:** `35` answerable `IN_CORPUS` queries + `19` abstention-expected queries (`9 OUT_OF_CORPUS`, `7 PARTIAL_COVERAGE`, `3 INCOMPLETE_FACTS`).

### 7.2 Repeatable Baseline Metrics (Current 11-Provision SQLite + 82-d Local Embedding Baseline)
Executed via `python -m app.intelligence.retrieval_eval` and enforced in CI via `tests/test_phase2b_0_preparation.py`:

| Metric | Measured Baseline Value | Interpretation |
| :--- | :--- | :--- |
| **Recall@1 (`IN_CORPUS`, n=35)** | **`0.9714` (`34/35`)** | 34 of 35 in-corpus queries rank the primary relevant provision #1. |
| **Recall@3 (`IN_CORPUS`, n=35)** | **`1.0000` (`35/35`)** | All 35 in-corpus queries retrieve the relevant provision within top 3. |
| **Recall@4 (`IN_CORPUS`, n=35)** | **`1.0000` (`35/35`)** | Complete top-4 recall on currently covered topics. |
| **Mean Reciprocal Rank (`MRR`)** | **`0.9857`** | Single rank-2 inversion (`EVAL-005`) lowers MRR from `1.0` to `0.9857`. |
| **Precision@1 (`IN_CORPUS`)** | **`0.9714`** | High top-1 precision; `Precision@3` is `0.5238` because the current corpus has ~1–2 relevant provisions per domain while `top_k=4` returns up to 4 provisions. |
| **Out-of-Corpus Abstention Rate (`n=9`)** | **`1.0000` (`9/9`)** | Correctly flags `MISSING_SOURCE` on `PTCL Act 1978`, `Karnataka Land Reforms Act 1961`, `Karnataka Stamp Act 1957`, `Benami Act`, `Maternity Benefit Act`, `Dowry Prohibition Act`, `RERA`, `SARFAESI`, and `POSH Act`. |
| **Partial-Coverage Abstention Rate (`n=7`)** | **`0.8571` (`6/7`)** | Correctly flags `SMA Sec 21A`, `HAMA Sec 19`, `HMA Sec 27`, `TPA Sec 122/123`, `TPA Sec 39`, `TPA Sec 44`; misses `EVAL-043` (`HSA Sec 23` repeal — see Section 8). |
| **Incomplete-Facts Abstention Rate (`n=3`)** | **`0.0000` (`0/3`)** | Single-shot `/rag/query` shows `uncertainty_notice` but does not set `insufficient_information_flag=True` on `EVAL-009`, `EVAL-015`, `EVAL-033`. |
| **False-Abstention Rate (`n=35`)** | **`0.0000` (`0/35`)** | Zero answerable in-corpus queries were falsely suppressed. |
| **Citation Correctness Rate (`n=54`)** | **`1.0000` (`54/54`)** | 100% of returned citations map to stored corpus entries; zero fabricated citations; zero `2024 INSC 343` regressions. |

*(Important Caveat: These metrics measure retrieval ranking and abstention behaviour on the 54-query benchmark; they do NOT establish independent legal accuracy of the underlying summaries.)*

---

## 8. Known Legal and Technical Gaps

1. **Personal-Law Ranking Inversion (`EVAL-005`):** Querying Christian intestate succession (*"Christian father died intestate without a Will"*) ranked `HSA Sec 8` at `#1` and `ISA Sec 32-37` at `#2` because `_compute_legal_intent_boost` boosts `ancestral_self_acquired` (`HSA Sec 8`) on `"intestate"` + `"without a will"` without filtering on `personal_law_frameworks` (`CHRISTIAN_ISA` vs `HINDU_GENERAL`).
2. **Act-Level vs Section-Level Coverage Detection (`EVAL-043` & Unnamed-Act Queries):**
   - `analyze_query_corpus_coverage` checks statute names at the Act level, so asking about *repeal of Section 23 of the Hindu Succession Act* (`EVAL-043`) is treated as `COVERED` even though Section 23's repeal is not yet in `HSA_1956`'s summary text.
   - Similarly, if a user describes an out-of-corpus issue colloquially *without* naming the Act (e.g., *"SC/ST granted land sold 25 years ago"* without typing `"PTCL"`), regex statute detection will not trigger `MISSING_SOURCE` until concept-level coverage thresholds and the PTCL provision itself are added in Phase 2B.1/2B.2.
3. **Single-Shot `/rag/query` Incomplete-Fact Abstention (`EVAL-009`, `EVAL-015`, `EVAL-033`):** While `evaluate_guided_intake` (`Get Legal Help`) asks progressive follow-up questions and separates `UNESTABLISHED` facts, direct single-shot `/rag/query` calls with insufficient facts return general legal principles with `insufficient_information_flag = False`. Phase 2B.1 should add missing-fact detection to `/rag/query` whenever a user asks for a definitive share/classification without stating personal law or acquisition mode.
4. **Pending Statutory Corpus Additions (Staged in `source_inventory.py`, Not Yet Ingested):**
   - *Special Marriage Act, 1954* (`Sections 21 & 21A`), *HSA 2005 Amendment* (`Section 4` repeal of `Section 23`), *Hindu Marriage Act, 1955* (`Section 27`), *Hindu Adoptions and Maintenance Act, 1956* (`Section 19` with `Sec 19(2)` coparcenary limitation), *Transfer of Property Act, 1882* (`Sections 39, 44, 54, 122-129`), *Partition Act, 1893* (`Section 4`), *Karnataka PTCL Act, 1978* (with `Karnataka Act 30 of 2023` removing time limitation under `Sec 5(1)(c)-(d)`), *Karnataka Land Reforms Act, 1961* (`Sections 24, 48A, 61`), and *Karnataka Stamp Act, 1957* (`Articles 28, 39, 45`).
5. **Native Kannada / Devanagari Script Retrieval:** Colloquial Romanized Kanglish/Hinglish (`EVAL-007`, `EVAL-013`, `EVAL-024`, `EVAL-031`, `EVAL-040`, `EVAL-051`) retrieves accurately when core English legal terms appear, but pure Kannada/Hindi Unicode script queries lack cross-lingual neural embeddings until a multilingual embedding model is configured on PostgreSQL + `pgvector`.

---

## 9. PostgreSQL & `pgvector` Implementation Plan (Phase 2B.1 — Not Yet Executed)

### 9.1 Containerised Provisioning Target
- **Image:** `pgvector/pgvector:pg16` via `docker-compose.yml` (`postgres:16` + compiled `pgvector >= 0.7.0`), persisted on a named volume `saksham_pgdata`, exposed locally on `127.0.0.1:5432`.
- **SQLAlchemy Engine Pool (`database.py`):** For `postgresql+psycopg://`, configure `pool_size=10`, `max_overflow=20`, `pool_timeout=30`, `pool_recycle=1800`, and `pool_pre_ping=True`. Set `AUTO_CREATE_SCHEMA_ON_STARTUP=false`.

### 9.2 Configurable Vector Dimension Strategy (Eliminating Hardcoded `vector(1536)`)
Because `pgvector` HNSW indexes require a known dimension `N` per index while SAKSHAM supports multiple embedding providers (`82-d` local, `768-d` legal/multilingual OSS, `1536-d` `text-embedding-3-small`, `3072-d` `text-embedding-3-large`):
1. Create an `embedding_spaces` table recording `(space_id, provider, model, dimensions, is_active, created_at)`.
2. Store vectors in a dedicated `legal_chunk_embeddings` table keyed by `(chunk_id, space_id)` with `embedding vector` (configured to `PGVECTOR_DIMENSIONS` matching the active `EmbeddingDescriptor.dimensions`, validated before migration/re-indexing), OR maintain side-by-side space-scoped embeddings so switching providers **never silently overwrites** existing vectors from another provider!
3. Enforce SQL `WHERE space_id = :active_space_id` on every similarity query so cross-space vector comparison is structurally impossible in SQL as well as in Python.

### 9.3 Indexing & Hybrid SQL Retrieval Plan
- **Vector Index:** HNSW cosine index (`USING hnsw (embedding vector_cosine_ops) WITH (m = 16, ef_construction = 64)`) for `dimensions <= 2000` (note: `pgvector` `halfvec` HNSW supports `> 2000` dims such as `3072-d` `text-embedding-3-large`).
- **Metadata & Lexical Indexes:** `JSONB` GIN index on `metadata_json` + PostgreSQL `tsvector` GIN index (`to_tsvector('english', content || ' ' || search_keywords)`) for exact statutory-section and keyword matching.
- **Hybrid Query:** Reciprocal Rank Fusion (RRF) / weighted combination in SQL combining `(1 - (e.embedding <=> :query_vec))` cosine similarity with `ts_rank_cd` and structured `personal_law_frameworks` / `jurisdiction` filters, falling back gracefully to SQL `ts_rank_cd` + Python lexical overlap whenever `ENABLE_PGVECTOR=false` or the external embedding API is unreachable.

### 9.4 Non-Destructive SQLite-to-PostgreSQL Data Migration Procedure
1. Back up `backend/saksham.db` and `storage/documents/` and verify SHA-256 checksums.
2. Run `alembic upgrade head` against the target PostgreSQL database (`0001` -> `0002` -> `0003`).
3. Run a deterministic table-copy utility (`app.migrate_sqlite_to_postgres`) iterating through the 24 baseline tables in the exact 5-tier topological FK order (preserving all UUID primary keys, AES-256-GCM `ENC:AES256GCM:v1:...` ciphertexts, `ConsentRecord` / `AccessPermission` graphs, and `AuditLog` entries without decrypting or altering sensitive document payloads).
4. Verify exact row-count parity across all 24 tables and run `reindex_corpus_embeddings(pg_db)` into the active `embedding_spaces` partition.
5. Keep `backend/saksham.db` intact as the read-only local baseline fallback.

---

## 10. Work Explicitly Deferred to Phase 2A.2 (Must Not Be Forgotten)

As confirmed in the Phase 2B Execution Clarification, **Phase 2A.2 is NOT complete**. The following production-readiness items remain open and must be completed before production deployment with real client data:

1. **Field-Level Encryption of Remaining Sensitive Case Data:**
   - Currently, uploaded document binaries and `Document.extracted_text` are encrypted at rest with AES-256-GCM, **but** `Case.summary`, `Case.intake_conversation_json`, `CaseFact.fact_value`, `Message.content`, `ExtractedEntity.entity_value`, and `DocumentMetadata.extraction_summary` remain stored in plaintext in the database.
2. **Encryption Key Rotation, Dual-Key Re-Encryption & Recovery:**
   - Implement dual-key rotation (`PREVIOUS_DOCUMENT_ENCRYPTION_KEY` -> `DOCUMENT_ENCRYPTION_KEY` re-encryption CLI using envelope `key_id`), KMS/Vault secret-provider integration, and documented key-backup/recovery drills.
3. **Authentication & Session Hardening:**
   - Server-side JWT revocation (`jti` denylist / short-lived access tokens + refresh rotation), auth endpoint rate limiting, magic-byte file header verification on uploads, and `CASE_COLLABORATE` vs `CASE_SUMMARY` write-permission enforcement.
4. **Full Browser-Based End-to-End Testing:**
   - Interactive Playwright / Chrome DevTools end-to-end validation across all 21 frontend routes (registration, guided intake, AES-256-GCM upload/preview/download, per-file consent grant & instant revocation, lawyer workspace, and mobile drawer responsiveness).

---

## 11. Phase 2B.0 Test Execution Summary

| Verification Suite | Command | Exact Result |
| :--- | :--- | :--- |
| **Complete Backend Pytest Suite** | `.\.venv\Scripts\pytest.exe -v` | **`19 passed in 33.80s`** (`8` Phase 2A.1 + `5` Phase 2A + `3` Phase 2B.0 + `3` Core API) |
| **Alembic Explicit DDL & Drift Check** | `test_explicit_alembic_migration_zero_drift_and_offline_sql_emission` | **PASSED** (`0` `create_all` calls, `compare_metadata == []`, SQLite upgrade/downgrade + PostgreSQL `--sql` offline script verified) |
| **54-Query Retrieval Benchmark CLI** | `.\.venv\Scripts\python.exe -m app.intelligence.retrieval_eval` | **PASSED** (`54` queries, `28` sources, `Recall@1=0.9714`, `Recall@3=1.0`, `MRR=0.9857`, `OOD Abstention=9/9`) |
| **Frontend TypeScript & Vite Build** | `npm run build` (`tsc -b && vite build`) | **PASSED** (`0` errors, `1610` modules transformed, built in `3.92s`) |
| **Live PostgreSQL / `pgvector` Runtime** | *(Not executed — Docker & Postgres absent on host)* | **NOT TESTED / PENDING PHASE 2B.1** |
