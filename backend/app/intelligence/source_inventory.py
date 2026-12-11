"""
Phase 2B.0 Initial Legal-Source Inventory & Coverage Matrix (India & Karnataka).

IMPORTANT BOUNDARIES:
- This module defines the verified metadata registry and gap inventory for Phase 2B.
- It does NOT bulk-ingest unverified legal texts into the live SQLite database.
- Every entry enforces honest verification labels:
  * SOURCE_VERIFIED: Official title, Act/citation identifier, issuing authority, and
    direct India Code handle or official institutional URL verified on 2026-12-11.
  * SOURCE_RETRIEVED: Statutory/judicial citation and scope checked against official
    or authoritative summaries; pinpointed full-text archival PDF/handle pending.
  * SOURCE_NOT_RETRIEVED: Planned candidate source not yet fetched into staging.
  * PENDING_QUALIFIED_LEGAL_REVIEW: Applied to ALL entries because no enrolled human
    advocate has yet signed off on the SAKSHAM summaries.
"""
from typing import Dict, List

from app.intelligence.governance import (
    CANONICAL_DOMAIN_SPECS,
    CanonicalLegalDomain,
    CorpusIngestionState,
    JudgmentDecomposition,
    LegalSourceRegistryEntry,
    PersonalLawFramework,
    SourceType,
    VerificationLabel,
)


_RAW_SOURCE_INVENTORY: List[Dict] = [
    # ==========================================================================
    # A. CENTRAL LEGISLATION — CURRENTLY INDEXED (CURATED SUMMARIES)
    # ==========================================================================
    {
        "registry_id": "SRC-IND-HSA_1956",
        "legacy_source_code": "HSA_1956",
        "title": "The Hindu Succession Act, 1956",
        "issuing_authority": "Parliament of India (Ministry of Law and Justice)",
        "source_type": SourceType.CENTRAL_STATUTE,
        "identifier": "Act No. 30 of 1956",
        "official_url": "https://www.indiacode.nic.in/handle/123456789/1713",
        "jurisdiction": "India (Union — applies to Hindus, Buddhists, Jains, and Sikhs)",
        "canonical_domains": [
            CanonicalLegalDomain.WOMENS_INHERITANCE_AND_SUCCESSION,
            CanonicalLegalDomain.PROPERTY_OWNERSHIP_AND_CLASSIFICATION,
            CanonicalLegalDomain.STRIDHAN_GIFTS_AND_INDIVIDUAL_PROPERTY,
        ],
        "personal_law_frameworks": [
            PersonalLawFramework.HINDU_MITAKSHARA,
            PersonalLawFramework.HINDU_GENERAL,
            PersonalLawFramework.SPECIAL_MARRIAGE_SEC21A_HINDU,
        ],
        "enactment_or_decision_date": "1956-06-17",
        "commencement_date": "1956-06-17",
        "amendment_info": "Substantially amended by the Hindu Succession (Amendment) Act, 2005 (Act 39 of 2005, w.e.f. 2005-09-09).",
        "key_provisions_in_scope": ["Section 6", "Section 8", "Section 9", "Section 10", "Section 14(1)", "Section 14(2)", "Section 15", "Section 16", "Section 30", "Schedule (Class I & II)"],
        "retrieval_date": "2026-12-11",
        "source_check_status": VerificationLabel.SOURCE_VERIFIED,
        "corpus_ingestion_state": CorpusIngestionState.INDEXED_SUMMARY,
        "content_representation": "SAKSHAM_CURATED_SUMMARY",
        "provenance_and_license": "Official Central Legislation on India Code (Open Government Legislative Public Domain); SAKSHAM plain-language summary pending advocate review.",
        "known_scope_caveats": [
            "Current indexed summary covers Sec 6, 8, 14(1), 15, and 30, but omits detailed Sec 14(2) restricted-grant exception and Sec 15(1) vs Sec 15(2) source-based devolution of a female Hindu's estate.",
            "Current indexed summary does not yet explicitly note the 2005 repeal of former Section 23 (family dwelling-house partition bar).",
        ],
    },
    {
        "registry_id": "SRC-IND-ISA_1925",
        "legacy_source_code": "ISA_1925",
        "title": "The Indian Succession Act, 1925",
        "issuing_authority": "Central Legislature / Parliament of India (Ministry of Law and Justice)",
        "source_type": SourceType.CENTRAL_STATUTE,
        "identifier": "Act No. 39 of 1925",
        "official_url": "https://www.indiacode.nic.in/handle/123456789/2385",
        "jurisdiction": "India (Union)",
        "canonical_domains": [
            CanonicalLegalDomain.WOMENS_INHERITANCE_AND_SUCCESSION,
            CanonicalLegalDomain.LEGAL_REMEDIES_AND_FREE_LEGAL_AID,
        ],
        "personal_law_frameworks": [
            PersonalLawFramework.CHRISTIAN_ISA,
            PersonalLawFramework.PARSI_ISA,
            PersonalLawFramework.SPECIAL_MARRIAGE_SEC21,
            PersonalLawFramework.HINDU_GENERAL,
        ],
        "enactment_or_decision_date": "1925-09-30",
        "commencement_date": "1925-09-30",
        "amendment_info": "Amended by Act 26 of 2002 (exempting Indian Christians from mandatory Section 213 probate requirement).",
        "key_provisions_in_scope": ["Sections 32, 33, 36, 37 (Christian Intestacy)", "Sections 50-56 (Parsi Intestacy)", "Sections 57, 59, 61, 63, 213 (Wills & Probate)", "Part X Sections 370-381 (Succession Certificates)"],
        "retrieval_date": "2026-12-11",
        "source_check_status": VerificationLabel.SOURCE_VERIFIED,
        "corpus_ingestion_state": CorpusIngestionState.INDEXED_SUMMARY,
        "content_representation": "SAKSHAM_CURATED_SUMMARY",
        "provenance_and_license": "Official Central Legislation on India Code; SAKSHAM summary pending advocate review.",
        "known_scope_caveats": [
            "Current indexed provision line 300 groups Special Marriage Act marriages under ISA 1925 without carving out Section 21A SMA (where both spouses are Hindus, Buddhists, Sikhs, or Jains).",
            "Parsi intestacy (Sections 50-56) and detailed Succession Certificate procedure (Sections 370-381) lack standalone provisions.",
        ],
    },
    {
        "registry_id": "SRC-IND-SHARIAT_1937",
        "legacy_source_code": "SHARIAT_1937",
        "title": "The Muslim Personal Law (Shariat) Application Act, 1937",
        "issuing_authority": "Central Legislature / Parliament of India (Ministry of Law and Justice)",
        "source_type": SourceType.CENTRAL_STATUTE,
        "identifier": "Act No. 26 of 1937",
        "official_url": "https://www.indiacode.nic.in/handle/123456789/2303",
        "jurisdiction": "India (Union — applies to Muslims)",
        "canonical_domains": [
            CanonicalLegalDomain.WOMENS_INHERITANCE_AND_SUCCESSION,
            CanonicalLegalDomain.STRIDHAN_GIFTS_AND_INDIVIDUAL_PROPERTY,
        ],
        "personal_law_frameworks": [
            PersonalLawFramework.MUSLIM_SUNNI_HANAFI,
            PersonalLawFramework.MUSLIM_SHIA_ITHNA_ASHARI,
        ],
        "enactment_or_decision_date": "1937-10-07",
        "commencement_date": "1937-10-07",
        "amendment_info": "Section 2 mandates application of Muslim Personal Law (Shariat) to intestate succession, special property of females, marriage, dower (Mahr), maintenance, and gifts (Hiba).",
        "key_provisions_in_scope": ["Section 2", "Sunni Hanafi vs Shia Ithna Ashari Sharers/Residuaries", "1/3rd Testamentary Wasiyat Limit", "Mahr (Dower) & Hiba Rules"],
        "retrieval_date": "2026-12-11",
        "source_check_status": VerificationLabel.SOURCE_VERIFIED,
        "corpus_ingestion_state": CorpusIngestionState.INDEXED_SUMMARY,
        "content_representation": "SAKSHAM_CURATED_SUMMARY",
        "provenance_and_license": "Official Central Legislation on India Code; uncodified Hanafi/Ithna Ashari share rules require qualified advocate review.",
        "known_scope_caveats": [
            "Currently bundled with Christian/ISA succession in a single combined provision rather than separated into Sunni Hanafi, Shia Ithna Ashari, Mahr (dower debt priority), and Wasiyat modules.",
        ],
    },
    {
        "registry_id": "SRC-IND-REG_ACT_1908",
        "legacy_source_code": "REG_ACT_1908",
        "title": "The Registration Act, 1908",
        "issuing_authority": "Central Legislature / Parliament of India (Ministry of Law and Justice)",
        "source_type": SourceType.CENTRAL_STATUTE,
        "identifier": "Act No. 16 of 1908",
        "official_url": "https://www.indiacode.nic.in/handle/123456789/15937",
        "jurisdiction": "India (Union, with State Registration Rules in Karnataka)",
        "canonical_domains": [
            CanonicalLegalDomain.PROPERTY_TRANSACTIONS_PARTITION_AND_REGISTRATION,
            CanonicalLegalDomain.WOMENS_INHERITANCE_AND_SUCCESSION,
        ],
        "personal_law_frameworks": [PersonalLawFramework.SECULAR_ALL_COMMUNITIES],
        "enactment_or_decision_date": "1908-12-18",
        "commencement_date": "1909-01-01",
        "amendment_info": "Section 17(1)(b), Section 18 (optional registration of Wills), and Section 49 (effect of non-registration).",
        "key_provisions_in_scope": ["Section 17(1)(a)-(b)", "Section 18(e)", "Section 49"],
        "retrieval_date": "2026-12-11",
        "source_check_status": VerificationLabel.SOURCE_VERIFIED,
        "corpus_ingestion_state": CorpusIngestionState.INDEXED_SUMMARY,
        "content_representation": "SAKSHAM_CURATED_SUMMARY",
        "provenance_and_license": "Official Central Legislation on India Code.",
        "known_scope_caveats": [
            "Distinction between an unregistered memorandum recording a past oral family settlement (Kale v. Deputy Director of Consolidation) vs an in-praesenti relinquishment deed requires fact-specific advocate scrutiny.",
        ],
    },
    {
        "registry_id": "SRC-IND-PWDVA_2005",
        "legacy_source_code": "PWDVA_2005",
        "title": "The Protection of Women from Domestic Violence Act, 2005",
        "issuing_authority": "Parliament of India (Ministry of Law and Justice)",
        "source_type": SourceType.CENTRAL_STATUTE,
        "identifier": "Act No. 43 of 2005",
        "official_url": "https://www.indiacode.nic.in/handle/123456789/2021",
        "jurisdiction": "India (Union — secular civil protection across all faiths)",
        "canonical_domains": [
            CanonicalLegalDomain.MARRIAGE_RELATED_FINANCIAL_RIGHTS,
            CanonicalLegalDomain.STRIDHAN_GIFTS_AND_INDIVIDUAL_PROPERTY,
            CanonicalLegalDomain.LEGAL_REMEDIES_AND_FREE_LEGAL_AID,
        ],
        "personal_law_frameworks": [PersonalLawFramework.SECULAR_ALL_COMMUNITIES],
        "enactment_or_decision_date": "2005-09-13",
        "commencement_date": "2006-10-26",
        "amendment_info": "Interpreted authoritatively in Indra Sarma (2013), Hiral P. Harsora (2016 — striking down 'adult male' restriction in Sec 2(q)), Satish Chander Ahuja (2021), and Prabha Tyagi (2022).",
        "key_provisions_in_scope": ["Section 2(a), 2(f), 2(q), 2(s)", "Section 12", "Section 17", "Section 18", "Section 19(1)(f)", "Section 19(8)", "Section 20", "Section 21", "Section 22", "Section 23"],
        "retrieval_date": "2026-12-11",
        "source_check_status": VerificationLabel.SOURCE_VERIFIED,
        "corpus_ingestion_state": CorpusIngestionState.INDEXED_SUMMARY,
        "content_representation": "SAKSHAM_CURATED_SUMMARY",
        "provenance_and_license": "Official Central Legislation on India Code.",
        "known_scope_caveats": [
            "Current indexed corpus focuses on Sec 17/19 residence and Sec 19(8) Stridhan return; Sec 18 protection orders, Sec 20 monetary relief, Sec 21 temporary custody, and Sec 22 compensation need standalone provisions.",
        ],
    },
    {
        "registry_id": "SRC-IND-BNSS_2023",
        "legacy_source_code": "BNSS_MAINTENANCE_2023",
        "title": "The Bharatiya Nagarik Suraksha Sanhita, 2023 (Section 144 Maintenance)",
        "issuing_authority": "Parliament of India (Ministry of Law and Justice)",
        "source_type": SourceType.CENTRAL_STATUTE,
        "identifier": "Act No. 46 of 2023",
        "official_url": "https://www.indiacode.nic.in/",
        "jurisdiction": "India (Union — secular maintenance remedy replacing Section 125 CrPC, 1973)",
        "canonical_domains": [CanonicalLegalDomain.MARRIAGE_RELATED_FINANCIAL_RIGHTS],
        "personal_law_frameworks": [PersonalLawFramework.SECULAR_ALL_COMMUNITIES],
        "enactment_or_decision_date": "2023-12-25",
        "commencement_date": "2024-07-01",
        "amendment_info": "Replaces Code of Criminal Procedure, 1973 w.e.f. 01-07-2024 per MHA Gazette Notification S.O. 848(E).",
        "key_provisions_in_scope": ["Section 144 (Maintenance of wives, children and parents)", "Section 145 (Procedure & territorial jurisdiction)", "Section 146 (Alteration in allowance)", "Section 147 (Enforcement)"],
        "retrieval_date": "2026-12-11",
        "source_check_status": VerificationLabel.SOURCE_RETRIEVED,
        "corpus_ingestion_state": CorpusIngestionState.INDEXED_SUMMARY,
        "content_representation": "SAKSHAM_CURATED_SUMMARY",
        "provenance_and_license": "Official Central Legislation (Gazette of India / India Code); exact India Code item handle pending archival pinpointing.",
        "known_scope_caveats": [
            "Pending pre-01-07-2024 petitions filed under Section 125 CrPC continue under transitional savings clause (Section 531 BNSS).",
        ],
    },
    {
        "registry_id": "SRC-IND-CPC_1908",
        "legacy_source_code": "CPC_REMEDIES_1908",
        "title": "The Code of Civil Procedure, 1908",
        "issuing_authority": "Central Legislature / Parliament of India (Ministry of Law and Justice)",
        "source_type": SourceType.CENTRAL_STATUTE,
        "identifier": "Act No. 5 of 1908",
        "official_url": "https://www.indiacode.nic.in/",
        "jurisdiction": "India (Union, with High Court of Karnataka Civil Rules of Practice)",
        "canonical_domains": [CanonicalLegalDomain.LEGAL_REMEDIES_AND_FREE_LEGAL_AID],
        "personal_law_frameworks": [PersonalLawFramework.SECULAR_ALL_COMMUNITIES],
        "enactment_or_decision_date": "1908-03-21",
        "commencement_date": "1909-01-01",
        "amendment_info": "Order XX Rule 18 (Preliminary & Final Partition Decrees) and Order XXXIX Rules 1 & 2 (Temporary Injunctions).",
        "key_provisions_in_scope": ["Order XX Rule 18", "Order XXXIX Rules 1 & 2", "Section 54"],
        "retrieval_date": "2026-12-11",
        "source_check_status": VerificationLabel.SOURCE_RETRIEVED,
        "corpus_ingestion_state": CorpusIngestionState.INDEXED_SUMMARY,
        "content_representation": "SAKSHAM_CURATED_SUMMARY",
        "provenance_and_license": "Official Central Legislation (India Code); currently co-bundled with KLR Act 1964 in legacy source CPC_REMEDIES_1908.",
        "known_scope_caveats": [
            "Must be separated from Karnataka Land Revenue Act, 1964 into its own atomic LegalSource record in Phase 2B.1.",
        ],
    },
    {
        "registry_id": "SRC-IND-LSA_ACT_1987",
        "legacy_source_code": "LSA_ACT_1987",
        "title": "The Legal Services Authorities Act, 1987",
        "issuing_authority": "Parliament of India (Ministry of Law and Justice)",
        "source_type": SourceType.CENTRAL_STATUTE,
        "identifier": "Act No. 39 of 1987",
        "official_url": "https://www.indiacode.nic.in/handle/123456789/1908",
        "jurisdiction": "India (Union & State Legal Services Authorities)",
        "canonical_domains": [CanonicalLegalDomain.LEGAL_REMEDIES_AND_FREE_LEGAL_AID],
        "personal_law_frameworks": [PersonalLawFramework.SECULAR_ALL_COMMUNITIES],
        "enactment_or_decision_date": "1987-10-11",
        "commencement_date": "1995-11-09",
        "amendment_info": "Section 12(c) confers income-independent eligibility on every woman or child; Section 13(1) requires prima facie case satisfaction.",
        "key_provisions_in_scope": ["Section 12(c)", "Section 13(1)", "Sections 19-22 (Lok Adalats)"],
        "retrieval_date": "2026-12-11",
        "source_check_status": VerificationLabel.SOURCE_VERIFIED,
        "corpus_ingestion_state": CorpusIngestionState.INDEXED_SUMMARY,
        "content_representation": "SAKSHAM_CURATED_SUMMARY",
        "provenance_and_license": "Official Central Legislation on India Code (Handle 123456789/1908).",
        "known_scope_caveats": [
            "Never represent Section 12(c) eligibility as an automatic guarantee of litigation representation; Section 13(1) prima facie assessment by DLSA/TLSC/KSLSA always applies.",
        ],
    },

    # ==========================================================================
    # B. SUPREME COURT PRECEDENTS — CURRENTLY REFERENCED (ATOMIC DECOMPOSITION)
    # ==========================================================================
    {
        "registry_id": "SRC-SC-VINEETA_SHARMA_2020",
        "legacy_source_code": "SC_VINEETA_SHARMA_2020",
        "title": "Vineeta Sharma v. Rakesh Sharma & Ors.",
        "issuing_authority": "Supreme Court of India",
        "source_type": SourceType.SUPREME_COURT_JUDGMENT,
        "identifier": "(2020) 9 SCC 1 / 2020 INSC 497",
        "official_url": "https://main.sci.gov.in/",
        "jurisdiction": "India (Binding under Article 141 of the Constitution)",
        "canonical_domains": [
            CanonicalLegalDomain.WOMENS_INHERITANCE_AND_SUCCESSION,
            CanonicalLegalDomain.PROPERTY_OWNERSHIP_AND_CLASSIFICATION,
        ],
        "personal_law_frameworks": [PersonalLawFramework.HINDU_MITAKSHARA],
        "enactment_or_decision_date": "2020-08-11",
        "commencement_date": "2020-08-11",
        "amendment_info": "3-Judge Bench resolving conflict between Prakash v. Phulavati (2016) and Danamma v. Amar (2018).",
        "key_provisions_in_scope": ["Section 6, Hindu Succession Act, 1956 (as amended by Act 39 of 2005)"],
        "retrieval_date": "2026-12-11",
        "source_check_status": VerificationLabel.SOURCE_RETRIEVED,
        "corpus_ingestion_state": CorpusIngestionState.INDEXED_SUMMARY,
        "content_representation": "SAKSHAM_CURATED_SUMMARY",
        "provenance_and_license": "Supreme Court of India Reported Judgment; pinpointed eSCR PDF URL pending archival link.",
        "judgment_details": JudgmentDecomposition(
            facts_context="Daughter claimed coparcenary share in joint Hindu family Mitakshara property where the father had passed away prior to 09-09-2005.",
            legal_questions=[
                "Whether the father/coparcener had to be alive on 09-09-2005 for a daughter to claim substituted Section 6 coparcenary rights?",
                "Whether an oral plea of partition without a pre-20-12-2004 registered deed or court decree bars the daughter's claim?",
            ],
            holding_and_ratio=(
                "Section 6 confers unobstructed heritage (coparcenary right by birth) on a daughter in the same manner as a son; "
                "the father need NOT have been alive on 09-09-2005. Only a partition effected before 20-12-2004 by a registered "
                "deed of partition or a final court decree (or an exceptional public-document-backed oral partition proved strictly "
                "per para 137) is saved under Section 6(5)."
            ),
            relevant_provisions=["HSA 1956 Section 6(1)-(5)"],
            court_and_bench="Supreme Court of India — 3-Judge Bench (Arun Mishra, S. Abdul Nazeer, M.R. Shah, JJ.)",
            subsequent_treatment="Controlling binding precedent across India; applied in Prasanta Kumar Sahoo (2023).",
        ),
    },
    {
        "registry_id": "SRC-SC-ARUNACHALA_GOUNDER_2022",
        "legacy_source_code": "HSA_1956",
        "title": "Arunachala Gounder (Dead) by LRs v. Ponnusamy & Ors.",
        "issuing_authority": "Supreme Court of India",
        "source_type": SourceType.SUPREME_COURT_JUDGMENT,
        "identifier": "(2022) 11 SCC 520 / 2022 INSC 72",
        "official_url": "https://main.sci.gov.in/",
        "jurisdiction": "India (Binding under Article 141)",
        "canonical_domains": [
            CanonicalLegalDomain.WOMENS_INHERITANCE_AND_SUCCESSION,
            CanonicalLegalDomain.PROPERTY_OWNERSHIP_AND_CLASSIFICATION,
        ],
        "personal_law_frameworks": [PersonalLawFramework.HINDU_GENERAL],
        "enactment_or_decision_date": "2022-01-20",
        "commencement_date": "2022-01-20",
        "key_provisions_in_scope": ["HSA 1956 Sections 8, 14, 15(1), 15(2)"],
        "retrieval_date": "2026-12-11",
        "source_check_status": VerificationLabel.SOURCE_RETRIEVED,
        "corpus_ingestion_state": CorpusIngestionState.PARTIAL_CROSS_REFERENCE,
        "content_representation": "SAKSHAM_CURATED_SUMMARY",
        "provenance_and_license": "Supreme Court of India Judgment; currently cross-referenced in HSA Sec 8/15 summary.",
        "judgment_details": JudgmentDecomposition(
            facts_context="Sole daughter inherited self-acquired property of her Hindu father who died intestate prior to 1956, and the daughter later died issue-less.",
            legal_questions=[
                "Does a sole daughter inherit her Hindu father's self-acquired property in preference to father's brother's son?",
                "How does property inherited by a female Hindu from her parents devolve under Section 15(2)(a) if she dies intestate without issue?",
            ],
            holding_and_ratio=(
                "Self-acquired property of a Hindu male dying intestate devolves by inheritance (not survivorship) and a daughter "
                "inherits over collaterals; under Section 15(2)(a) HSA, property inherited by a female Hindu from her father or mother "
                "reverts to the heirs of the father ONLY if she dies intestate without any son or daughter (or children of predeceased son/daughter)."
            ),
            relevant_provisions=["HSA 1956 Sections 8, 14(1), 15(1), 15(2)(a)"],
            court_and_bench="Supreme Court of India — 2-Judge Bench (S. Abdul Nazeer, Krishna Murari, JJ.)",
            subsequent_treatment="Followed on female Hindu succession and Section 15(2) source-based reversion.",
        ),
    },
    {
        "registry_id": "SRC-SC-PRATIBHA_RANI_1985",
        "legacy_source_code": "SC_STRIDHAN_PRECEDENTS",
        "title": "Pratibha Rani v. Suraj Kumar & Anr.",
        "issuing_authority": "Supreme Court of India",
        "source_type": SourceType.SUPREME_COURT_JUDGMENT,
        "identifier": "(1985) 2 SCC 370 / 1985 INSC 53",
        "official_url": "https://main.sci.gov.in/",
        "jurisdiction": "India (Binding under Article 141)",
        "canonical_domains": [CanonicalLegalDomain.STRIDHAN_GIFTS_AND_INDIVIDUAL_PROPERTY],
        "personal_law_frameworks": [PersonalLawFramework.HINDU_GENERAL, PersonalLawFramework.SECULAR_ALL_COMMUNITIES],
        "enactment_or_decision_date": "1985-03-12",
        "key_provisions_in_scope": ["HSA Section 14", "IPC Section 405/406 (now BNS Section 316)"],
        "retrieval_date": "2026-12-11",
        "source_check_status": VerificationLabel.SOURCE_RETRIEVED,
        "corpus_ingestion_state": CorpusIngestionState.INDEXED_SUMMARY,
        "content_representation": "SAKSHAM_CURATED_SUMMARY",
        "provenance_and_license": "Supreme Court of India Judgment.",
        "judgment_details": JudgmentDecomposition(
            facts_context="Wife alleged husband and in-laws refused to return her Stridhan ornaments and apparel entrusted upon entering the matrimonial home.",
            legal_questions=["Does a woman's Stridhan become joint partnership property with her husband upon entering the matrimonial home?"],
            holding_and_ratio=(
                "A Hindu married woman is the absolute owner of her Stridhan property and can deal with it in any manner she likes; "
                "entering the matrimonial home does not create a joint partnership, and dishonestly misappropriating entrusted Stridhan "
                "attracts criminal breach of trust."
            ),
            relevant_provisions=["HSA Section 14", "IPC Section 406 (corresponds to BNS Section 316)"],
            court_and_bench="Supreme Court of India — 3-Judge Bench (Majority: S. Murtaza Fazal Ali, Sabyasachi Mukharji, JJ.)",
            subsequent_treatment="Reaffirmed in Rashmi Kumar (1997) and Maya Gopinathan (2024 INSC 334).",
        ),
    },
    {
        "registry_id": "SRC-SC-MAYA_GOPINATHAN_2024",
        "legacy_source_code": "SC_STRIDHAN_PRECEDENTS",
        "title": "Maya Gopinathan v. Anoop S.B. & Anr.",
        "issuing_authority": "Supreme Court of India",
        "source_type": SourceType.SUPREME_COURT_JUDGMENT,
        "identifier": "2024 INSC 334",
        "official_url": "https://main.sci.gov.in/",
        "jurisdiction": "India (Binding under Article 141)",
        "canonical_domains": [CanonicalLegalDomain.STRIDHAN_GIFTS_AND_INDIVIDUAL_PROPERTY],
        "personal_law_frameworks": [PersonalLawFramework.SECULAR_ALL_COMMUNITIES],
        "enactment_or_decision_date": "2024-04-24",
        "amendment_info": "Citation corrected in Phase 2A.1 from 2024 INSC 343 to authoritative 2024 INSC 334.",
        "key_provisions_in_scope": ["Stridhan trusteeship", "Civil preponderance-of-probabilities evidentiary standard in Family Court recovery petitions"],
        "retrieval_date": "2026-12-11",
        "source_check_status": VerificationLabel.SOURCE_RETRIEVED,
        "corpus_ingestion_state": CorpusIngestionState.INDEXED_SUMMARY,
        "content_representation": "SAKSHAM_CURATED_SUMMARY",
        "provenance_and_license": "Supreme Court of India Judgment (2024 INSC 334).",
        "judgment_details": JudgmentDecomposition(
            facts_context="Wife petitioned Family Court for recovery of value of 89 sovereigns of wedding gold misappropriated by husband; High Court reversed decree demanding strict documentary bills.",
            legal_questions=["What standard of proof governs a woman's civil/Family Court claim for recovery of Stridhan gold, and does a husband acquire any right over it during financial distress?"],
            holding_and_ratio=(
                "Matrimonial Stridhan recovery claims are decided on preponderance of probabilities (considering wedding photos, "
                "testimony, and custom), not proof beyond reasonable doubt; a husband has no ownership right over his wife's Stridhan "
                "and remains liable to return or compensate its value even if used in financial distress."
            ),
            relevant_provisions=["Family Courts Act, 1984", "HSA Section 14"],
            court_and_bench="Supreme Court of India — 2-Judge Bench (Sanjiv Khanna, Dipankar Datta, JJ.)",
            subsequent_treatment="Current controlling precedent on Stridhan evidentiary assessment.",
        ),
    },
    {
        "registry_id": "SRC-SC-RAJNESH_NEHA_2021",
        "legacy_source_code": "BNSS_MAINTENANCE_2023",
        "title": "Rajnesh v. Neha & Anr.",
        "issuing_authority": "Supreme Court of India",
        "source_type": SourceType.SUPREME_COURT_JUDGMENT,
        "identifier": "(2021) 2 SCC 324 / 2020 INSC 631",
        "official_url": "https://main.sci.gov.in/",
        "jurisdiction": "India (Article 141 & 142 nationwide mandatory maintenance guidelines)",
        "canonical_domains": [CanonicalLegalDomain.MARRIAGE_RELATED_FINANCIAL_RIGHTS],
        "personal_law_frameworks": [PersonalLawFramework.SECULAR_ALL_COMMUNITIES],
        "enactment_or_decision_date": "2020-11-04",
        "key_provisions_in_scope": ["CrPC Sec 125 (now BNSS Sec 144)", "PWDVA Sec 20", "HMA Sec 24/25", "SMA Sec 36/37", "Enclosure-I Affidavit of Assets & Liabilities"],
        "retrieval_date": "2026-12-11",
        "source_check_status": VerificationLabel.SOURCE_RETRIEVED,
        "corpus_ingestion_state": CorpusIngestionState.INDEXED_SUMMARY,
        "content_representation": "SAKSHAM_CURATED_SUMMARY",
        "provenance_and_license": "Supreme Court of India Judgment.",
        "judgment_details": JudgmentDecomposition(
            facts_context="Nationwide guidelines issued to resolve delays, overlapping maintenance proceedings, and concealment of income in matrimonial disputes.",
            legal_questions=["How should courts handle overlapping maintenance claims, effective date of maintenance, and financial disclosure?"],
            holding_and_ratio=(
                "Maintenance in all statutes must ordinarily be awarded from the date of filing the application; both parties must "
                "file a sworn Affidavit of Disclosure of Assets and Liabilities (Enclosure-I); prior maintenance orders under other "
                "statutes must be disclosed and set off/adjusted rather than barring subsequent petitions."
            ),
            relevant_provisions=["BNSS Sec 144 (ex-CrPC Sec 125)", "HMA Sec 24/25", "PWDVA Sec 20", "HAMA Sec 18"],
            court_and_bench="Supreme Court of India — 2-Judge Bench (Indu Malhotra, R. Subhash Reddy, JJ.)",
            subsequent_treatment="Binding nationwide practice direction across all Family Courts and Magistrates.",
        ),
    },
    {
        "registry_id": "SRC-SC-SATISH_CHANDER_AHUJA_2021",
        "legacy_source_code": "PWDVA_2005",
        "title": "Satish Chander Ahuja v. Sneha Ahuja",
        "issuing_authority": "Supreme Court of India",
        "source_type": SourceType.SUPREME_COURT_JUDGMENT,
        "identifier": "(2021) 1 SCC 414 / 2020 INSC 596",
        "official_url": "https://main.sci.gov.in/",
        "jurisdiction": "India (Binding under Article 141)",
        "canonical_domains": [CanonicalLegalDomain.MARRIAGE_RELATED_FINANCIAL_RIGHTS],
        "personal_law_frameworks": [PersonalLawFramework.SECULAR_ALL_COMMUNITIES],
        "enactment_or_decision_date": "2020-10-15",
        "key_provisions_in_scope": ["PWDVA 2005 Sections 2(s), 17, 19, 26"],
        "retrieval_date": "2026-12-11",
        "source_check_status": VerificationLabel.SOURCE_RETRIEVED,
        "corpus_ingestion_state": CorpusIngestionState.INDEXED_SUMMARY,
        "content_representation": "SAKSHAM_CURATED_SUMMARY",
        "provenance_and_license": "Supreme Court of India Judgment.",
        "judgment_details": JudgmentDecomposition(
            facts_context="Father-in-law filed civil suit to evict daughter-in-law claiming the house was his exclusive self-acquired property and therefore not a 'shared household' under S.R. Batra.",
            legal_questions=["Is 'shared household' under Section 2(s) PWDVA restricted only to property owned or rented by the husband?"],
            holding_and_ratio=(
                "Overruled S.R. Batra v. Taruna Batra (2007) 3 SCC 169: a house owned exclusively by in-laws or relatives in which the "
                "aggrieved woman lived in a domestic relationship with some permanency qualifies as a 'shared household' under Section 2(s), "
                "and her Section 17 right against arbitrary eviction can be raised as a defence even in a civil eviction suit, while "
                "balancing senior-citizen parents-in-law's rights via Section 19(1)(f) alternate accommodation where appropriate."
            ),
            relevant_provisions=["PWDVA Sections 2(s), 17, 19(1)(f), 26"],
            court_and_bench="Supreme Court of India — 3-Judge Bench (Ashok Bhushan, R. Subhash Reddy, M.R. Shah, JJ.)",
            subsequent_treatment="Expanded in Prabha Tyagi v. Kamlesh Devi (2022) 8 SCC 90.",
        ),
    },
    {
        "registry_id": "SRC-SC-SHAKTI_YEZDANI_2024",
        "legacy_source_code": "SC_NOMINATION_PRECEDENTS",
        "title": "Shakti Yezdani & Anr. v. Jayanand Jayant Salgaonkar & Ors.",
        "issuing_authority": "Supreme Court of India",
        "source_type": SourceType.SUPREME_COURT_JUDGMENT,
        "identifier": "(2024) 4 SCC 642 / 2023 INSC 1076",
        "official_url": "https://main.sci.gov.in/",
        "jurisdiction": "India (Binding under Article 141)",
        "canonical_domains": [
            CanonicalLegalDomain.MARRIAGE_RELATED_FINANCIAL_RIGHTS,
            CanonicalLegalDomain.WOMENS_INHERITANCE_AND_SUCCESSION,
        ],
        "personal_law_frameworks": [PersonalLawFramework.SECULAR_ALL_COMMUNITIES],
        "enactment_or_decision_date": "2023-12-14",
        "key_provisions_in_scope": ["Companies Act 1956 Sec 109A / 2013 Act Sec 72", "Depositories Act 1996", "Sarbati Devi (1984) 1 SCC 424"],
        "retrieval_date": "2026-12-11",
        "source_check_status": VerificationLabel.SOURCE_RETRIEVED,
        "corpus_ingestion_state": CorpusIngestionState.INDEXED_SUMMARY,
        "content_representation": "SAKSHAM_CURATED_SUMMARY",
        "provenance_and_license": "Supreme Court of India Judgment.",
        "judgment_details": JudgmentDecomposition(
            facts_context="Dispute over whether nominees of mutual fund units/shares become absolute beneficial owners to the exclusion of legal heirs/legatees.",
            legal_questions=["Does statutory nomination under the Companies Act / Depositories Act create a 'third mode of succession' overriding succession law?"],
            holding_and_ratio=(
                "Consistent with Smt. Sarbati Devi v. Smt. Usha Devi (1984) 1 SCC 424, statutory nomination does NOT override "
                "testamentary or intestate succession; the nominee holds the securities in a fiduciary capacity for lawful heirs/legatees "
                "(distinguished from special post-2015 'beneficial nominee' family provisions under Section 39(7) of the Insurance Act, 1938)."
            ),
            relevant_provisions=["Companies Act Sec 72", "Banking Regulation Act Sec 45ZA", "Insurance Act Sec 39"],
            court_and_bench="Supreme Court of India — 2-Judge Bench (Hrishikesh Roy, Pankaj Mithal, JJ.)",
            subsequent_treatment="Controlling authority on financial-asset nominations vs succession.",
        ),
    },

    # ==========================================================================
    # C. LEGAL AID AUTHORITIES — VERIFIED INSTITUTIONAL RESOURCES
    # ==========================================================================
    {
        "registry_id": "SRC-INST-NALSA_KSLSA",
        "legacy_source_code": "LSA_ACT_1987",
        "title": "National Legal Services Authority (NALSA) & Karnataka State Legal Services Authority (KSLSA) Directory",
        "issuing_authority": "NALSA & Karnataka State Legal Services Authority (Statutory Authorities under Act 39 of 1987)",
        "source_type": SourceType.LEGAL_AID_AUTHORITY,
        "identifier": "NALSA LSMS / KSLSA Nyaya Degula Charter",
        "official_url": "https://kslsa.kar.nic.in/",
        "jurisdiction": "India & State of Karnataka (All 31 Districts & Taluk Legal Services Committees)",
        "canonical_domains": [CanonicalLegalDomain.LEGAL_REMEDIES_AND_FREE_LEGAL_AID],
        "personal_law_frameworks": [PersonalLawFramework.SECULAR_ALL_COMMUNITIES],
        "enactment_or_decision_date": "1995-11-09",
        "key_provisions_in_scope": ["Helpline 15100", "NALSA LSMS Portal (https://nalsa.gov.in/lsms/)", "KSLSA Bengaluru, Dharwad & Kalaburagi High Court Committees", "DLSA & TLSC Front Offices"],
        "retrieval_date": "2026-12-11",
        "source_check_status": VerificationLabel.SOURCE_VERIFIED,
        "corpus_ingestion_state": CorpusIngestionState.INDEXED_SUMMARY,
        "content_representation": "SAKSHAM_CURATED_SUMMARY",
        "provenance_and_license": "Official Statutory Legal Aid Institutional Contact & Procedure Reference (nalsa.gov.in / kslsa.kar.nic.in).",
    },

    # ==========================================================================
    # D. KARNATAKA STATE LEGISLATION — INDEXED / CANDIDATE GAP INVENTORY
    # ==========================================================================
    {
        "registry_id": "SRC-KA-KLR_REVENUE_1964",
        "legacy_source_code": "CPC_REMEDIES_1908",
        "title": "The Karnataka Land Revenue Act, 1964",
        "issuing_authority": "Karnataka State Legislature (Department of Parliamentary Affairs and Legislation)",
        "source_type": SourceType.STATE_STATUTE,
        "identifier": "Karnataka Act No. 12 of 1964",
        "official_url": "https://www.indiacode.nic.in/handle/123456789/7815",
        "jurisdiction": "State of Karnataka",
        "canonical_domains": [
            CanonicalLegalDomain.LEGAL_REMEDIES_AND_FREE_LEGAL_AID,
            CanonicalLegalDomain.PROPERTY_OWNERSHIP_AND_CLASSIFICATION,
        ],
        "personal_law_frameworks": [PersonalLawFramework.SECULAR_ALL_COMMUNITIES],
        "enactment_or_decision_date": "1964-03-19",
        "commencement_date": "1964-04-01",
        "amendment_info": "Governs Bhoomi RTC (Pahani), Record of Rights, Mutation Register (Sections 127-129), presumption of entries (Sec 133), and appeals/revisions before Assistant Commissioner & Deputy Commissioner (Sec 136(2) & 136(3)).",
        "key_provisions_in_scope": ["Section 127", "Section 128", "Section 129", "Section 133", "Section 135 (Proviso: Civil Court title declaration)", "Section 136(2)-(3)"],
        "retrieval_date": "2026-12-11",
        "source_check_status": VerificationLabel.SOURCE_VERIFIED,
        "corpus_ingestion_state": CorpusIngestionState.INDEXED_SUMMARY,
        "content_representation": "SAKSHAM_CURATED_SUMMARY",
        "provenance_and_license": "Official Karnataka State Legislation on India Code (Handle 123456789/7815).",
        "known_scope_caveats": [
            "Currently co-bundled with CPC Order 39 in `CPC_REMEDIES_1908`; needs dedicated standalone provision covering Section 135 (suit for declaration of title binding revenue records) and Section 136(2) 60-day appeal limitation.",
        ],
    },
    {
        "registry_id": "SRC-KA-PTCL_1978",
        "legacy_source_code": None,
        "title": "The Karnataka Scheduled Castes and Scheduled Tribes (Prohibition of Transfer of Certain Lands) Act, 1978",
        "issuing_authority": "Karnataka State Legislature (DPAL)",
        "source_type": SourceType.STATE_STATUTE,
        "identifier": "Karnataka Act No. 2 of 1979 (as amended by Karnataka Act No. 30 of 2023)",
        "official_url": "https://dpal.kar.nic.in/",
        "jurisdiction": "State of Karnataka",
        "canonical_domains": [
            CanonicalLegalDomain.PROPERTY_OWNERSHIP_AND_CLASSIFICATION,
            CanonicalLegalDomain.PROPERTY_TRANSACTIONS_PARTITION_AND_REGISTRATION,
            CanonicalLegalDomain.LEGAL_REMEDIES_AND_FREE_LEGAL_AID,
        ],
        "personal_law_frameworks": [PersonalLawFramework.SECULAR_ALL_COMMUNITIES],
        "enactment_or_decision_date": "1978-12-18",
        "commencement_date": "1979-01-01",
        "amendment_info": (
            "Crucial 2023 Amendment (Karnataka Act No. 30 of 2023): Retrospectively inserted clauses (c) and (d) in "
            "Section 5(1) removing any time limitation or 'reasonable time' bar (overcoming Nekkanti Rama Lakshmi dismissals) "
            "for resumption and restoration petitions by SC/ST grantees or their legal heirs."
        ),
        "key_provisions_in_scope": ["Section 3(1)(b) ('Granted land' definition)", "Section 4 (Prohibition & nullity of transfer without government permission)", "Section 5 (Resumption and restoration by Assistant Commissioner)", "Section 5A (Appeal to Deputy Commissioner)"],
        "retrieval_date": "2026-12-11",
        "source_check_status": VerificationLabel.SOURCE_RETRIEVED,
        "corpus_ingestion_state": CorpusIngestionState.CANDIDATE_NOT_YET_INDEXED,
        "content_representation": "METADATA_ONLY_NOT_INGESTED",
        "provenance_and_license": "Karnataka State Legislation (DPAL / Karnataka Gazette); verbatim Gazette PDF of Act 2 of 1979 & Act 30 of 2023 staged for Phase 2B.1 ingestion and advocate verification.",
        "known_scope_caveats": [
            "NOT YET INDEXED in live RAG DB — queries currently trigger MISSING_SOURCE abstention by design until verified text is ingested.",
            "Distinction between land granted to SC/ST persons under land-grant rules vs occupancy granted under Certain Inams Abolition / Land Reforms Acts requires careful judicial-exception scoping.",
        ],
    },
    {
        "registry_id": "SRC-KA-LAND_REFORMS_1961",
        "legacy_source_code": None,
        "title": "The Karnataka Land Reforms Act, 1961",
        "issuing_authority": "Karnataka State Legislature (DPAL)",
        "source_type": SourceType.STATE_STATUTE,
        "identifier": "Karnataka Act No. 10 of 1962",
        "official_url": "https://www.indiacode.nic.in/handle/123456789/7744",
        "jurisdiction": "State of Karnataka",
        "canonical_domains": [
            CanonicalLegalDomain.PROPERTY_OWNERSHIP_AND_CLASSIFICATION,
            CanonicalLegalDomain.WOMENS_INHERITANCE_AND_SUCCESSION,
        ],
        "personal_law_frameworks": [PersonalLawFramework.SECULAR_ALL_COMMUNITIES],
        "enactment_or_decision_date": "1962-03-05",
        "commencement_date": "1965-10-02",
        "amendment_info": "Includes 1974 Land Tribunal occupancy reforms (Act 1 of 1974) and Karnataka Land Reforms (Second Amendment) Act, 2020 (omitting former Sections 79A, 79B, 79C non-agriculturist purchase bars).",
        "key_provisions_in_scope": ["Section 2(12) ('Family' definition)", "Section 21 & Section 24 (Sub-division bar & inheritance of tenancy rights)", "Section 48A (Land Tribunal occupancy grant — joint family vs individual occupancy)", "Section 61 (15-year non-alienation period on granted occupancy land)"],
        "retrieval_date": "2026-12-11",
        "source_check_status": VerificationLabel.SOURCE_VERIFIED,
        "corpus_ingestion_state": CorpusIngestionState.CANDIDATE_NOT_YET_INDEXED,
        "content_representation": "METADATA_ONLY_NOT_INGESTED",
        "provenance_and_license": "Official Karnataka State Legislation on India Code (Handle 123456789/7744).",
        "known_scope_caveats": [
            "NOT YET INDEXED in live RAG DB — interactions between Section 24 tenancy devolution, joint-family Form 7 occupancy grants (Balawwa v. Hasanabi), and daughter's coparcenary shares require qualified Karnataka advocate review before ingestion.",
        ],
    },
    {
        "registry_id": "SRC-KA-STAMP_ACT_1957",
        "legacy_source_code": None,
        "title": "The Karnataka Stamp Act, 1957",
        "issuing_authority": "Karnataka State Legislature (DPAL)",
        "source_type": SourceType.STATE_STATUTE,
        "identifier": "Karnataka Act No. 34 of 1957",
        "official_url": "https://www.indiacode.nic.in/handle/123456789/7936",
        "jurisdiction": "State of Karnataka",
        "canonical_domains": [CanonicalLegalDomain.PROPERTY_TRANSACTIONS_PARTITION_AND_REGISTRATION],
        "personal_law_frameworks": [PersonalLawFramework.SECULAR_ALL_COMMUNITIES],
        "enactment_or_decision_date": "1957-11-28",
        "commencement_date": "1958-06-01",
        "amendment_info": "Periodically updated by annual Karnataka Stamp (Amendment) Acts (including 2024 schedule revisions to fixed family partition/release duties — must verify latest Gazette slab before displaying rupee figures).",
        "key_provisions_in_scope": ["Sections 33-34 (Impounding & inadmissibility of insufficiently stamped instruments)", "Schedule Article 28 (Gift among family)", "Schedule Article 39 (Partition)", "Schedule Article 45 (Release among family members)"],
        "retrieval_date": "2026-12-11",
        "source_check_status": VerificationLabel.SOURCE_VERIFIED,
        "corpus_ingestion_state": CorpusIngestionState.CANDIDATE_NOT_YET_INDEXED,
        "content_representation": "METADATA_ONLY_NOT_INGESTED",
        "provenance_and_license": "Official Karnataka State Legislation on India Code (Handle 123456789/7936).",
        "known_scope_caveats": [
            "NOT YET INDEXED — exact rupee fee slabs under Karnataka Stamp (Amendment) Act, 2024 must be checked against the latest Karnataka Gazette notification before quoting fixed duty numbers to users.",
        ],
    },

    # ==========================================================================
    # E. CENTRAL STATUTORY GAPS IDENTIFIED IN PHASE 2A AUDIT (STAGED FOR 2B)
    # ==========================================================================
    {
        "registry_id": "SRC-IND-SMA_1954",
        "legacy_source_code": None,
        "title": "The Special Marriage Act, 1954",
        "issuing_authority": "Parliament of India (Ministry of Law and Justice)",
        "source_type": SourceType.CENTRAL_STATUTE,
        "identifier": "Act No. 43 of 1954",
        "official_url": "https://www.indiacode.nic.in/",
        "jurisdiction": "India (Union)",
        "canonical_domains": [
            CanonicalLegalDomain.WOMENS_INHERITANCE_AND_SUCCESSION,
            CanonicalLegalDomain.MARRIAGE_RELATED_FINANCIAL_RIGHTS,
        ],
        "personal_law_frameworks": [
            PersonalLawFramework.SPECIAL_MARRIAGE_SEC21,
            PersonalLawFramework.SPECIAL_MARRIAGE_SEC21A_HINDU,
        ],
        "enactment_or_decision_date": "1954-10-09",
        "commencement_date": "1955-01-01",
        "amendment_info": "Marriage Laws (Amendment) Act, 1976 (Act 68 of 1976) inserted Section 21A creating a critical exception where both spouses are Hindus, Buddhists, Sikhs, or Jains.",
        "key_provisions_in_scope": [
            "Section 19-21 (Succession to property of inter-faith parties married under SMA -> governed by Indian Succession Act, 1925)",
            "Section 21A (Exception: Where marriage is solemnized under SMA between two persons who are Hindus, Buddhists, Sikhs or Jains, Section 19 & Section 21 do NOT apply — Hindu Succession Act, 1956 continues to govern!)",
            "Sections 27, 28 (Divorce & Mutual Consent Divorce)",
            "Sections 36 & 37 (Alimony pendente lite & Permanent alimony and maintenance)",
        ],
        "retrieval_date": "2026-12-11",
        "source_check_status": VerificationLabel.SOURCE_RETRIEVED,
        "corpus_ingestion_state": CorpusIngestionState.PARTIAL_CROSS_REFERENCE,
        "content_representation": "METADATA_ONLY_NOT_INGESTED",
        "provenance_and_license": "Official Central Legislation (India Code).",
        "known_scope_caveats": [
            "HIGH-PRIORITY PHASE 2B GAP: Currently only cross-referenced without Section 21A; RAG currently flags PARTIAL_COVERAGE abstention on SMA queries.",
        ],
    },
    {
        "registry_id": "SRC-IND-HSA_AMEND_2005",
        "legacy_source_code": "HSA_1956",
        "title": "The Hindu Succession (Amendment) Act, 2005 (Repeal of Section 23 & Section 24)",
        "issuing_authority": "Parliament of India (Ministry of Law and Justice)",
        "source_type": SourceType.STATUTORY_AMENDMENT,
        "identifier": "Act No. 39 of 2005",
        "official_url": "https://www.indiacode.nic.in/handle/123456789/1713",
        "jurisdiction": "India (Union)",
        "canonical_domains": [
            CanonicalLegalDomain.WOMENS_INHERITANCE_AND_SUCCESSION,
            CanonicalLegalDomain.PROPERTY_TRANSACTIONS_PARTITION_AND_REGISTRATION,
        ],
        "personal_law_frameworks": [PersonalLawFramework.HINDU_MITAKSHARA, PersonalLawFramework.HINDU_GENERAL],
        "enactment_or_decision_date": "2005-09-05",
        "commencement_date": "2005-09-09",
        "amendment_info": "Section 3 substituted Section 6 (equal coparcenary); Section 4 omitted Section 23 (which had barred female heirs from demanding partition of a family dwelling-house until male heirs chose to divide); Section 5 omitted Section 24 (remarriage bar on certain widows).",
        "key_provisions_in_scope": ["Section 3 (substituting HSA Sec 6)", "Section 4 (omitting HSA Sec 23 dwelling-house bar)", "Section 5 (omitting HSA Sec 24)"],
        "retrieval_date": "2026-12-11",
        "source_check_status": VerificationLabel.SOURCE_VERIFIED,
        "corpus_ingestion_state": CorpusIngestionState.PARTIAL_CROSS_REFERENCE,
        "content_representation": "METADATA_ONLY_NOT_INGESTED",
        "provenance_and_license": "Official Central Amending Act (Gazette of India / India Code Handle 123456789/1713).",
        "known_scope_caveats": [
            "While Section 6 substitution is indexed, the omission of former Section 23 (allowing daughters/female Class I heirs to claim partition of a family dwelling-house on par with male heirs w.e.f. 09-09-2005, per G. Sekar v. Geetha (2009) 6 SCC 99) needs a dedicated provision.",
        ],
    },
    {
        "registry_id": "SRC-IND-HMA_1955",
        "legacy_source_code": None,
        "title": "The Hindu Marriage Act, 1955",
        "issuing_authority": "Parliament of India (Ministry of Law and Justice)",
        "source_type": SourceType.CENTRAL_STATUTE,
        "identifier": "Act No. 25 of 1955",
        "official_url": "https://www.indiacode.nic.in/handle/123456789/1560",
        "jurisdiction": "India (Union — Hindus, Buddhists, Jains, and Sikhs)",
        "canonical_domains": [
            CanonicalLegalDomain.MARRIAGE_RELATED_FINANCIAL_RIGHTS,
            CanonicalLegalDomain.STRIDHAN_GIFTS_AND_INDIVIDUAL_PROPERTY,
        ],
        "personal_law_frameworks": [PersonalLawFramework.HINDU_GENERAL],
        "enactment_or_decision_date": "1955-05-18",
        "commencement_date": "1955-05-18",
        "amendment_info": "Section 27 empowers matrimonial courts in HMA proceedings to make decree provisions regarding property presented at or about the time of marriage which may belong jointly to both husband and wife (read with Balkrishna Ramchandra Kadam v. Sangeeta Balkrishna Kadam, (1997) 7 SCC 500).",
        "key_provisions_in_scope": ["Section 13 & 13B (Divorce)", "Section 24 (Maintenance pendente lite & litigation expenses)", "Section 25 (Permanent alimony and maintenance)", "Section 27 (Disposal of joint marriage property)"],
        "retrieval_date": "2026-12-11",
        "source_check_status": VerificationLabel.SOURCE_VERIFIED,
        "corpus_ingestion_state": CorpusIngestionState.PARTIAL_CROSS_REFERENCE,
        "content_representation": "METADATA_ONLY_NOT_INGESTED",
        "provenance_and_license": "Official Central Legislation on India Code (Handle 123456789/1560).",
        "known_scope_caveats": [
            "Section 27 HMA covers property presented at/about marriage belonging *jointly* to both spouses; exclusive Stridhan of the wife remains recoverable separately via Family Court Section 7(1) Explanation (c) suit or PWDVA Section 19(8) — must not conflate the two.",
        ],
    },
    {
        "registry_id": "SRC-IND-HAMA_1956",
        "legacy_source_code": None,
        "title": "The Hindu Adoptions and Maintenance Act, 1956",
        "issuing_authority": "Parliament of India (Ministry of Law and Justice)",
        "source_type": SourceType.CENTRAL_STATUTE,
        "identifier": "Act No. 78 of 1956",
        "official_url": "https://www.indiacode.nic.in/handle/123456789/1574",
        "jurisdiction": "India (Union — Hindus, Buddhists, Jains, and Sikhs)",
        "canonical_domains": [
            CanonicalLegalDomain.MARRIAGE_RELATED_FINANCIAL_RIGHTS,
            CanonicalLegalDomain.WOMENS_INHERITANCE_AND_SUCCESSION,
        ],
        "personal_law_frameworks": [PersonalLawFramework.HINDU_GENERAL, PersonalLawFramework.HINDU_MITAKSHARA],
        "enactment_or_decision_date": "1956-12-21",
        "commencement_date": "1956-12-21",
        "amendment_info": "Section 19 defines a widowed Hindu wife's conditional statutory right to maintenance from her father-in-law out of coparcenary property in his possession where she cannot maintain herself from her own earnings/estate or husband's/parents'/children's estate.",
        "key_provisions_in_scope": ["Section 18 (Maintenance of Hindu wife)", "Section 19 (Maintenance of widowed daughter-in-law & statutory conditions under Sec 19(1)-(2))", "Section 20 (Maintenance of children & aged parents)", "Sections 21-22 (Dependants' maintenance out of deceased's estate)"],
        "retrieval_date": "2026-12-11",
        "source_check_status": VerificationLabel.SOURCE_VERIFIED,
        "corpus_ingestion_state": CorpusIngestionState.PARTIAL_CROSS_REFERENCE,
        "content_representation": "METADATA_ONLY_NOT_INGESTED",
        "provenance_and_license": "Official Central Legislation on India Code (Handle 123456789/1574).",
        "known_scope_caveats": [
            "Section 19(2) HAMA strictly conditions father-in-law's obligation on possession of coparcenary property out of which the daughter-in-law has not obtained any share, and ceases upon her remarriage — never state an unconditional personal liability on father-in-law's self-acquired property.",
        ],
    },
    {
        "registry_id": "SRC-IND-TPA_1882",
        "legacy_source_code": None,
        "title": "The Transfer of Property Act, 1882",
        "issuing_authority": "Central Legislature / Parliament of India (Ministry of Law and Justice)",
        "source_type": SourceType.CENTRAL_STATUTE,
        "identifier": "Act No. 4 of 1882",
        "official_url": "https://www.indiacode.nic.in/handle/123456789/2338",
        "jurisdiction": "India (Union)",
        "canonical_domains": [
            CanonicalLegalDomain.PROPERTY_TRANSACTIONS_PARTITION_AND_REGISTRATION,
            CanonicalLegalDomain.MARRIAGE_RELATED_FINANCIAL_RIGHTS,
            CanonicalLegalDomain.STRIDHAN_GIFTS_AND_INDIVIDUAL_PROPERTY,
        ],
        "personal_law_frameworks": [PersonalLawFramework.SECULAR_ALL_COMMUNITIES],
        "enactment_or_decision_date": "1882-02-17",
        "commencement_date": "1882-07-01",
        "amendment_info": "Section 39 was amended in 1929 to strengthen enforcement of a third person's (commonly a wife's or widow's) right to receive maintenance out of immovable property profits against gratuitous transferees or transferees with notice.",
        "key_provisions_in_scope": [
            "Section 39 (Transfer where third person is entitled to maintenance — enforceable against gratuitous transferees and transferees with notice)",
            "Section 44 (Second paragraph: Stranger transferee of a share in an undivided family dwelling-house is NOT entitled to joint possession with family members)",
            "Section 52 (Doctrine of Lis Pendens during pending property suits)",
            "Section 54 (Sale of immovable property >= Rs. 100 requires registered instrument)",
            "Sections 122 & 123 (Gift of immovable property requires registered instrument attested by two witnesses; note Section 129 saving Muslim Hiba rules)",
        ],
        "retrieval_date": "2026-12-11",
        "source_check_status": VerificationLabel.SOURCE_VERIFIED,
        "corpus_ingestion_state": CorpusIngestionState.PARTIAL_CROSS_REFERENCE,
        "content_representation": "METADATA_ONLY_NOT_INGESTED",
        "provenance_and_license": "Official Central Legislation on India Code (Handle 123456789/2338).",
        "known_scope_caveats": [
            "Only Section 52 (lis pendens) is currently mentioned in the live corpus; Sections 39, 44, 54, and 122-129 are high-priority Phase 2B additions.",
        ],
    },
    {
        "registry_id": "SRC-IND-BSA_2023",
        "legacy_source_code": "ISA_1925",
        "title": "The Bharatiya Sakshya Adhiniyam, 2023 (Section 67 Proof of Attested Will)",
        "issuing_authority": "Parliament of India (Ministry of Law and Justice)",
        "source_type": SourceType.CENTRAL_STATUTE,
        "identifier": "Act No. 47 of 2023",
        "official_url": "https://www.indiacode.nic.in/",
        "jurisdiction": "India (Union — replaces Indian Evidence Act, 1872 w.e.f. 01-07-2024)",
        "canonical_domains": [CanonicalLegalDomain.WOMENS_INHERITANCE_AND_SUCCESSION],
        "personal_law_frameworks": [PersonalLawFramework.SECULAR_ALL_COMMUNITIES],
        "enactment_or_decision_date": "2023-12-25",
        "commencement_date": "2024-07-01",
        "key_provisions_in_scope": ["Section 67 (Proof of execution of document required by law to be attested — mandatory examination of at least one attesting witness for Wills, even if registered; corresponds to former Sec 68 IEA)"],
        "retrieval_date": "2026-12-11",
        "source_check_status": VerificationLabel.SOURCE_RETRIEVED,
        "corpus_ingestion_state": CorpusIngestionState.PARTIAL_CROSS_REFERENCE,
        "content_representation": "SAKSHAM_CURATED_SUMMARY",
        "provenance_and_license": "Official Central Legislation (Gazette of India / India Code).",
    },
    {
        "registry_id": "SRC-IND-BNS_2023",
        "legacy_source_code": "SC_STRIDHAN_PRECEDENTS",
        "title": "The Bharatiya Nyaya Sanhita, 2023 (Section 316 Criminal Breach of Trust)",
        "issuing_authority": "Parliament of India (Ministry of Law and Justice)",
        "source_type": SourceType.CENTRAL_STATUTE,
        "identifier": "Act No. 45 of 2023",
        "official_url": "https://www.indiacode.nic.in/",
        "jurisdiction": "India (Union — replaces Indian Penal Code, 1860 w.e.f. 01-07-2024)",
        "canonical_domains": [CanonicalLegalDomain.STRIDHAN_GIFTS_AND_INDIVIDUAL_PROPERTY],
        "personal_law_frameworks": [PersonalLawFramework.SECULAR_ALL_COMMUNITIES],
        "enactment_or_decision_date": "2023-12-25",
        "commencement_date": "2024-07-01",
        "key_provisions_in_scope": ["Section 316 (Criminal breach of trust — applicable to dishonest misappropriation of entrusted Stridhan; corresponds to former Sec 406 IPC)", "Section 85 (Cruelty by husband or relatives — corresponds to former Sec 498A IPC)"],
        "retrieval_date": "2026-12-11",
        "source_check_status": VerificationLabel.SOURCE_RETRIEVED,
        "corpus_ingestion_state": CorpusIngestionState.PARTIAL_CROSS_REFERENCE,
        "content_representation": "SAKSHAM_CURATED_SUMMARY",
        "provenance_and_license": "Official Central Legislation (Gazette of India / India Code).",
    },
    {
        "registry_id": "SRC-IND-PARTITION_ACT_1893",
        "legacy_source_code": "REG_ACT_1908",
        "title": "The Partition Act, 1893",
        "issuing_authority": "Central Legislature / Parliament of India",
        "source_type": SourceType.CENTRAL_STATUTE,
        "identifier": "Act No. 4 of 1893",
        "official_url": None,
        "jurisdiction": "India (Union)",
        "canonical_domains": [CanonicalLegalDomain.PROPERTY_TRANSACTIONS_PARTITION_AND_REGISTRATION],
        "personal_law_frameworks": [PersonalLawFramework.SECULAR_ALL_COMMUNITIES],
        "enactment_or_decision_date": "1893-03-09",
        "key_provisions_in_scope": ["Section 2 & 3 (Power of court to order sale where division cannot reasonably be made)", "Section 4 (Right of family co-shareholder to buy out stranger transferee suing for partition of undivided family dwelling-house — complementary to TPA Sec 44)"],
        "retrieval_date": None,
        "source_check_status": VerificationLabel.SOURCE_NOT_RETRIEVED,
        "corpus_ingestion_state": CorpusIngestionState.PARTIAL_CROSS_REFERENCE,
        "content_representation": "METADATA_ONLY_NOT_INGESTED",
        "provenance_and_license": "Official Central Legislation — direct India Code handle not yet fetched into staging.",
    },
]


def get_initial_source_inventory() -> List[LegalSourceRegistryEntry]:
    """Validates and returns all 27 atomic records in the Phase 2B.0 Initial Legal-Source Inventory."""
    return [LegalSourceRegistryEntry(**item) for item in _RAW_SOURCE_INVENTORY]


def summarize_inventory_coverage() -> Dict:
    entries = get_initial_source_inventory()
    by_source_check: Dict[str, int] = {}
    by_ingestion_state: Dict[str, int] = {}
    by_domain: Dict[str, List[str]] = {spec["domain_id"]: [] for spec in CANONICAL_DOMAIN_SPECS}

    for entry in entries:
        sc = entry.source_check_status.value
        by_source_check[sc] = by_source_check.get(sc, 0) + 1
        st = entry.corpus_ingestion_state.value
        by_ingestion_state[st] = by_ingestion_state.get(st, 0) + 1
        for dom in entry.canonical_domains:
            by_domain[dom.value].append(entry.registry_id)

    return {
        "total_registered_sources": len(entries),
        "all_pending_qualified_legal_review": all(
            e.legal_review_status == VerificationLabel.PENDING_QUALIFIED_LEGAL_REVIEW for e in entries
        ),
        "by_source_check_status": by_source_check,
        "by_corpus_ingestion_state": by_ingestion_state,
        "sources_per_canonical_domain": {k: len(v) for k, v in by_domain.items()},
    }
