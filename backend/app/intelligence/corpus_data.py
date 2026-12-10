"""
Curated Legal Knowledge Collection & Legal Aid Directory for SAKSHAM (India / Karnataka).

NOTE ON PROVENANCE:
- Every entry carries explicit statutory citations, personal-law scope, version/amendment notes,
  and official India Code / Supreme Court provenance metadata.
- Entries are labelled as SAKSHAM Curated Reference Summaries grounded in official Indian statutes
  and reported Supreme Court decisions until live India Code / eCourts bulk ingestion is connected.
"""

LEGAL_DOMAINS = [
    {
        "id": "inheritance_succession",
        "title": "Women's Inheritance & Succession Rights",
        "short_description": "Equal rights of daughters, widows, and mothers across applicable personal laws when a family member passes away.",
        "icon": "Scale",
    },
    {
        "id": "ancestral_self_acquired",
        "title": "Ancestral & Self-Acquired Property",
        "short_description": "How rights differ between inherited family coparcenary property and property purchased by an individual.",
        "icon": "Landmark",
    },
    {
        "id": "joint_ownership_partition",
        "title": "Joint Ownership & Partition",
        "short_description": "Claiming your separate share, demanding partition, and protecting against forced or unregistered relinquishment.",
        "icon": "Split",
    },
    {
        "id": "wills_testamentary",
        "title": "Wills & Testamentary Succession",
        "short_description": "Checking whether a Will is legally valid, witness requirements, and limits on testamentary disposition.",
        "icon": "FileSignature",
    },
    {
        "id": "marriage_divorce_maintenance",
        "title": "Marriage, Divorce & Maintenance Rights",
        "short_description": "Financial support, interim and permanent maintenance, and mandatory financial disclosure rules.",
        "icon": "HeartHandshake",
    },
    {
        "id": "stridhan_property",
        "title": "Stridhan & Women's Absolute Property",
        "short_description": "Exclusive legal ownership over jewellery, gifts, cash, and assets received before, during, or after marriage.",
        "icon": "Gem",
    },
    {
        "id": "matrimonial_residence",
        "title": "Rights Concerning Matrimonial Residence",
        "short_description": "Your legal right to reside in the shared household and protection against unlawful eviction.",
        "icon": "Home",
    },
    {
        "id": "financial_assets_nominations",
        "title": "Financial Assets, Nominations & Claims",
        "short_description": "Bank accounts, insurance policies, EPF/pension claims, and why a nominee does not override legal heirs.",
        "icon": "Wallet",
    },
    {
        "id": "property_disputes_remedies",
        "title": "Property Disputes & Legal Remedies",
        "short_description": "Stopping unauthorized property sales, issuing legal notices, checking Karnataka RTC/EC records, and civil remedies.",
        "icon": "ShieldAlert",
    },
    {
        "id": "free_legal_aid",
        "title": "Access to Free Legal Aid",
        "short_description": "Statutory eligibility of women for free legal services under Section 12(c) via NALSA, KSLSA, and DLSAs.",
        "icon": "HelpingHand",
    },
]


CURATED_LEGAL_SOURCES = [
    {
        "source_code": "HSA_1956",
        "title": "The Hindu Succession Act, 1956 (as amended by Act 39 of 2005)",
        "source_type": "STATUTE",
        "authority_tier": "PRIMARY_AUTHORITATIVE",
        "jurisdiction": "India (applies to Hindus, Buddhists, Jains, and Sikhs)",
        "year": 1956,
        "version_or_amendment_note": "Includes Hindu Succession (Amendment) Act, 2005 (w.e.f. 09-09-2005); supersedes earlier state-only coparcenary restrictions.",
        "official_reference_url": "https://www.indiacode.nic.in/handle/123456789/1713",
        "provenance_and_license": "Official Central Legislation (India Code) — Curated SAKSHAM statutory summary",
        "is_authoritative": True,
    },
    {
        "source_code": "SC_VINEETA_SHARMA_2020",
        "title": "Vineeta Sharma v. Rakesh Sharma & Ors., (2020) 9 SCC 1",
        "source_type": "SUPREME_COURT_JUDGMENT",
        "authority_tier": "PRIMARY_AUTHORITATIVE",
        "jurisdiction": "Supreme Court of India (Binding across India under Article 141)",
        "year": 2020,
        "version_or_amendment_note": "3-Judge Bench authoritative interpretation of Section 6 of the Hindu Succession Act, 1956.",
        "official_reference_url": "https://main.sci.gov.in/",
        "provenance_and_license": "Supreme Court of India Reported Judgment — Curated SAKSHAM ratio summary",
        "is_authoritative": True,
    },
    {
        "source_code": "ISA_1925",
        "title": "The Indian Succession Act, 1925",
        "source_type": "STATUTE",
        "authority_tier": "PRIMARY_AUTHORITATIVE",
        "jurisdiction": "India (Testamentary rules & Christian/Special Marriage intestate succession)",
        "year": 1925,
        "version_or_amendment_note": "Includes Indian Succession (Amendment) Act, 2002 removing mandatory probate bar for Indian Christians.",
        "official_reference_url": "https://www.indiacode.nic.in/handle/123456789/2385",
        "provenance_and_license": "Official Central Legislation (India Code) — Curated SAKSHAM statutory summary",
        "is_authoritative": True,
    },
    {
        "source_code": "SHARIAT_1937",
        "title": "The Muslim Personal Law (Shariat) Application Act, 1937",
        "source_type": "STATUTE",
        "authority_tier": "PRIMARY_AUTHORITATIVE",
        "jurisdiction": "India (applies to Muslims in matters of intestate succession and women's special property)",
        "year": 1937,
        "version_or_amendment_note": "Statutory application of Muslim Personal Law rules (Sunni/Hanafi and Shia succession frameworks).",
        "official_reference_url": "https://www.indiacode.nic.in/handle/123456789/2303",
        "provenance_and_license": "Official Central Legislation (India Code) — Curated SAKSHAM statutory summary",
        "is_authoritative": True,
    },
    {
        "source_code": "REG_ACT_1908",
        "title": "The Registration Act, 1908 & Partition Act, 1893",
        "source_type": "STATUTE",
        "authority_tier": "PRIMARY_AUTHORITATIVE",
        "jurisdiction": "India (with Karnataka Registration & Stamp procedural implementation)",
        "year": 1908,
        "version_or_amendment_note": "Section 17 & Section 49 governing compulsory registration of release/relinquishment and partition deeds.",
        "official_reference_url": "https://www.indiacode.nic.in/handle/123456789/15937",
        "provenance_and_license": "Official Central Legislation (India Code) — Curated SAKSHAM statutory summary",
        "is_authoritative": True,
    },
    {
        "source_code": "PWDVA_2005",
        "title": "The Protection of Women from Domestic Violence Act, 2005",
        "source_type": "STATUTE",
        "authority_tier": "PRIMARY_AUTHORITATIVE",
        "jurisdiction": "India (Secular civil protection & residence remedy available to all women)",
        "year": 2005,
        "version_or_amendment_note": "Read with Satish Chander Ahuja v. Sneha Ahuja, (2021) 1 SCC 414 on shared household rights.",
        "official_reference_url": "https://www.indiacode.nic.in/handle/123456789/2021",
        "provenance_and_license": "Official Central Legislation (India Code) — Curated SAKSHAM statutory summary",
        "is_authoritative": True,
    },
    {
        "source_code": "BNSS_MAINTENANCE_2023",
        "title": "Bharatiya Nagarik Suraksha Sanhita, 2023 (Section 144) & Rajnesh v. Neha (2021) 2 SCC 324",
        "source_type": "STATUTE",
        "authority_tier": "PRIMARY_AUTHORITATIVE",
        "jurisdiction": "India (Secular maintenance remedy; corresponds to former Section 125 CrPC)",
        "year": 2023,
        "version_or_amendment_note": "BNSS 2023 effective 01-07-2024; read with personal law maintenance statutes (HMA Sec 24/25, SMA Sec 36/37).",
        "official_reference_url": "https://www.indiacode.nic.in/",
        "provenance_and_license": "Official Central Legislation & Supreme Court Guideline — Curated SAKSHAM summary",
        "is_authoritative": True,
    },
    {
        "source_code": "SC_STRIDHAN_PRECEDENTS",
        "title": "Pratibha Rani v. Suraj Kumar (1985) 2 SCC 370 & Maya Gopinathan v. Anoop S.B. (2024 INSC 343)",
        "source_type": "SUPREME_COURT_JUDGMENT",
        "authority_tier": "PRIMARY_AUTHORITATIVE",
        "jurisdiction": "Supreme Court of India",
        "year": 2024,
        "version_or_amendment_note": "Reaffirms woman's absolute, exclusive title over Stridhan; husband/in-laws have no ownership right.",
        "official_reference_url": "https://main.sci.gov.in/",
        "provenance_and_license": "Supreme Court of India Reported Judgments — Curated SAKSHAM ratio summary",
        "is_authoritative": True,
    },
    {
        "source_code": "SC_NOMINATION_PRECEDENTS",
        "title": "Smt. Sarbati Devi v. Smt. Usha Devi (1984) 1 SCC 424 & Shakti Yezdani v. Jayanand Salgaonkar (2024) 4 SCC 642",
        "source_type": "SUPREME_COURT_JUDGMENT",
        "authority_tier": "PRIMARY_AUTHORITATIVE",
        "jurisdiction": "Supreme Court of India",
        "year": 2024,
        "version_or_amendment_note": "Governs Insurance Act Sec 39, Banking Regulation Act Sec 45ZA, and Companies Act nominations vs succession.",
        "official_reference_url": "https://main.sci.gov.in/",
        "provenance_and_license": "Supreme Court of India Reported Judgments — Curated SAKSHAM ratio summary",
        "is_authoritative": True,
    },
    {
        "source_code": "CPC_REMEDIES_1908",
        "title": "Code of Civil Procedure, 1908 (Order XXXIX Rules 1 & 2) & Karnataka Land Revenue Act, 1964",
        "source_type": "STATUTE",
        "authority_tier": "PRIMARY_AUTHORITATIVE",
        "jurisdiction": "India & State of Karnataka",
        "year": 1908,
        "version_or_amendment_note": "Covers civil partition suits, temporary injunctions against alienation, and RTC/Mutation challenges under KLR Act Sec 136.",
        "official_reference_url": "https://www.indiacode.nic.in/",
        "provenance_and_license": "Official Central & Karnataka State Legislation — Curated SAKSHAM summary",
        "is_authoritative": True,
    },
    {
        "source_code": "LSA_ACT_1987",
        "title": "The Legal Services Authorities Act, 1987 (Section 12(c))",
        "source_type": "LEGAL_AID_CHARTER",
        "authority_tier": "OFFICIAL_INSTITUTIONAL",
        "jurisdiction": "India & Karnataka State Legal Services Authority (KSLSA)",
        "year": 1987,
        "version_or_amendment_note": "Statutory legal aid entitlement for women and children across NALSA, KSLSA, DLSAs, and TLSCs.",
        "official_reference_url": "https://nalsa.gov.in/",
        "provenance_and_license": "Official Central Legislation & NALSA/KSLSA Charter — Curated SAKSHAM summary",
        "is_authoritative": True,
    },
]


CURATED_LEGAL_PROVISIONS = [
    {
        "source_code": "HSA_1956",
        "domain_category": "inheritance_succession",
        "section_or_citation": "Hindu Succession Act, 1956 — Section 6 & Vineeta Sharma (2020) 9 SCC 1",
        "heading": "Equal Coparcenary Rights of Daughters by Birth (Married or Unmarried)",
        "plain_language_explanation": (
            "Under the Hindu Succession Act (as amended in 2005), a daughter is a coparcener by birth in joint Hindu "
            "family (ancestral/coparcenary) property in the exact same way as a son. Getting married does NOT end or "
            "reduce a daughter's right in her parental family's property. In Vineeta Sharma v. Rakesh Sharma (2020), "
            "the Supreme Court confirmed that this equal right comes by birth, even if the father passed away before "
            "9 September 2005, unless a legally recognised partition (registered deed or final court decree) was "
            "already completed before 20 December 2004."
        ),
        "legal_text_or_principle": (
            "Section 6(1) HSA 1956: On and from the commencement of the Hindu Succession (Amendment) Act, 2005, in a "
            "Joint Hindu family governed by the Mitakshara law, the daughter of a coparcener shall by birth become a "
            "coparcener in her own right in the same manner as the son. Proviso to Sec 6(1) & Sec 6(5): Saves only "
            "partitions/alienations effected before 20-12-2004 by registered deed of partition or decree of a court. "
            "Ratio in Vineeta Sharma (2020) 9 SCC 1: Father need not have been alive on 09-09-2005."
        ),
        "personal_law_applicability": "Applies to Hindus, Buddhists, Jains, and Sikhs governed by Mitakshara law.",
        "karnataka_implementation_note": (
            "Central Section 6 (2005 Amendment) overrides the earlier Karnataka Amendment (Section 6A of 1994) which "
            "had excluded daughters married prior to 30-07-1994. Today in Karnataka, marital status or date of marriage "
            "does not bar a Hindu daughter's coparcenary claim unless a pre-20.12.2004 registered partition/decree exists."
        ),
        "practical_next_steps_json": [
            "Obtain the Death Certificate of the deceased parent and a Family Tree (Genealogical Tree / Vamshavruksha) from the Nadakacheri / Revenue authority.",
            "Collect property records: Sale Deed/Partition Deed, recent RTC (Pahani) for agricultural land or Khata extract for urban property, and an Encumbrance Certificate (EC).",
            "Check whether any registered partition deed, registered release deed, or court decree was executed before 20 December 2004.",
            "Consult a verified property advocate or District Legal Services Authority before signing any 'release' or 'consent' papers."
        ],
        "faqs_json": [
            {
                "q": "My brothers say I cannot claim a share because my marriage expenses and dowry/gifts were paid. Is that legally valid?",
                "a": "No. Marriage expenses or wedding gifts do not extinguish a daughter's statutory coparcenary or intestate inheritance share under the Hindu Succession Act."
            },
            {
                "q": "Does my marital status change my share?",
                "a": "No. Both married and unmarried daughters hold equal statutory rights with sons under Section 6 and Section 8 of the Hindu Succession Act."
            }
        ],
        "caution_note": "Exact share depends on whether property is ancestral coparcenary or self-acquired, whether a valid Will exists, and the complete list of surviving Class I heirs.",
    },
    {
        "source_code": "HSA_1956",
        "domain_category": "ancestral_self_acquired",
        "section_or_citation": "Hindu Succession Act, 1956 — Sections 8, 14, 15 & Schedule (Class I Heirs)",
        "heading": "Intestate Succession to Self-Acquired Property & Woman's Absolute Ownership",
        "plain_language_explanation": (
            "If a Hindu father dies without leaving a valid Will (intestate), his self-acquired property (property he "
            "bought or earned himself) is divided equally among all Class I legal heirs—which includes his widow, all "
            "daughters (married or unmarried), all sons, and his mother. Furthermore, under Section 14(1), any property "
            "lawfully acquired or inherited by a Hindu woman is held by her as its absolute owner, not as a limited caretaker."
        ),
        "legal_text_or_principle": (
            "Section 8 HSA 1956: Property of a male Hindu dying intestate devolves firstly upon heirs specified in Class I "
            "of the Schedule (Son, Daughter, Widow, Mother, and specified predeceased heirs' branches) simultaneously in "
            "equal shares per Section 9 & 10. Section 14(1): Any property possessed by a female Hindu shall be held by her "
            "as full owner thereof and not as a limited owner. Section 15 & Arunachala Gounder v. Ponnusamy (2022) 11 SCC 520 "
            "govern succession to a female Hindu's property."
        ),
        "personal_law_applicability": "Applies to Hindus, Buddhists, Jains, and Sikhs.",
        "karnataka_implementation_note": (
            "In Karnataka, changing the Khata (BBMP/Municipal) or Mutation/RTC (Bhoomi portal) into only the brothers' "
            "names is purely a fiscal revenue entry and does NOT destroy a co-heir's legal title. However, prompt legal "
            "objection prevents third-party sales."
        ),
        "practical_next_steps_json": [
            "Verify how the property was originally acquired (Sale Deed, Grant Certificate, or inherited family land).",
            "Verify whether the deceased executed any Will.",
            "Apply for certified copies of the Sale Deed and Encumbrance Certificate (Form 15/16) on Kaveri Online Services (Karnataka)."
        ],
        "faqs_json": [
            {
                "q": "Can a father bequeath his self-acquired property by a valid Will?",
                "a": "Yes. Unlike undivided coparcenary shares of other coparceners, a person may dispose of their own self-acquired property (and their own undivided share) via a legally valid, properly attested Will."
            }
        ],
        "caution_note": "If a valid Will exists for self-acquired property, testamentary succession applies instead of Section 8 intestate rules.",
    },
    {
        "source_code": "ISA_1925",
        "domain_category": "inheritance_succession",
        "section_or_citation": "Indian Succession Act, 1925 — Sections 32, 33, 36 & 37; Muslim Personal Law (Shariat) Act, 1937",
        "heading": "Non-Uniform Personal Laws: Christian, Inter-Faith & Muslim Succession Frameworks",
        "plain_language_explanation": (
            "Inheritance laws in India depend on the deceased person's religion and how their marriage was registered. "
            "Under the Indian Succession Act, 1925 (applicable to Christians and persons married under the Special Marriage Act), "
            "if a person dies without a Will leaving a widow and lineal descendants (children), the widow generally takes one-third "
            "and the remaining two-thirds are divided equally among sons and daughters without gender discrimination. "
            "Under Muslim Personal Law (Shariat Act, 1937), widows, mothers, and daughters are protected Quranic sharers/residuaries "
            "whose shares cannot be stripped away—and a Muslim generally cannot Will away more than one-third of the net estate "
            "without the heirs' post-death consent."
        ),
        "legal_text_or_principle": (
            "ISA 1925 Sec 33(a) & Sec 37: Widow takes 1/3rd where lineal descendants survive (1/2 if kindred only; whole if none), "
            "and children (male and female alike) take equally among themselves. Shariat Application Act, 1937 Sec 2: Applies "
            "Muslim Personal Law (Sunni Hanafi / Shia Ithna Ashari rules) where widow takes 1/8th (with children) or 1/4th "
            "(without children), and daughters take fixed Quranic share (1/2 sole, 2/3rd two or more) or residuary ratio with sons."
        ),
        "personal_law_applicability": "Indian Succession Act (Christians, Parsis under Part V Ch III, Special Marriage Act marriages); Shariat Act (Muslims).",
        "karnataka_implementation_note": "Succession Certificates for movable debts/securities across personal laws are petitioned under Part X of the Indian Succession Act, 1925 before the competent Karnataka Civil Judge.",
        "practical_next_steps_json": [
            "Confirm the personal law governing the deceased and whether marriage was registered under the Special Marriage Act, 1954.",
            "List all surviving family members (spouse, parents, sons, daughters) accurately before calculating any fraction."
        ],
        "faqs_json": [
            {
                "q": "Why doesn't SAKSHAM calculate an automatic percentage immediately?",
                "a": "Because in Indian law, exact shares depend on the applicable personal law (Hindu, Muslim Sunni/Shia, Christian, Parsi, Special Marriage Act), nature of property, debt liabilities, and every surviving heir."
            }
        ],
        "caution_note": "Never apply Hindu Succession Act rules to Muslim, Christian, or Parsi estates; personal law verification is mandatory.",
    },
    {
        "source_code": "REG_ACT_1908",
        "domain_category": "joint_ownership_partition",
        "section_or_citation": "Registration Act, 1908 — Sections 17(1)(b) & 49; Partition Act, 1893",
        "heading": "Joint Ownership, Right to Partition & Invalidity of Unregistered Relinquishment",
        "plain_language_explanation": (
            "Every co-owner or coparcener has the legal right to demand partition (separation of her share) of jointly "
            "owned property. Importantly, a woman's right in immovable property worth ₹100 or more CANNOT be given up "
            "through an oral promise, plain-paper signature, or unregistered family affidavit. Under Section 17 of the "
            "Registration Act, any Release Deed or Relinquishment Deed giving up rights in immovable property must be "
            "formally stamped and registered at the Sub-Registrar's office—and even a registered deed obtained by fraud, "
            "coercion, or misrepresentation can be challenged in Civil Court within the limitation period."
        ),
        "legal_text_or_principle": (
            "Registration Act, 1908 Sec 17(1)(b): Non-testamentary instruments which purport or operate to create, declare, "
            "assign, limit or extinguish any right, title or interest of value >= Rs. 100 in immovable property require "
            "compulsory registration; under Sec 49, an unregistered relinquishment deed is inadmissible to divest title "
            "(subject to narrow family-arrangement exceptions recognized by precedent such as Kale v. Deputy Director of Consolidation)."
        ),
        "personal_law_applicability": "Secular procedural and property transfer law applicable across India.",
        "karnataka_implementation_note": (
            "In Karnataka, registered Release Deeds and Partition Deeds are recorded at the jurisdictional Sub-Registrar Office "
            "and appear on Kaveri Online Encumbrance Certificates (EC). Never sign blank stamp papers or visit a Sub-Registrar "
            "without reading a translated copy of the deed."
        ),
        "practical_next_steps_json": [
            "Check the Encumbrance Certificate (EC) to see if any Partition Deed, Gift Deed, or Release Deed has been registered.",
            "If you were pressured into signing any document without understanding its contents, obtain a certified copy immediately and seek legal review.",
            "Send a formal Legal Notice demanding amicable partition before filing a Suit for Partition and Separate Possession."
        ],
        "faqs_json": [
            {
                "q": "I signed an unregistered stamp paper at home saying I don't want a share. Did I lose my right?",
                "a": "An unregistered relinquishment document generally cannot legally extinguish your title to immovable property under Sections 17 and 49 of the Registration Act, 1908—consult a lawyer promptly."
            }
        ],
        "caution_note": "Limitation periods apply for challenging registered deeds (typically 3 years from date of knowledge under the Limitation Act, 1963).",
    },
    {
        "source_code": "ISA_1925",
        "domain_category": "wills_testamentary",
        "section_or_citation": "Indian Succession Act, 1925 — Sections 59, 61 & 63; HSA Section 30",
        "heading": "Validity of Wills, Mandatory Attestation & Suspicious Circumstances",
        "plain_language_explanation": (
            "When family members suddenly produce a Will claiming that daughters or the widow were excluded, the law "
            "does not automatically accept the Will at face value. Under Section 63 of the Indian Succession Act, an "
            "unprivileged Will must be signed by the person making it (who must be of sound mind and free from coercion "
            "under Sections 59 & 61) and attested by at least two witnesses. Even if a Will is registered, registration "
            "alone does not prove it is genuine—the person relying on the Will must prove its valid execution in court "
            "and dispel any suspicious circumstances."
        ),
        "legal_text_or_principle": (
            "ISA 1925 Sec 63(c): Will shall be attested by two or more witnesses, each of whom has seen the testator sign "
            "or affix his mark. Sec 61: A Will obtained by fraud, coercion, or importunity taking away free agency is void. "
            "Bharatiya Sakshya Adhiniyam, 2023 Sec 67 (formerly Indian Evidence Act Sec 68) & H. Venkatachala Iyengar v. "
            "B.N. Thimmajamma (AIR 1959 SC 443): Propounder bears burden to prove execution and remove suspicious circumstances."
        ),
        "personal_law_applicability": "Applies to Hindus, Christians, Sikhs, Jains, Buddhists, and Parsis (Muslim testamentary law follows distinct Shariat rules including the 1/3rd bequeathable limit).",
        "karnataka_implementation_note": "Probate is not mandatory inside Karnataka for Hindu Wills (unlike Presidency towns Mumbai/Chennai/Kolkata under Sec 57/213 ISA), yet whenever a Will is disputed in a partition or title suit, strict proof through an attesting witness is mandatory.",
        "practical_next_steps_json": [
            "Ask for a complete copy of the alleged Will to check signature, date, property schedule, and names of the two attesting witnesses.",
            "Note the deceased's medical condition and hospitalisation records around the date the Will was allegedly signed.",
            "File an objection before revenue/municipal mutation authorities so mutation is paused pending civil adjudication if the Will is disputed."
        ],
        "faqs_json": [
            {
                "q": "Is an unregistered Will automatically invalid, or a registered Will unquestionable?",
                "a": "Neither. Registration of a Will is optional under Section 18 of the Registration Act. An unregistered Will can be valid if duly proved, and a registered Will can still be invalidated if coercion, forgery, lack of mental capacity, or suspicious circumstances are proved."
            }
        ],
        "caution_note": "Challenging or proving a Will requires factual evidence regarding execution, witnesses, and testamentary capacity.",
    },
    {
        "source_code": "BNSS_MAINTENANCE_2023",
        "domain_category": "marriage_divorce_maintenance",
        "section_or_citation": "Section 144 BNSS, 2023 (formerly Sec 125 CrPC); HMA Sec 24/25; Rajnesh v. Neha (2021) 2 SCC 324",
        "heading": "Right to Maintenance, Interim Financial Support & Mandatory Asset Disclosure",
        "plain_language_explanation": (
            "A wife (and minor or dependent children, as well as elderly parents) unable to maintain herself is entitled "
            "to claim monthly financial maintenance from a husband having sufficient means who neglects or refuses to "
            "maintain her. Section 144 of the Bharatiya Nagarik Suraksha Sanhita, 2023 (earlier Section 125 CrPC) is a "
            "secular, fast-track remedy available to women of all religions, even without filing for divorce. Under the "
            "Supreme Court's binding directions in Rajnesh v. Neha (2021), both spouses must file a sworn Affidavit of "
            "Assets, Income, and Liabilities so hidden income can be scrutinized by the Family Court."
        ),
        "legal_text_or_principle": (
            "Section 144 BNSS 2023 (ex-Sec 125 CrPC): Magistrate/Family Court may order monthly allowance for maintenance "
            "of wife (including divorced wife who has not remarried) and children, plus interim maintenance during pendency "
            "(proviso targeting 60-day disposal from service of notice). Rajnesh v. Neha (2021) 2 SCC 324: Maintenance runs "
            "from the date of application; mandatory Enclosure-I Affidavit of Disclosure of Assets and Liabilities."
        ),
        "personal_law_applicability": "Section 144 BNSS and PWDVA Section 20 are secular (all religions); supplemental remedies exist under HMA Sec 24/25, HAMA Sec 18, SMA Sec 36/37, Indian Divorce Act Sec 36/37, and Muslim Women (Protection of Rights on Divorce) Act, 1986 / Danial Latifi.",
        "karnataka_implementation_note": "In Bengaluru and district headquarters across Karnataka, Family Courts handle maintenance petitions; in taluks without a Family Court, the Jurisdictional Judicial Magistrate First Class (JMFC) hears Section 144 BNSS petitions.",
        "practical_next_steps_json": [
            "Compile monthly household, rent, medical, and children's school expense receipts.",
            "Gather any available proof of spouse's income/lifestyle (employer details, business GST/shop details, property holdings, vehicle numbers, bank details).",
            "Request interim maintenance alongside the main petition so financial support begins from the date of filing."
        ],
        "faqs_json": [
            {
                "q": "If I earn a small salary that is not enough to sustain my living expenses and children, am I completely barred from maintenance?",
                "a": "No. The Supreme Court has clarified (e.g., Shailja v. Khobbanna; Rajnesh v. Neha) that earning a modest income does not automatically bar maintenance if it is insufficient to maintain a standard of living consistent with the matrimonial home."
            }
        ],
        "caution_note": "Quantum of maintenance is discretionary and assessed case-by-case based on both parties' incomes, dependents, liabilities, and living expenses.",
    },
    {
        "source_code": "SC_STRIDHAN_PRECEDENTS",
        "domain_category": "stridhan_property",
        "section_or_citation": "Section 14 HSA; PWDVA Sec 19(8); Pratibha Rani (1985) 2 SCC 370 & Maya Gopinathan (2024 INSC 343)",
        "heading": "Stridhan: Woman's Exclusive Ownership of Gold, Gifts & Assets",
        "plain_language_explanation": (
            "All gifts, jewellery, cash, household items, or property gifted to a woman before marriage, at the time of "
            "marriage, during childbirth, or during marriage—whether given by her parents, relatives, friends, or in-laws—"
            "constitute her Stridhan (or exclusive personal property). Even if she entrusted her jewellery to her husband "
            "or in-laws for safekeeping in a bank locker, they hold it strictly as trustees and have zero ownership right "
            "over it. If they refuse to return it, she can seek a court order for return of Stridhan under Section 19(8) "
            "of the Domestic Violence Act and pursue criminal/civil recovery."
        ),
        "legal_text_or_principle": (
            "Pratibha Rani v. Suraj Kumar (1985) 2 SCC 370 & Maya Gopinathan v. Anoop S.B. (2024 INSC 343): A woman has "
            "absolute title and control over her Stridhan; marriage creates no joint partnership in Stridhan; husband has "
            "no right to alienate or pledge it even in financial distress without returning/compensating its value. "
            "PWDVA 2005 Sec 19(8): Magistrate may direct respondent to return possession of woman's Stridhan or valuable security."
        ),
        "personal_law_applicability": "Concept originates in Hindu law (Sec 14 HSA), while PWDVA Section 19(8) and criminal breach of trust (Sec 316 BNS / ex-Sec 406 IPC) protect women of all faiths.",
        "karnataka_implementation_note": "Keep purchase bills, wedding photographs showing jewellery worn, bank transfer entries, and gift lists signed or acknowledged by families as corroborative evidence.",
        "practical_next_steps_json": [
            "Prepare an itemised inventory of jewellery, gifts, cash transfers, and bank locker details with approximate dates and weights.",
            "Collect jewellery purchase invoices from your parental family, wedding photos/videos, and NEFT/UPI records.",
            "Issue a written demand or apply under Section 12 read with Section 19(8) of the Domestic Violence Act for return of Stridhan."
        ],
        "faqs_json": [
            {
                "q": "What if we do not have every original gold purchase receipt?",
                "a": "While receipts are strong proof, courts also evaluate wedding photographs, family witness testimony, bank withdrawals prior to marriage, and custom/circumstantial evidence (Maya Gopinathan, 2024)."
            }
        ],
        "caution_note": "Distinguish personal gifts made to the bride (Stridhan) from gifts specifically proved to have been given solely for the groom's personal use.",
    },
    {
        "source_code": "PWDVA_2005",
        "domain_category": "matrimonial_residence",
        "section_or_citation": "Protection of Women from Domestic Violence Act, 2005 — Sections 2(s), 17 & 19; Satish Chander Ahuja (2021) 1 SCC 414",
        "heading": "Right to Reside in the Shared Household & Protection Against Unlawful Eviction",
        "plain_language_explanation": (
            "Under Section 17 of the Protection of Women from Domestic Violence Act, 2005, every woman in a domestic "
            "relationship has the legal right to reside in the 'shared household'—regardless of whether she owns the house, "
            "rents it, or holds any title in it. She cannot be thrown out of the shared household except through a lawful "
            "court procedure. In Satish Chander Ahuja v. Sneha Ahuja (2021), the Supreme Court confirmed that a home owned "
            "by in-laws where the woman lived in a domestic relationship with some permanency can also qualify as a shared "
            "household. Courts can also order the respondent to secure alternate accommodation or pay rent under Section 19(1)(f)."
        ),
        "legal_text_or_principle": (
            "PWDVA 2005 Sec 17(1): Notwithstanding anything contained in any other law for the time being in force, every "
            "woman in a domestic relationship shall have the right to reside in the shared household, whether or not she "
            "has any right, title or beneficial interest in the same. Sec 17(2): Aggrieved person shall not be evicted or "
            "excluded save in accordance with procedure established by law. Overrules narrow view in S.R. Batra v. Taruna Batra "
            "per Satish Chander Ahuja v. Sneha Ahuja (2021) 1 SCC 414 & Prabha Tyagi v. Kamlesh Devi (2022) 8 SCC 90."
        ),
        "personal_law_applicability": "Secular statutory right applicable to women of all religions across India.",
        "karnataka_implementation_note": (
            "In Karnataka, women facing immediate threat of forced eviction or domestic violence can approach a Protection "
            "Officer (Department of Women and Child Development / Santwana Kendras / Sakhi One Stop Centres in every district), "
            "call Emergency 112 / Women Helpline 181, or file an urgent Section 12/19/23 application before the JMFC Court."
        ),
        "practical_next_steps_json": [
            "Keep proof showing you reside at the address (Aadhaar/Voter ID/Bank passbook address, courier receipts, utility bills, school records).",
            "If threatened with lock-out or violence, contact Karnataka Sakhi One Stop Centre / Helpline 181 or the District Protection Officer for a Domestic Incident Report (DIR).",
            "Seek an interim Residence Order under Section 19 read with Section 23 of the PWDVA, 2005."
        ],
        "faqs_json": [
            {
                "q": "The house is registered only in my husband's or father-in-law's name. Can they lock me out tonight?",
                "a": "No. Section 17 protects your right not to be evicted without due process of law, even when you hold no ownership title in the shared household."
            }
        ],
        "caution_note": "Right of residence under Section 17 protects occupation/alternate accommodation against arbitrary eviction; it does not by itself transfer ownership title of the property.",
    },
    {
        "source_code": "SC_NOMINATION_PRECEDENTS",
        "domain_category": "financial_assets_nominations",
        "section_or_citation": "Insurance Act Sec 39; Banking Regulation Act Sec 45ZA; Sarbati Devi (1984) 1 SCC 424 & Shakti Yezdani (2024) 4 SCC 642",
        "heading": "Bank Deposits, Insurance, Shares & Why a Nominee Does Not Displace Legal Heirs",
        "plain_language_explanation": (
            "Many widows and daughters are told they have no right to a deceased family member's bank fixed deposits, "
            "mutual funds, shares, or life insurance payout because a brother or another relative was named as the 'nominee'. "
            "As a settled principle of Indian law affirmed repeatedly by the Supreme Court (Sarbati Devi, 1984; Shakti Yezdani, "
            "2024), nomination is generally just a convenient mechanism allowing the bank or company to release funds safely—"
            "the nominee holds the money as a trustee/custodian for all lawful heirs under succession law (except specific "
            "statutory 'beneficial nominee' categories under the 2015 Insurance Act amendment, which itself covers immediate "
            "family heirs like spouse, parents, and children)."
        ),
        "legal_text_or_principle": (
            "Sarbati Devi v. Usha Devi (1984) 1 SCC 424; Vishin N. Khanchandani v. Vidya Lachmandas Khanchandani (2000) 6 SCC 724; "
            "Shakti Yezdani v. Jayanand Jayant Salgaonkar (2024) 4 SCC 642: Nomination under Banking Regulation Act Sec 45ZA, "
            "Companies Act Sec 72 / Depositories Act does not create a 'third mode of succession' overriding intestate or "
            "testamentary succession. Note: Insurance Act Sec 39(7) (as amended in 2015) creates 'beneficial nominee' status "
            "specifically where parents, spouse, or children are nominated; EPF Scheme Para 61 restricts nomination to 'family' members."
        ),
        "personal_law_applicability": "Applies across India; distribution among legal heirs follows the deceased's applicable succession law or valid Will.",
        "karnataka_implementation_note": "Where there is no nominee or where a nominee threatens to misappropriate funds, legal heirs can notify the bank branch in writing with the Death Certificate & Family Tree and apply to the Karnataka Civil Court for a Succession Certificate (ISA Part X) or interim injunction.",
        "practical_next_steps_json": [
            "List all known bank accounts, FDs, LIC/insurance policies, EPF/PPF accounts, demat accounts, and employer terminal benefits.",
            "Submit a written representation with the Death Certificate and Legal Heir / Family Tree certificate to the financial institution.",
            "Verify whether the policy falls under Insurance Act Section 39(7) beneficial nomination or EPF family-nomination rules."
        ],
        "faqs_json": [
            {
                "q": "My husband's bank account has his brother as nominee from before our marriage. Does his brother get to keep all the money?",
                "a": "No. For bank deposits under Section 45ZA, a nominee receives payment only as a trustee on behalf of the legal heirs; as widow (a primary legal heir), you can claim your lawful succession share."
            }
        ],
        "caution_note": "Check asset-specific rules (especially post-2015 Life Insurance beneficial nominees and EPF/Pension statutory family definitions).",
    },
    {
        "source_code": "CPC_REMEDIES_1908",
        "domain_category": "property_disputes_remedies",
        "section_or_citation": "CPC, 1908 — Order XXXIX Rules 1 & 2; Karnataka Land Revenue Act, 1964 — Sections 128, 129 & 136",
        "heading": "Preventing Secret Property Sales, Challenging Wrongful Karnataka Mutations & Civil Suits",
        "plain_language_explanation": (
            "If co-heirs or relatives are attempting to sell, mortgage, or transfer disputed property behind your back, "
            "the primary legal remedy is to file a Civil Suit (such as a Suit for Partition and Separate Possession or "
            "Declaration of Title) along with an urgent application under Order 39 Rules 1 & 2 of the Code of Civil "
            "Procedure seeking a Temporary Injunction restraining them from creating third-party rights. In Karnataka, "
            "if agricultural land mutation (MR/RTC) was changed by omitting female heirs from the genealogical tree, "
            "you can also file a revenue appeal before the Assistant Commissioner under Section 136(2) of the Karnataka "
            "Land Revenue Act, 1964 alongside establishing title in Civil Court."
        ),
        "legal_text_or_principle": (
            "Order XXXIX Rules 1 & 2 CPC 1908: Court may grant temporary injunction restraining alienation, waste, or "
            "dispossession upon showing prima facie case, balance of convenience, and irreparable injury. Transfer of "
            "Property Act, 1882 Sec 52 (Lis Pendens): Pendente lite transfers remain subject to court decree. Karnataka "
            "Land Revenue Act, 1964 Sec 128-129 & Sec 136(2)/(3): Revenue mutation proceedings and appellate/revisional remedies."
        ),
        "personal_law_applicability": "Secular civil and Karnataka state revenue remedies applicable to all property claimants.",
        "karnataka_implementation_note": (
            "Key Karnataka portals for gathering documentary proof before meeting a lawyer: Bhoomi (landrecords.karnataka.gov.in) "
            "for RTC/Pahani & Mutation Register extracts; Kaveri Online Services (kaveri.karnataka.gov.in) for Encumbrance "
            "Certificates (EC) & certified deeds; e-Aasthi / BBMP e-Khata for urban municipal records."
        ),
        "practical_next_steps_json": [
            "Download recent RTC / Mutation extract (Bhoomi) or Khata & Encumbrance Certificate (Kaveri Online) to see current status.",
            "Have an advocate send a formal Legal Notice asserting your share and warning against alienation.",
            "If an unauthorized sale is imminent, approach a lawyer or DLSA immediately to file a Partition/Declaration Suit with an Order 39 Rule 1 & 2 Temporary Injunction application."
        ],
        "faqs_json": [
            {
                "q": "Is sending a newspaper public notice enough to stop a sale?",
                "a": "No. While a public notice cautions buyers, only a Court Temporary Injunction (Order 39 CPC) and pending civil suit (Section 52 Transfer of Property Act — lis pendens) provide binding legal restraint."
            }
        ],
        "caution_note": "Revenue courts (Tahsildar / Assistant Commissioner) decide fiscal mutation entries; substantive questions of inheritance share and title are decided only by Civil Courts.",
    },
    {
        "source_code": "LSA_ACT_1987",
        "domain_category": "free_legal_aid",
        "section_or_citation": "Legal Services Authorities Act, 1987 — Sections 12(c) & 13",
        "heading": "Women's Statutory Eligibility for Free Legal Aid (NALSA, KSLSA & DLSAs)",
        "plain_language_explanation": (
            "Under Section 12(c) of the Legal Services Authorities Act, 1987, every woman or child in India is eligible "
            "to apply for free legal services—regardless of her income level. Legal services can include legal consultation, "
            "drafting notices/petitions, assignment of a panel advocate, and assistance with court fees and certified copies "
            "in court proceedings. Under Section 13, the concerned Legal Services Authority (KSLSA, District Legal Services "
            "Authority, or Taluk Legal Services Committee) reviews the application to confirm that there is a genuine "
            "prima facie case to prosecute or defend before assigning representation."
        ),
        "legal_text_or_principle": (
            "Section 12(c) LSA Act, 1987: Every person who has to file or defend a case shall be entitled to legal services "
            "under this Act if that person is a woman or a child. Section 13(1): Persons meeting Sec 12 criteria receive "
            "legal services provided the concerned Authority is satisfied that such person has a prima facie case to "
            "prosecute or to defend."
        ),
        "personal_law_applicability": "Applies uniformly to all women in India regardless of religion, marital status, or annual income.",
        "karnataka_implementation_note": (
            "In Karnataka, applications can be submitted online via the NALSA Legal Services Management System portal, "
            "by calling the NALSA National Legal Aid Helpline 15100, or in person at the Front Office of Karnataka State "
            "Legal Services Authority (Nyaya Degula, H. Siddaiah Road, Bengaluru), any District Legal Services Authority "
            "(inside the District Court Complex), or any Taluk Legal Services Committee."
        ),
        "practical_next_steps_json": [
            "Prepare a concise summary of your situation (you can download or copy your SAKSHAM Case Summary).",
            "Carry basic identity proof and copies of any property, marriage, or court documents you possess (Aadhaar is NOT mandatory if you have alternative valid ID).",
            "Visit your nearest District Legal Services Authority (DLSA) / Taluk Legal Services Committee (TLSC) Front Office, apply on nalsa.gov.in, or dial 15100."
        ],
        "faqs_json": [
            {
                "q": "Does submitting an application automatically guarantee a lawyer will file a case immediately?",
                "a": "Eligibility under Section 12(c) entitles every woman to apply without an income cap, and the Legal Services Authority evaluates prima facie merit and procedural requirements under Section 13 before assigning a panel lawyer or pre-litigation mediation."
            }
        ],
        "caution_note": "Submitting a legal-aid application initiates scrutiny and assignment by the statutory authority; SAKSHAM facilitates preparation and referral but is not a government authority and cannot guarantee panel assignment.",
    },
]


LEGAL_AID_INSTITUTIONS = [
    {
        "id": "nalsa-national",
        "level": "NATIONAL",
        "name": "National Legal Services Authority (NALSA)",
        "jurisdiction": "All-India Statutory Apex Body",
        "address": "Jaisalmer House, 26 Mansingh Road, New Delhi - 110011",
        "helpline": "15100 (Toll-Free National Legal Aid Helpline)",
        "website": "https://nalsa.gov.in/",
        "portal_url": "https://nalsa.gov.in/lsms/",
        "services": [
            "Online Legal Aid Application Portal (LSMS)",
            "Toll-free legal advice & referral on 15100",
            "Lok Adalat & Pre-Litigation Conciliation Schemes",
        ],
        "verified_official": True,
    },
    {
        "id": "kslsa-karnataka",
        "level": "STATE",
        "name": "Karnataka State Legal Services Authority (KSLSA)",
        "jurisdiction": "State of Karnataka (including High Court Legal Services Committee — Bengaluru, Dharwad & Kalaburagi Benches)",
        "address": "Nyaya Degula, 1st Floor, H. Siddaiah Road, Bengaluru - 560027, Karnataka",
        "helpline": "15100 / 1800-425-90900 (KSLSA Toll-Free) / 080-22111714",
        "website": "https://kslsa.kar.nic.in/",
        "portal_url": "https://nalsa.gov.in/lsms/",
        "services": [
            "Statewide coordination of free legal representation under Section 12(c) LSA Act",
            "High Court Legal Services Committee (Bengaluru Principal Bench, Dharwad Bench, Kalaburagi Bench)",
            "Mediation & Pre-Institution Settlement Clinics",
        ],
        "verified_official": True,
    },
    {
        "id": "dlsa-bengaluru-urban",
        "level": "DISTRICT",
        "name": "District Legal Services Authority (DLSA), Bengaluru Urban",
        "jurisdiction": "Bengaluru Urban District",
        "address": "City Civil Court Complex, Cauvery Bhavan Road (Kempegowda Road), Bengaluru - 560009",
        "helpline": "15100 / Front Office at City Civil Court Complex",
        "website": "https://kslsa.kar.nic.in/",
        "portal_url": "https://nalsa.gov.in/lsms/",
        "services": ["Panel Advocate Assignment", "Family & Property Pre-Litigation Counselling", "Domestic Violence Legal Aid Clinic"],
        "verified_official": True,
    },
    {
        "id": "dlsa-mysuru",
        "level": "DISTRICT",
        "name": "District Legal Services Authority (DLSA), Mysuru",
        "jurisdiction": "Mysuru District & Taluk Legal Services Committees",
        "address": "ADR Centre / District Court Complex, Chamarajapuram, Mysuru - 570005",
        "helpline": "15100",
        "website": "https://kslsa.kar.nic.in/",
        "portal_url": "https://nalsa.gov.in/lsms/",
        "services": ["Panel Advocate Assignment", "ADR & Mediation Referral", "Taluk Legal Aid Clinic Referrals"],
        "verified_official": True,
    },
    {
        "id": "dlsa-dharwad",
        "level": "DISTRICT",
        "name": "District Legal Services Authority (DLSA), Dharwad",
        "jurisdiction": "Dharwad & Hubballi Jurisdiction",
        "address": "District Court Complex, P.B. Road, Dharwad, Karnataka",
        "helpline": "15100",
        "website": "https://kslsa.kar.nic.in/",
        "portal_url": "https://nalsa.gov.in/lsms/",
        "services": ["Civil & Partition Suit Legal Aid", "Maintenance & Family Court Assistance", "Lok Adalat Settlement"],
        "verified_official": True,
    },
    {
        "id": "dlsa-dakshina-kannada",
        "level": "DISTRICT",
        "name": "District Legal Services Authority (DLSA), Dakshina Kannada (Mangaluru)",
        "jurisdiction": "Dakshina Kannada District",
        "address": "District Court Complex, Kodialbail, Mangaluru - 575003, Karnataka",
        "helpline": "15100",
        "website": "https://kslsa.kar.nic.in/",
        "portal_url": "https://nalsa.gov.in/lsms/",
        "services": ["Free Legal Services Front Office", "Women's Property & Matrimonial Clinics"],
        "verified_official": True,
    },
    {
        "id": "dlsa-kalaburagi",
        "level": "DISTRICT",
        "name": "District Legal Services Authority (DLSA), Kalaburagi",
        "jurisdiction": "Kalaburagi District",
        "address": "District Court Complex, Kalaburagi, Karnataka",
        "helpline": "15100",
        "website": "https://kslsa.kar.nic.in/",
        "portal_url": "https://nalsa.gov.in/lsms/",
        "services": ["Panel Advocate Assignment", "Revenue & Partition Pre-Litigation Advice"],
        "verified_official": True,
    },
    {
        "id": "tlsc-karnataka-network",
        "level": "TALUK",
        "name": "Taluk Legal Services Committees (TLSCs — Across All Karnataka Taluks)",
        "jurisdiction": "Every Taluk Civil Judge / JMFC Court Complex in Karnataka",
        "address": "Located inside the Senior Civil Judge / Civil Judge & JMFC Court Premises of your Taluk",
        "helpline": "15100 (Routes directly to your district/taluk authority)",
        "website": "https://kslsa.kar.nic.in/",
        "portal_url": "https://nalsa.gov.in/lsms/",
        "services": [
            "Walk-in Front Office with Para-Legal Volunteers (PLVs) to help fill out the application",
            "Assistance for rural agricultural land (RTC/Partition) and local maintenance/DV petitions",
        ],
        "verified_official": True,
    },
    {
        "id": "sakhi-osc-karnataka",
        "level": "SUPPORT_CENTRE",
        "name": "Sakhi One Stop Centres & Women Helpline 181 (Dept. of Women & Child Development, Karnataka)",
        "jurisdiction": "All 31 Districts of Karnataka",
        "address": "Located at District Government Hospitals / District Headquarters across Karnataka",
        "helpline": "181 (24x7 Women Helpline) / 112 (Emergency)",
        "website": "https://dwcd.karnataka.gov.in/",
        "portal_url": "https://dwcd.karnataka.gov.in/",
        "services": [
            "Emergency shelter, medical assistance, Domestic Incident Report (DIR) via Protection Officers",
            "Coordination with DLSA for urgent PWDVA Residence & Protection Orders",
        ],
        "verified_official": True,
    },
]
