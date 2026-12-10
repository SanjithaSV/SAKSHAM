"""
Progressive Guided Conversational Intake ('Get Legal Help') & Dual Explanation Engine.

Design guarantees:
1. Never asks all questions simultaneously — detects the situation domain and asks ONE contextual question at a time.
2. Strictly separates:
   - USER_STATED facts
   - DOCUMENT_EXTRACTED facts
   - UNESTABLISHED facts (missing items)
   - PRELIMINARY_AI_INTERPRETATION (grounded in RAG citations, never presented as verified fact)
3. Dual Explanation System generates both CLIENT plain-language view and LAWYER technical brief
   from the same underlying case facts and retrieved provisions.
"""
from typing import Dict, List, Optional
from sqlalchemy.orm import Session

from app.intelligence.rag import hybrid_retrieve_provisions
from app.models import Case, Document


DOMAIN_QUESTION_FLOWS: Dict[str, List[Dict]] = {
    "inheritance_succession": [
        {
            "key": "location",
            "question": "Where is the property or family home located (for example, which district or town in Karnataka or another state)?",
            "why_we_ask": "Property records and revenue procedures (like RTC/Pahani or municipal Khata) depend on the state and district.",
            "options": ["Bengaluru Urban / Rural, Karnataka", "Mysuru / Mandya / Hassan, Karnataka", "Dharwad / Belagavi / North Karnataka", "Mangaluru / Udupi / Coastal Karnataka", "Another district in Karnataka or India"],
        },
        {
            "key": "personal_law",
            "question": "If you are comfortable sharing, which personal or religious law governed your family member (for example, Hindu/Jain/Sikh/Buddhist, Muslim, Christian, or Special Marriage Act)?",
            "why_we_ask": "In India, inheritance rules differ significantly across personal laws—SAKSHAM never assumes one uniform rule.",
            "options": ["Hindu / Jain / Buddhist / Sikh", "Muslim (Sunni / Shia)", "Christian", "Special Marriage Act / Inter-faith", "Not sure"],
        },
        {
            "key": "will_status",
            "question": "Do you know whether a written Will was left behind?",
            "why_we_ask": "Whether someone died with a valid Will or without one (intestate) changes how the law divides self-acquired property.",
            "options": ["No Will was left", "Relatives claim there is a Will, but I have not seen it", "Yes, there is a written Will", "I am not sure yet"],
        },
        {
            "key": "property_nature",
            "question": "As far as you know, was this property bought/earned by the deceased person (self-acquired) or inherited across generations (ancestral family property)?",
            "why_we_ask": "Ancestral coparcenary property and self-acquired property follow distinct rules, though daughters have strong rights in both.",
            "options": ["Bought / earned by my parent or spouse (Self-acquired)", "Inherited family / ancestral land or house", "Both ancestral and self-acquired properties", "Not sure — I don't have the deeds"],
        },
        {
            "key": "transfer_status",
            "question": "Have other family members already changed revenue records (Khata/RTC), asked you to sign papers, or tried to sell the property?",
            "why_we_ask": "This helps identify whether urgent protective steps (like checking Encumbrance Certificates or seeking a temporary injunction) are needed.",
            "options": ["No transfer yet, only verbal refusal", "They changed Khata / RTC mutation without me", "They are pressuring me to sign a release paper", "They are trying to sell or mortgage the property now", "Not sure"],
        },
    ],
    "matrimonial_residence": [
        {
            "key": "location",
            "question": "Which city or district are you currently staying in?",
            "why_we_ask": "Helps locate your nearest Karnataka Protection Officer, Sakhi One Stop Centre, Family Court, or DLSA.",
            "options": ["Bengaluru", "Mysuru", "Hubballi-Dharwad", "Mangaluru", "Other district in Karnataka / India"],
        },
        {
            "key": "immediate_safety",
            "question": "Are you facing an immediate threat of being locked out, evicted, or physically harmed right now?",
            "why_we_ask": "If there is urgent danger, immediate protection orders under the Domestic Violence Act and Helpline 181 / 112 take priority.",
            "options": ["Yes, they are threatening to force me out soon", "I have already been asked to leave / locked out", "No immediate physical danger, seeking clarity on my rights"],
        },
        {
            "key": "house_ownership",
            "question": "Whose name is the matrimonial home currently owned or rented in?",
            "why_we_ask": "Section 17 of the Domestic Violence Act protects your right to reside in a shared household even if you do not own or rent it.",
            "options": ["Husband's name", "In-laws' (mother-in-law / father-in-law) name", "Jointly owned", "Rented house", "Not sure"],
        },
        {
            "key": "residence_proof",
            "question": "Do you have any document or record showing you lived at that address (such as ID address, bank passbook, delivery receipt, or children's school record)?",
            "why_we_ask": "Simple proof of residence helps establish the 'shared household' when requesting a Residence Order.",
            "options": ["Yes, I have address proof / messages / photos", "My documents are locked inside the house", "Not sure what counts as proof"],
        },
    ],
    "stridhan_property": [
        {
            "key": "location",
            "question": "Where are you currently located, and where are your jewellery or belongings being kept?",
            "why_we_ask": "Determines jurisdiction for filing a recovery claim or Section 19(8) Domestic Violence Act application.",
            "options": ["In Karnataka (same city as matrimonial home)", "Staying with parents in another Karnataka town/district", "Outside Karnataka"],
        },
        {
            "key": "asset_types",
            "question": "What types of Stridhan or personal belongings are being withheld?",
            "why_we_ask": "Helps organise an itemised inventory of gifts and assets.",
            "options": ["Gold / silver jewellery", "Cash / bank transfers given to me", "Certificates, passport & personal documents", "Multiple items (jewellery, cash, documents, household gifts)"],
        },
        {
            "key": "evidence_available",
            "question": "Do you or your parents have any purchase bills, wedding photographs wearing the jewellery, bank transfer records, or gift lists?",
            "why_we_ask": "Even if original bills are missing, wedding photos and family bank records are recognised corroborative evidence.",
            "options": ["Yes, we have some bills and wedding photos", "Only wedding photos and family witnesses (no bills)", "No records collected yet"],
        },
    ],
    "marriage_divorce_maintenance": [
        {
            "key": "location",
            "question": "Which district or city are you currently residing in?",
            "why_we_ask": "A woman can file a maintenance petition in the Family Court / JMFC where she currently resides (even at her parental home).",
            "options": ["Bengaluru", "Mysuru", "Dharwad / Hubballi", "Mangaluru", "Another district in Karnataka / India"],
        },
        {
            "key": "dependents",
            "question": "Are minor or dependent children living with you, and do you currently have independent income sufficient for all expenses?",
            "why_we_ask": "Courts assess monthly household, rent, medical, and children's education expenses alongside both spouses' earning capacity.",
            "options": ["I have no independent income right now", "I have children with me and need support for us", "I earn a modest income, not enough to cover expenses"],
        },
        {
            "key": "spouse_income_info",
            "question": "Do you know your spouse's occupation, employer, business, or approximate income?",
            "why_we_ask": "Even partial details help your lawyer request mandatory financial disclosure under the Supreme Court's Rajnesh v. Neha guidelines.",
            "options": ["Salaried employee (I know employer details)", "Self-employed / business / agricultural income", "I have very limited details of his finances"],
        },
    ],
    "financial_assets_nominations": [
        {
            "key": "asset_kind",
            "question": "Which financial assets of the deceased family member are involved?",
            "why_we_ask": "Nomination rules differ slightly between Bank Deposits, Life Insurance (post-2015 beneficial nominees), EPF/Pension, and Shares.",
            "options": ["Bank savings / Fixed Deposits (FDs)", "Life Insurance (LIC / private insurer)", "EPF / Employer Pension / Gratuity", "Shares / Mutual Funds / Multiple assets"],
        },
        {
            "key": "relationship_and_nominee",
            "question": "What was your relationship with the deceased, and who is claiming the funds as nominee?",
            "why_we_ask": "Helps check whether you are a primary legal heir entitled to a share despite someone else being listed as nominee.",
            "options": ["I am the widow; his brother/parent is nominee", "I am the daughter; my brother is nominee", "No nominee was registered; bank is asking for Succession Certificate"],
        },
        {
            "key": "personal_law",
            "question": "Which personal law governed the deceased (Hindu, Muslim, Christian, Special Marriage Act), and did they leave a Will?",
            "why_we_ask": "Underlying ownership of bank/share proceeds follows applicable succession law or a valid Will.",
            "options": ["Hindu — No Will", "Muslim — No Will", "Christian / Special Marriage Act — No Will", "A Will exists / Not sure"],
        },
    ],
}


def detect_intake_domain(narrative: str, selected_category: Optional[str] = None) -> str:
    if selected_category and selected_category in [
        "inheritance_succession",
        "ancestral_self_acquired",
        "joint_ownership_partition",
        "wills_testamentary",
        "marriage_divorce_maintenance",
        "stridhan_property",
        "matrimonial_residence",
        "financial_assets_nominations",
        "property_disputes_remedies",
        "free_legal_aid",
    ]:
        return selected_category

    text = (narrative or "").lower()
    if any(k in text for k in ["stridhan", "jewellery", "jewelry", "gold", "locker", "wedding gift"]):
        return "stridhan_property"
    if any(k in text for k in ["throw me out", "evict", "locked out", "shared household", "in-laws house", "matrimonial home", "domestic violence"]):
        return "matrimonial_residence"
    if any(k in text for k in ["maintenance", "alimony", "school fee", "husband left", "divorce", "financial support"]):
        return "marriage_divorce_maintenance"
    if any(k in text for k in ["nominee", "nomination", "bank account", "fixed deposit", "lic", "insurance", "epf", "pension"]):
        return "financial_assets_nominations"
    if any(k in text for k in ["will", "forged will", "testament"]):
        return "wills_testamentary"
    if any(k in text for k in ["release deed", "relinquish", "partition", "sign stamp paper"]):
        return "joint_ownership_partition"
    return "inheritance_succession"


def evaluate_guided_intake_step(
    db: Session,
    *,
    initial_narrative: str,
    selected_category: Optional[str],
    answers: Dict[str, str],
    uploaded_document_summaries: Optional[List[Dict]] = None,
) -> Dict:
    """
    Processes the current state of conversational intake and returns:
    1. Next single contextual follow-up question (if any remain).
    2. Strictly separated fact buckets:
       - user_stated_facts
       - document_extracted_facts
       - unestablished_facts
       - preliminary_ai_interpretations
    3. Grounded legal provisions & immediate supportive next steps.
    """
    domain = detect_intake_domain(initial_narrative, selected_category)
    flow_key = domain if domain in DOMAIN_QUESTION_FLOWS else "inheritance_succession"
    flow = DOMAIN_QUESTION_FLOWS[flow_key]

    next_question = None
    unestablished_facts: List[Dict] = []

    for step in flow:
        k = step["key"]
        if k not in answers or not str(answers[k]).strip():
            if next_question is None:
                next_question = step
            unestablished_facts.append(
                {
                    "label": step["key"].replace("_", " ").title(),
                    "detail": step["question"],
                    "why_needed": step["why_we_ask"],
                }
            )

    # Always flag core verification items that remain unestablished until documentary review
    unestablished_facts.append(
        {
            "label": "Complete Genealogical / Legal Heir Verification",
            "detail": "Official Death Certificate / Family Tree / Title Deeds have not yet been verified by an authorised advocate.",
            "why_needed": "Exact legal claims or shares cannot be finalised without verifying all surviving heirs and original deeds.",
        }
    )

    user_stated_facts: List[Dict] = [
        {
            "label": "Initial Situation Shared by You",
            "value": initial_narrative.strip(),
            "source_badge": "USER_STATED",
        }
    ]
    label_map = {
        "location": "Location / Jurisdiction Stated",
        "personal_law": "Applicable Personal Law Stated",
        "will_status": "Will Status Stated",
        "property_nature": "Nature of Property Stated",
        "transfer_status": "Current Property / Transfer Status Stated",
        "immediate_safety": "Immediate Safety / Eviction Risk Stated",
        "house_ownership": "Matrimonial Home Ownership Stated",
        "residence_proof": "Residence Proof Availability Stated",
        "asset_types": "Withheld Stridhan / Assets Stated",
        "evidence_available": "Supporting Bills / Photos Stated",
        "dependents": "Income & Dependent Children Stated",
        "spouse_income_info": "Spouse Occupation / Income Stated",
        "asset_kind": "Financial Asset Category Stated",
        "relationship_and_nominee": "Heir & Nominee Context Stated",
    }
    for k, val in answers.items():
        if str(val).strip():
            user_stated_facts.append(
                {
                    "label": label_map.get(k, k.replace("_", " ").title()),
                    "value": str(val).strip(),
                    "source_badge": "USER_STATED",
                }
            )

    document_extracted_facts: List[Dict] = []
    for doc_sum in uploaded_document_summaries or []:
        document_extracted_facts.append(
            {
                "label": f"Extracted from {doc_sum.get('filename', 'Uploaded Document')} ({doc_sum.get('category', 'Document')})",
                "value": doc_sum.get("summary") or "Document uploaded; automated metadata extracted (unverified).",
                "source_badge": "DOCUMENT_EXTRACTED",
                "document_id": doc_sum.get("id"),
            }
        )

    combined_query = initial_narrative + " " + " ".join(str(v) for v in answers.values())
    retrieved = hybrid_retrieve_provisions(db, combined_query, domain_category=None, top_k=3)

    preliminary_interpretations: List[Dict] = []
    for r in retrieved[:2]:
        preliminary_interpretations.append(
            {
                "heading": r["heading"],
                "citation": r["section_or_citation"],
                "plain_explanation": r["plain_language_explanation"],
                "karnataka_note": r["karnataka_implementation_note"],
                "caution": r["caution_note"],
                "source_title": r["source"]["title"],
                "source_badge": "PRELIMINARY_AI_INTERPRETATION",
            }
        )

    recommended_documents = _recommend_documents_for_domain(domain)
    progress_total = len(flow)
    progress_answered = sum(1 for s in flow if str(answers.get(s["key"], "")).strip())

    return {
        "detected_domain": domain,
        "intake_complete": next_question is None,
        "progress": {
            "answered": progress_answered,
            "total": progress_total,
        },
        "next_question": next_question,
        "epistemic_summary": {
            "user_stated_facts": user_stated_facts,
            "document_extracted_facts": document_extracted_facts,
            "unestablished_information": unestablished_facts,
            "preliminary_ai_interpretations": preliminary_interpretations,
        },
        "recommended_documents": recommended_documents,
        "retrieved_sources": retrieved,
        "legal_aid_reminder": (
            "Under Section 12(c) of the Legal Services Authorities Act, 1987, every woman in India is eligible "
            "to apply for free legal services through NALSA / Karnataka State Legal Services Authority / District Legal Services Authorities."
        ),
        "disclaimer": (
            "SAKSHAM provides preliminary legal information organised from statutory references. "
            "Assumptions are never treated as verified facts, and only an authorised legal professional can provide binding legal advice."
        ),
    }


def _recommend_documents_for_domain(domain: str) -> List[Dict]:
    mapping = {
        "inheritance_succession": [
            {"category": "DEATH_CERTIFICATE", "title": "Death Certificate of Deceased Family Member"},
            {"category": "IDENTITY_FAMILY", "title": "Family Tree / Genealogical Certificate (Vamshavruksha)"},
            {"category": "PROPERTY_DOCUMENT", "title": "RTC (Pahani) / Khata Extract & Encumbrance Certificate (EC)"},
            {"category": "SALE_DEED", "title": "Parent Title Deed / Partition Deed (if available)"},
        ],
        "matrimonial_residence": [
            {"category": "IDENTITY_FAMILY", "title": "Marriage Certificate / Wedding Photos & Address Proof at Shared Household"},
            {"category": "OTHER_EVIDENCE", "title": "Messages, Notices, or Police / Sakhi Centre Complaint Copies (if any)"},
        ],
        "stridhan_property": [
            {"category": "FINANCIAL_RECORD", "title": "Jewellery Purchase Invoices / Bank Transfer Records"},
            {"category": "OTHER_EVIDENCE", "title": "Itemised Stridhan List & Wedding Photographs Showing Ornaments"},
        ],
        "marriage_divorce_maintenance": [
            {"category": "IDENTITY_FAMILY", "title": "Marriage Proof & Children's Birth / School Fee Records"},
            {"category": "FINANCIAL_RECORD", "title": "Monthly Expense Receipts, Bank Statements & Any Proof of Spouse's Income"},
        ],
        "financial_assets_nominations": [
            {"category": "DEATH_CERTIFICATE", "title": "Death Certificate & Legal Heir / Family Tree Certificate"},
            {"category": "FINANCIAL_RECORD", "title": "Bank Passbook / FD Receipt / Insurance Policy / EPF Details"},
        ],
    }
    return mapping.get(
        domain,
        [
            {"category": "PROPERTY_DOCUMENT", "title": "Relevant Property / Financial Records (RTC, Khata, EC, Deeds)"},
            {"category": "IDENTITY_FAMILY", "title": "Identity & Family Relationship Proof"},
            {"category": "LEGAL_NOTICE", "title": "Any Legal Notice or Official Correspondence Received"},
        ],
    )


def generate_dual_case_explanation(db: Session, case: Case, documents: List[Document]) -> Dict:
    """
    Generates synchronized CLIENT and LAWYER representations from the exact same underlying
    case facts, extracted document entities, missing-information items, and retrieved statutes.
    """
    accessible_doc_ids = {d.id for d in documents}
    visible_facts = [
        f for f in case.facts if f.source_document_id is None or f.source_document_id in accessible_doc_ids
    ]
    fact_texts = " ".join([f"{f.fact_label}: {f.fact_value}" for f in visible_facts])
    query = f"{case.title}. {case.summary}. {case.personal_law_context or ''} {fact_texts}"
    provisions = hybrid_retrieve_provisions(db, query, domain_category=None, top_k=4)

    user_facts = [f for f in visible_facts if f.source_type == "USER_STATED"]
    doc_facts = [f for f in visible_facts if f.source_type == "DOCUMENT_EXTRACTED"]
    unestablished = [f for f in visible_facts if f.source_type == "UNESTABLISHED"]
    lawyer_notes = [f for f in visible_facts if f.source_type == "LAWYER_NOTE"]

    next_steps: List[str] = []
    for p in provisions[:2]:
        for step in p.get("practical_next_steps", [])[:2]:
            if step not in next_steps:
                next_steps.append(step)

    client_view = {
        "audience": "CLIENT",
        "headline": f"Understanding Your Position: {case.title}",
        "plain_meaning": (
            provisions[0]["plain_language_explanation"]
            if provisions
            else "Your matter has been recorded. A lawyer will need to review your specific documents and applicable personal law."
        ),
        "karnataka_guidance": (
            provisions[0].get("karnataka_implementation_note") if provisions else None
        ),
        "possible_next_steps": next_steps,
        "what_you_shared_count": len(user_facts),
        "from_your_documents_count": len(doc_facts),
        "what_is_still_needed": [u.fact_value for u in unestablished] + (case.missing_info_items_json or []),
        "uncertainty_indicator": (
            "Preliminary AI-assisted explanation grounded in statutory references. "
            "Exact legal entitlements require verification of original documents, family genealogy, and personal law by an advocate."
        ),
        "sources": [
            {
                "heading": p["heading"],
                "citation": p["section_or_citation"],
                "source_title": p["source"]["title"],
                "official_url": p["source"]["official_reference_url"],
            }
            for p in provisions
        ],
    }

    potential_issues = [
        f"Applicability & scope under {p['section_or_citation']} ({p['personal_law_applicability']})"
        for p in provisions
    ]
    if any("transfer" in (f.fact_value or "").lower() or "sell" in (f.fact_value or "").lower() for f in case.facts):
        potential_issues.append("Urgency assessment for interim relief under Order XXXIX Rules 1 & 2 CPC / revenue mutation objection.")

    lawyer_view = {
        "audience": "LAWYER",
        "case_reference": case.case_number,
        "jurisdiction": f"{case.district or 'District TBD'}, {case.state_jurisdiction}",
        "personal_law_and_property_matrix": {
            "personal_law_context": case.personal_law_context or "Unverified — confirm at first conference",
            "property_type_context": case.property_type_context or "Unverified — inspect parent deed & revenue history",
        },
        "structured_facts": {
            "client_stated": [{"id": f.id, "label": f.fact_label, "value": f.fact_value, "verified": f.verified_by_lawyer} for f in user_facts],
            "document_extracted_unverified": [{"id": f.id, "label": f.fact_label, "value": f.fact_value, "verified": f.verified_by_lawyer} for f in doc_facts],
            "lawyer_notes": [{"id": f.id, "label": f.fact_label, "value": f.fact_value} for f in lawyer_notes],
        },
        "potential_legal_issues": potential_issues,
        "statutory_and_judicial_authorities": [
            {
                "provision_id": p["provision_id"],
                "citation": p["section_or_citation"],
                "heading": p["heading"],
                "legal_principle": p["legal_text_or_principle"],
                "applicability": p["personal_law_applicability"],
                "karnataka_note": p["karnataka_implementation_note"],
                "authority_tier": p["source"]["authority_tier"],
            }
            for p in provisions
        ],
        "missing_information_and_evidentiary_gaps": [u.fact_value for u in unestablished] + (case.missing_info_items_json or []),
        "consented_document_count": len(documents),
        "professional_verification_banner": (
            "AI-ASSISTED PRELIMINARY BRIEF: Distinguished from verified legal conclusions. "
            "Counsel must independently verify primary statutes, limitation dates, and certified title/revenue extracts."
        ),
    }

    return {
        "case_id": case.id,
        "client_explanation": client_view,
        "lawyer_explanation": lawyer_view,
    }


def generate_lawyer_draft_template(
    db: Session,
    *,
    draft_type: str,
    case: Optional[Case],
    custom_instructions: Optional[str] = None,
) -> Dict:
    """Generates a structured, advocate-review-mandatory legal draft outline grounded in case facts."""
    case_title = case.title if case else "[Matter Title]"
    jurisdiction = f"{case.district or '[District]'}, {case.state_jurisdiction}" if case else "[District], Karnataka"
    stated_facts = (
        "\n".join([f"   - {f.fact_label}: {f.fact_value}" for f in case.facts if f.source_type in ("USER_STATED", "LAWYER_NOTE")][:6])
        if case and case.facts
        else "   - [Insert chronologically verified client facts here]"
    )

    templates = {
        "PARTITION_LEGAL_NOTICE": f"""[PRELIMINARY AI-ASSISTED DRAFT — FOR ADVOCATE REVIEW & VERIFICATION ONLY]

REGISTERED POST A.D. / SPEED POST
LEGAL NOTICE DEMANDING PARTITION AND SEPARATE POSSESSION

Date: [DD/MM/YYYY]
Place: {jurisdiction}

To,
1. [Name & Address of Co-sharer / Noticee No. 1]
2. [Name & Address of Co-sharer / Noticee No. 2]

Under instructions from and on behalf of my client, [Client Full Name], D/o / W/o [Name], residing at [Address], I hereby serve upon you the following Legal Notice:

1. FACTUAL BACKGROUND (TO BE VERIFIED AGAINST CERTIFIED RECORDS):
{stated_facts}

2. STATUTORY ENTITLEMENT:
   - That my client holds an undivided lawful share and right in the schedule property(ies) [verify applicable statute: e.g., Section 6 / Section 8 of the Hindu Succession Act, 1956 read with Vineeta Sharma v. Rakesh Sharma, (2020) 9 SCC 1, OR applicable Indian Succession Act / Shariat succession provisions].
   - That mere mutation of revenue entries (RTC/Khata) in the name of one co-heir neither confers exclusive title nor extinguishes my client's lawful share.

3. DEMAND & NOTICE AGAINST ALIENATION:
   - You are hereby called upon within [15 / 30] days of receipt of this Notice to come forward to effect an amicable partition by metes and bounds and deliver separate possession of my client's lawful share, and render true accounts of mesne profits/income.
   - Take further notice that any attempt to alienate, encumber, or create third-party rights in the Schedule Property shall not bind my client and will constrain my client to institute a Suit for Partition, Separate Possession, and Temporary Injunction under Order XXXIX Rules 1 & 2 CPC at your risk as to costs.

SCHEDULE OF PROPERTY
[Insert exact Survey No. / Khata No., Village/Ward, Taluk, District ({jurisdiction}), Measurements, and Boundaries from certified Deeds/RTC]

[Advocate Name &KSBC Enrolment No.]
Advocate for Notice-Sender""",

        "PWDVA_RESIDENCE_STRIDHAN_OUTLINE": f"""[PRELIMINARY AI-ASSISTED DRAFT — FOR ADVOCATE REVIEW & VERIFICATION ONLY]

IN THE COURT OF THE JUDICIAL MAGISTRATE FIRST CLASS AT {jurisdiction.upper()}
Crl. Misc. No. ________ / 2026

IN THE MATTER OF:
Application under Section 12 read with Sections 17, 18, 19 (including Sec 19(8)), 20 & 23 of the Protection of Women from Domestic Violence Act, 2005.

BETWEEN:
[Aggrieved Woman's Name & Address]                                  ... PETITIONER
AND:
[Respondent(s) Name & Address]                                      ... RESPONDENT(S)

PRELIMINARY PLEADINGS OUTLINE ({case_title}):
1. Domestic Relationship & Shared Household (Sec 2(f) & Sec 2(s) PWDVA; Satish Chander Ahuja v. Sneha Ahuja, (2021) 1 SCC 414):
{stated_facts}

2. Interim & Main Reliefs to Verify with Client:
   a) Residence Order (Sec 17 & Sec 19): Restraining respondents from dispossessing or throwing out the Petitioner from the shared household at [Address], or directing secure alternate accommodation / rent under Sec 19(1)(f).
   b) Return of Stridhan & Personal Documents (Sec 19(8)): Directing return of ornaments, valuables, and certificates per Annexure-A Itemised Stridhan Schedule.
   c) Monetary Relief & Interim Maintenance (Sec 20 & Sec 23): Along with Enclosure-I Affidavit of Assets & Liabilities mandated under Rajnesh v. Neha, (2021) 2 SCC 324.

VERIFICATION CHECKLIST BEFORE FILING:
[ ] Domestic Incident Report (DIR) / Protection Officer coordination (if applicable)
[ ] Itemised Stridhan Annexure & supporting invoices/photographs
[ ] Rajnesh v. Neha Asset & Liability Disclosure Affidavit""",

        "REVENUE_MUTATION_OBJECTION": f"""[PRELIMINARY AI-ASSISTED DRAFT — FOR ADVOCATE REVIEW & VERIFICATION ONLY]

BEFORE THE TAHSILDAR / ASSISTANT COMMISSIONER, {jurisdiction.upper()}
OBJECTION / REPRESENTATION UNDER KARNATAKA LAND REVENUE ACT, 1964 (SECTIONS 128, 129 / 136(2))

Subject: Formal Objection to Mutation / Khata Transfer omitting lawful female legal heir in respect of Property [Survey No. / Khata No.] regarding "{case_title}".

Respected Sir/Madam,
1. I, [Client Name], am the lawful [Daughter / Widow / Mother / Co-heir] of Late [Deceased Name], who passed away on [Date of Death — enclose Death Certificate].
2. Case Facts Summary:
{stated_facts}
3. It has come to my notice that an application/entry is being pursued to mutate the revenue records omitting my name as a lawful legal heir.
4. Kindly record this formal objection in the Register of Disputed Cases under Section 129 of the Karnataka Land Revenue Act, 1964, issue notice to all legal heirs per the complete Genealogical Tree, and refrain from effecting unilateral mutation.

Enclosures to Attach:
1. Copy of Death Certificate
2. Complete Genealogical Tree (Vamshavruksha)
3. Copy of latest RTC (Pahani) / Khata Extract
4. Identity & Address Proof""",
    }

    body = templates.get(draft_type, templates["PARTITION_LEGAL_NOTICE"])
    if custom_instructions:
        body += f"\n\n--- ADVOCATE CUSTOM INSTRUCTIONS NOTE ---\n{custom_instructions.strip()}"

    return {
        "draft_type": draft_type,
        "case_id": case.id if case else None,
        "content": body,
        "is_ai_assisted_draft": True,
        "mandatory_warning": (
            "DRAFTING SAFEGUARD: This template is a preliminary AI-assisted working draft. "
            "Bracketed placeholders, statutory citations, limitation dates, and property schedules MUST be "
            "verified and finalised by an enrolled advocate before service or filing."
        ),
    }
