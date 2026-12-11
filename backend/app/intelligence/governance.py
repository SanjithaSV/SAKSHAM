"""
Phase 2B.0 Legal-Source Governance, 6-Domain Knowledge Map & Metadata Contracts.

Establishes strict provenance, verification status rules, personal-law scoping,
and judicial-holding decomposition BEFORE any corpus expansion or PostgreSQL
pgvector ingestion takes place.

Key Governance Rules:
1. Verification labels are strictly restricted to:
   - SOURCE_NOT_RETRIEVED
   - SOURCE_RETRIEVED
   - SOURCE_VERIFIED
   - PENDING_QUALIFIED_LEGAL_REVIEW
2. SOURCE_VERIFIED means only that the source document and its identifying details
   were checked against the authoritative publication. It NEVER implies that a
   SAKSHAM legal summary or interpretation has been professionally validated.
3. No entry may leave PENDING_QUALIFIED_LEGAL_REVIEW unless a qualified human
   legal reviewer (`reviewer_name`) and `review_date` are recorded.
"""
from enum import Enum
from typing import Dict, List, Optional
from pydantic import BaseModel, Field, model_validator


class VerificationLabel(str, Enum):
    SOURCE_NOT_RETRIEVED = "SOURCE_NOT_RETRIEVED"
    SOURCE_RETRIEVED = "SOURCE_RETRIEVED"
    SOURCE_VERIFIED = "SOURCE_VERIFIED"
    PENDING_QUALIFIED_LEGAL_REVIEW = "PENDING_QUALIFIED_LEGAL_REVIEW"


VERIFICATION_LABEL_DEFINITIONS: Dict[str, str] = {
    VerificationLabel.SOURCE_NOT_RETRIEVED.value: (
        "Candidate legal source identified in the coverage map, but the official "
        "publication text/handle has not yet been retrieved into SAKSHAM's staging repository."
    ),
    VerificationLabel.SOURCE_RETRIEVED.value: (
        "Citation, Act/case number, and scope checked against official or secondary "
        "reference summaries, pending direct pinpointed archival download of the full Gazette/eSCR text."
    ),
    VerificationLabel.SOURCE_VERIFIED.value: (
        "Source document and identifying metadata (title, Act number/citation, issuing authority, "
        "and official repository handle/URL) checked directly against the authoritative publication. "
        "Does NOT mean legal interpretation has been professionally validated."
    ),
    VerificationLabel.PENDING_QUALIFIED_LEGAL_REVIEW.value: (
        "Mandatory safeguard label indicating that the plain-language summary, scope notes, "
        "and statutory exception mapping require sign-off by an enrolled advocate / legal reviewer."
    ),
}


class CanonicalLegalDomain(str, Enum):
    WOMENS_INHERITANCE_AND_SUCCESSION = "womens_inheritance_and_succession"
    PROPERTY_OWNERSHIP_AND_CLASSIFICATION = "property_ownership_and_classification"
    MARRIAGE_RELATED_FINANCIAL_RIGHTS = "marriage_related_financial_rights"
    STRIDHAN_GIFTS_AND_INDIVIDUAL_PROPERTY = "stridhan_gifts_and_individual_property"
    PROPERTY_TRANSACTIONS_PARTITION_AND_REGISTRATION = "property_transactions_partition_and_registration"
    LEGAL_REMEDIES_AND_FREE_LEGAL_AID = "legal_remedies_and_free_legal_aid"


CANONICAL_DOMAIN_SPECS: List[Dict] = [
    {
        "domain_id": CanonicalLegalDomain.WOMENS_INHERITANCE_AND_SUCCESSION.value,
        "title": "Women's Inheritance and Succession Rights",
        "mapped_ui_categories": ["inheritance_succession", "wills_testamentary"],
        "key_distinctions": [
            "Hindu Mitakshara coparcenary (HSA Sec 6) vs Hindu intestate Class I/female devolution (HSA Sec 8, 15)",
            "Muslim Personal Law (Shariat Act 1937 — Sunni Hanafi vs Shia Ithna Ashari Quranic sharers & 1/3rd bequest limit)",
            "Christian & Parsi succession under Indian Succession Act, 1925 (Part V Ch II vs Ch III)",
            "Special Marriage Act, 1954 Sec 21 (ISA applies) vs Sec 21A exception (two Hindus remain under HSA 1956)",
            "Intestate devolution vs testamentary Wills execution & attestation (ISA Sec 59, 61, 63; BSA Sec 67)",
            "Repeal of former HSA Section 23 dwelling-house partition restriction by Act 39 of 2005",
        ],
    },
    {
        "domain_id": CanonicalLegalDomain.PROPERTY_OWNERSHIP_AND_CLASSIFICATION.value,
        "title": "Property Ownership and Classification",
        "mapped_ui_categories": ["ancestral_self_acquired"],
        "key_distinctions": [
            "Ancestral / undivided Mitakshara coparcenary property vs self-acquired / separate property",
            "Female Hindu's full absolute ownership under HSA Sec 14(1) vs restricted instrument grant under Sec 14(2)",
            "Individual ownership vs joint tenancy / tenancy-in-common",
            "Karnataka SC/ST Government-granted land subject to non-alienation under PTCL Act, 1978",
            "Karnataka agricultural tenancy & Land Tribunal occupancy rights under Karnataka Land Reforms Act, 1961",
            "Nature and date of acquisition (including pre-20-12-2004 registered partitions/decrees)",
        ],
    },
    {
        "domain_id": CanonicalLegalDomain.MARRIAGE_RELATED_FINANCIAL_RIGHTS.value,
        "title": "Marriage-Related Financial Rights",
        "mapped_ui_categories": [
            "marriage_divorce_maintenance",
            "matrimonial_residence",
            "financial_assets_nominations",
        ],
        "key_distinctions": [
            "Secular summary maintenance (BNSS Sec 144 / ex-CrPC Sec 125) vs personal-law alimony (HMA Sec 24/25, SMA Sec 36/37)",
            "Widowed Hindu daughter-in-law's maintenance right against father-in-law / coparcenary estate (HAMA Sec 19)",
            "Disposal of joint matrimonial property presented at/about marriage (HMA Sec 27)",
            "Right to reside in shared household regardless of title (PWDVA Sec 2(s), 17, 19; Satish Chander Ahuja)",
            "Custodial trustee nominees (Banking Reg Act Sec 45ZA, Companies Act Sec 72) vs Insurance Act Sec 39(7) beneficial nominees",
        ],
    },
    {
        "domain_id": CanonicalLegalDomain.STRIDHAN_GIFTS_AND_INDIVIDUAL_PROPERTY.value,
        "title": "Stridhan, Gifts and Individual Property",
        "mapped_ui_categories": ["stridhan_property"],
        "key_distinctions": [
            "Exclusive ownership of Stridhan gifts/jewellery before, at, or during marriage (HSA Sec 14, Pratibha Rani, Maya Gopinathan 2024 INSC 334)",
            "Trusteeship liability of husband/in-laws (PWDVA Sec 19(8) civil return order; BNS Sec 316 criminal breach of trust)",
            "Valid gift of immovable property requiring registered instrument & attestation (TPA Sec 122 & 123)",
        ],
    },
    {
        "domain_id": CanonicalLegalDomain.PROPERTY_TRANSACTIONS_PARTITION_AND_REGISTRATION.value,
        "title": "Property Transactions, Partition and Registration",
        "mapped_ui_categories": ["joint_ownership_partition"],
        "key_distinctions": [
            "Compulsory registration of Partition Deeds, Release/Relinquishment Deeds & Gift Deeds >= Rs. 100 (Registration Act Sec 17(1)(b) & Sec 49)",
            "Protection of woman's maintenance right against transferees with notice or gratuitous transferees (TPA Sec 39)",
            "Protection of undivided family dwelling-house against stranger co-share purchasers (TPA Sec 44; Partition Act Sec 4)",
            "Karnataka Stamp Act, 1957 concessional family stamp schedules (Art 39 Partition, Art 45 Release) & Kaveri EC checks",
        ],
    },
    {
        "domain_id": CanonicalLegalDomain.LEGAL_REMEDIES_AND_FREE_LEGAL_AID.value,
        "title": "Legal Remedies and Free Legal Aid",
        "mapped_ui_categories": ["property_disputes_remedies", "free_legal_aid"],
        "key_distinctions": [
            "Civil Suit for Partition / Declaration & Order XXXIX Rules 1-2 CPC temporary injunction + TPA Sec 52 lis pendens",
            "Fiscal revenue mutation challenges before Tahsildar / Assistant Commissioner (KLR Act 1964 Sec 128, 129, 136(2)) vs Civil Court title jurisdiction",
            "Assistant Commissioner restoration petition for alienated SC/ST granted land (Karnataka PTCL Act Sec 4 & 5, as amended by Act 30 of 2023)",
            "Income-independent eligibility of women to apply for free legal aid (LSA Act Sec 12(c)) subject to Sec 13(1) prima facie assessment via NALSA/KSLSA/DLSA/TLSC",
        ],
    },
]

UI_CATEGORY_TO_CANONICAL_DOMAIN: Dict[str, str] = {
    ui_cat: spec["domain_id"]
    for spec in CANONICAL_DOMAIN_SPECS
    for ui_cat in spec["mapped_ui_categories"]
}


class SourceType(str, Enum):
    CENTRAL_STATUTE = "CENTRAL_STATUTE"
    STATE_STATUTE = "STATE_STATUTE"
    STATUTORY_AMENDMENT = "STATUTORY_AMENDMENT"
    SUPREME_COURT_JUDGMENT = "SUPREME_COURT_JUDGMENT"
    HIGH_COURT_JUDGMENT = "HIGH_COURT_JUDGMENT"
    LEGAL_AID_AUTHORITY = "LEGAL_AID_AUTHORITY"


class PersonalLawFramework(str, Enum):
    HINDU_MITAKSHARA = "HINDU_MITAKSHARA"
    HINDU_GENERAL = "HINDU_GENERAL"
    MUSLIM_SUNNI_HANAFI = "MUSLIM_SUNNI_HANAFI"
    MUSLIM_SHIA_ITHNA_ASHARI = "MUSLIM_SHIA_ITHNA_ASHARI"
    CHRISTIAN_ISA = "CHRISTIAN_ISA"
    PARSI_ISA = "PARSI_ISA"
    SPECIAL_MARRIAGE_SEC21 = "SPECIAL_MARRIAGE_SEC21"
    SPECIAL_MARRIAGE_SEC21A_HINDU = "SPECIAL_MARRIAGE_SEC21A_HINDU"
    SECULAR_ALL_COMMUNITIES = "SECULAR_ALL_COMMUNITIES"


class SuccessionMode(str, Enum):
    INTESTATE = "INTESTATE"
    TESTAMENTARY = "TESTAMENTARY"
    BOTH = "BOTH"
    NON_SUCCESSION = "NON_SUCCESSION"


class PropertyClassification(str, Enum):
    ANCESTRAL_COPARCENARY = "ANCESTRAL_COPARCENARY"
    SELF_ACQUIRED = "SELF_ACQUIRED"
    INDIVIDUAL_ABSOLUTE = "INDIVIDUAL_ABSOLUTE"
    JOINT_CO_OWNERSHIP = "JOINT_CO_OWNERSHIP"
    STRIDHAN_EXCLUSIVE = "STRIDHAN_EXCLUSIVE"
    SHARED_HOUSEHOLD = "SHARED_HOUSEHOLD"
    SC_ST_GRANTED_LAND = "SC_ST_GRANTED_LAND"
    AGRICULTURAL_TENANCY_OCCUPANCY = "AGRICULTURAL_TENANCY_OCCUPANCY"
    FINANCIAL_NOMINATION_ASSET = "FINANCIAL_NOMINATION_ASSET"
    NOT_APPLICABLE = "NOT_APPLICABLE"


class CorpusIngestionState(str, Enum):
    INDEXED_SUMMARY = "INDEXED_SUMMARY"
    PARTIAL_CROSS_REFERENCE = "PARTIAL_CROSS_REFERENCE"
    CANDIDATE_NOT_YET_INDEXED = "CANDIDATE_NOT_YET_INDEXED"


class JudgmentDecomposition(BaseModel):
    """Prevents narrow judicial observations from being overstated as universal rules."""
    facts_context: str
    legal_questions: List[str]
    holding_and_ratio: str
    relevant_provisions: List[str]
    court_and_bench: str
    subsequent_treatment: str


class LegalSourceRegistryEntry(BaseModel):
    """
    Canonical Phase 2B Legal-Source Registry Schema.
    Designed to map cleanly onto the planned `legal_source_registry` table in Phase 2B.1.
    """
    registry_id: str = Field(..., pattern=r"^SRC-(IND|KA|SC|INST)-[A-Z0-9_]+$")
    legacy_source_code: Optional[str] = None
    title: str
    issuing_authority: str
    source_type: SourceType
    identifier: str  # Act No. / Year / Neutral or SCC Citation
    official_url: Optional[str] = None
    jurisdiction: str
    canonical_domains: List[CanonicalLegalDomain]
    personal_law_frameworks: List[PersonalLawFramework]
    enactment_or_decision_date: Optional[str] = None
    commencement_date: Optional[str] = None
    amendment_info: Optional[str] = None
    key_provisions_in_scope: List[str]
    retrieval_date: Optional[str] = None
    source_check_status: VerificationLabel
    legal_review_status: VerificationLabel = VerificationLabel.PENDING_QUALIFIED_LEGAL_REVIEW
    corpus_ingestion_state: CorpusIngestionState
    content_representation: str = Field(
        default="SAKSHAM_CURATED_SUMMARY",
        description="SAKSHAM_CURATED_SUMMARY | VERBATIM_PRIMARY_TEXT | METADATA_ONLY_NOT_INGESTED",
    )
    provenance_and_license: str
    reviewer_name: Optional[str] = None
    review_date: Optional[str] = None
    judgment_details: Optional[JudgmentDecomposition] = None
    known_scope_caveats: List[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _enforce_verification_honesty(self) -> "LegalSourceRegistryEntry":
        allowed_source_checks = {
            VerificationLabel.SOURCE_NOT_RETRIEVED,
            VerificationLabel.SOURCE_RETRIEVED,
            VerificationLabel.SOURCE_VERIFIED,
        }
        if self.source_check_status not in allowed_source_checks:
            raise ValueError(
                f"source_check_status must be one of {[s.value for s in allowed_source_checks]}"
            )
        if self.source_check_status == VerificationLabel.SOURCE_VERIFIED and not self.official_url:
            raise ValueError("SOURCE_VERIFIED requires a non-empty official_url.")
        if self.source_check_status == VerificationLabel.SOURCE_NOT_RETRIEVED and self.retrieval_date is not None:
            raise ValueError("SOURCE_NOT_RETRIEVED entries must not claim a retrieval_date.")
        if self.reviewer_name is None and self.legal_review_status != VerificationLabel.PENDING_QUALIFIED_LEGAL_REVIEW:
            raise ValueError(
                "Entries without a named qualified human legal reviewer MUST remain PENDING_QUALIFIED_LEGAL_REVIEW."
            )
        return self


class ChunkGovernanceMetadata(BaseModel):
    """
    Phase 2B.1 Target Chunk Metadata Contract for hybrid SQL + pgvector retrieval.
    Preserves both legal-applicability filters and provider-aware embedding coordinates.
    """
    registry_id: str
    provision_or_para_id: str
    jurisdiction: str
    canonical_domain: CanonicalLegalDomain
    ui_domain_category: str
    personal_law_frameworks: List[PersonalLawFramework]
    succession_mode: SuccessionMode
    property_classifications: List[PropertyClassification]
    authority_tier: str
    effective_or_decision_date: Optional[str] = None
    source_check_status: VerificationLabel
    legal_review_status: VerificationLabel = VerificationLabel.PENDING_QUALIFIED_LEGAL_REVIEW
    embedding_provider: Optional[str] = None
    embedding_model: Optional[str] = None
    embedding_dimensions: Optional[int] = None
