/**
 * Layperson-centred presentation helpers for the "Understand My Rights" page (/rights).
 *
 * IMPORTANT BOUNDARIES:
 * - Strictly organises and explains existing verified legal content returned by `/api/v1/knowledge/provisions`.
 * - Never alters backend API contracts, domain IDs, statutory citations, or legal qualifications/exceptions.
 * - Term explanations and everyday examples are reading aids grounded strictly in the existing SAKSHAM corpus,
 *   not exhaustive statutory definitions or case-specific legal advice.
 */

export interface PlainTermExplanation {
  id: string;
  term: string;
  simpleMeaning: string;
  whyItMatters: string;
}

export interface ConcernGroup {
  id: string;
  title: string;
  everydaySubtitle: string;
  sampleQuestions: string[];
  domains: string[];
}

export interface LaypersonTopicPresentation {
  /** Everyday question a layperson asks before knowing legal terminology */
  everydayQuestionHeading: string;
  /** Short, carefully qualified plain-English summary shown before deeper text */
  quickPlainSummary: string;
  /** Plain-English summary of what the law establishes before opening verbatim statutory notes */
  whatTheLawSaysPlain: string;
  /** Relatable everyday scenario grounded strictly in the provision's established scope & FAQs */
  everydayExample: string;
  /** IDs of technical legal terms from PLAIN_LEGAL_TERMS explained right inside this card */
  explainedTermIds: string[];
  /** Optional transparent scope note where personal-law exceptions require extra care */
  additionalScopeCaution?: string;
}

/**
 * Everyday labels for the 10 existing backend `domain_category` values so filter buttons
 * read like understandable topics rather than statute headings, while preserving exact IDs.
 */
export const FRIENDLY_DOMAIN_LABELS: Record<string, string> = {
  inheritance_succession: 'Inheriting Family Property',
  ancestral_self_acquired: 'Ancestral vs Self-Bought Property',
  joint_ownership_partition: 'Dividing Joint Property (Partition)',
  wills_testamentary: 'Wills & Checking If a Will Is Valid',
  marriage_divorce_maintenance: 'Marriage, Separation & Monthly Support',
  stridhan_property: 'Wedding Gold, Gifts & Stridhan',
  matrimonial_residence: 'Right to Live in Your Matrimonial Home',
  financial_assets_nominations: 'Bank Accounts, Insurance & Nominees',
  property_disputes_remedies: 'Stopping Unfair Sales & Land Record Disputes',
  free_legal_aid: 'Free Government Legal Aid (Helpline 15100)',
};

/**
 * Five user-centred concern groups mapping all 10 existing backend domains
 * around how ordinary women think about their real-life questions.
 */
export const USER_CONCERN_GROUPS: ConcernGroup[] = [
  {
    id: 'property_and_inheritance',
    title: '1. Property, Inheritance & Wills',
    everydaySubtitle:
      'When a parent, spouse, or family member passes away—understanding daughters’ and widows’ shares, family land, and Wills.',
    sampleQuestions: [
      'Do I have a right to my parents’ property even after marriage?',
      'What happens when someone dies without leaving a Will?',
      'What if a relative suddenly produces a Will?',
      'Do Hindu, Christian, Muslim, and inter-faith rules differ?',
    ],
    domains: ['inheritance_succession', 'ancestral_self_acquired', 'wills_testamentary'],
  },
  {
    id: 'marriage_home_and_support',
    title: '2. Marriage, Home & Financial Support',
    everydaySubtitle:
      'Monthly financial maintenance, staying safely in your matrimonial home, and claiming deceased family members’ bank or insurance money.',
    sampleQuestions: [
      'Can I claim monthly support for myself and my children?',
      'Can my husband or in-laws lock me out if the house is not in my name?',
      'Does a bank or insurance "nominee" get to keep all the money?',
    ],
    domains: ['marriage_divorce_maintenance', 'matrimonial_residence', 'financial_assets_nominations'],
  },
  {
    id: 'stridhan_and_belongings',
    title: '3. Stridhan, Jewellery & Personal Gifts',
    everydaySubtitle:
      'Your exclusive ownership over gold, jewellery, gifts, and belongings received before, during, or after marriage.',
    sampleQuestions: [
      'Who legally owns my wedding jewellery and gifts?',
      'What can I do if my husband or in-laws refuse to return my gold?',
    ],
    domains: ['stridhan_property'],
  },
  {
    id: 'ownership_partition_and_papers',
    title: '4. Joint Property, Partition & Signing Papers',
    everydaySubtitle:
      'Asking for your separate share of shared property and understanding why unregistered home papers generally cannot take away immovable property rights.',
    sampleQuestions: [
      'How do I ask for my separate share of joint family property?',
      'Did I lose my right if I signed an unregistered stamp paper at home?',
    ],
    domains: ['joint_ownership_partition'],
  },
  {
    id: 'remedies_and_free_legal_aid',
    title: '5. Legal Help, Stopping Sales & Free Legal Aid',
    everydaySubtitle:
      'Urgent court orders to stop secret property sales, challenging wrongful Karnataka land-record changes, and accessing free government Legal Aid.',
    sampleQuestions: [
      'How do I stop relatives from secretly selling disputed property?',
      'Am I eligible for a free lawyer under government Legal Aid?',
    ],
    domains: ['property_disputes_remedies', 'free_legal_aid'],
  },
];

/**
 * Clickable everyday example queries for users who aren't sure what legal words to search.
 */
export const SAMPLE_EVERYDAY_SEARCHES: string[] = [
  'Do married daughters have a right in ancestral property?',
  'Who owns my wedding gold kept in my in-laws locker?',
  'Can my husband or in-laws throw me out of the house?',
  'Does a bank nominee override legal heirs like widow or daughter?',
  'How can I apply for free legal aid in Karnataka?',
];

/**
 * Plain-English reading aids for legal terms appearing in the SAKSHAM guides.
 * Phrased for laypersons without stripping legal qualifications.
 */
export const PLAIN_LEGAL_TERMS: Record<string, PlainTermExplanation> = {
  succession: {
    id: 'succession',
    term: 'Succession',
    simpleMeaning: 'How a person’s property, money, and legal rights pass to family members after death.',
    whyItMatters: 'In India, succession rules depend on whether a valid Will exists and which personal law applies to the deceased.',
  },
  intestate: {
    id: 'intestate',
    term: 'Intestate (Intestate succession)',
    simpleMeaning: 'When someone passes away without leaving a legally valid Will.',
    whyItMatters: 'When there is no valid Will, the applicable inheritance statute decides which family members receive shares.',
  },
  coparcenary: {
    id: 'coparcenary',
    term: 'Coparcenary / Ancestral family property',
    simpleMeaning:
      'A shared family-property structure under Hindu Mitakshara law where sons and daughters acquire an equal right by birth.',
    whyItMatters:
      'Unlike property someone bought themselves, undivided coparcenary shares of other members cannot simply be given away as if owned by one person alone.',
  },
  self_acquired: {
    id: 'self_acquired',
    term: 'Self-acquired property',
    simpleMeaning:
      'Property a person bought from their own earnings or received as their own separate individual property.',
    whyItMatters:
      'During their lifetime or by a valid Will, an owner can choose how to dispose of self-acquired property; if they die without a Will, it goes to legal heirs.',
  },
  legal_heir: {
    id: 'legal_heir',
    term: 'Legal heir (and Class I heirs)',
    simpleMeaning:
      'A family member recognised by the applicable law as entitled to inherit when someone dies without a Will.',
    whyItMatters:
      'Under Hindu law, "Class I heirs" (such as widow, daughters, sons, and mother) inherit first and equally among main branches.',
  },
  partition: {
    id: 'partition',
    term: 'Partition',
    simpleMeaning: 'Dividing jointly owned or shared family property so each co-owner receives a separate, defined share.',
    whyItMatters: 'Partition can be done peacefully by a registered Partition Deed or through a Civil Court partition suit.',
  },
  relinquishment: {
    id: 'relinquishment',
    term: 'Release / Relinquishment Deed',
    simpleMeaning: 'A formal document in which one co-owner gives up her share in shared immovable property.',
    whyItMatters:
      'For property worth ₹100 or more, the Registration Act generally requires formal stamping and registration at the Sub-Registrar’s office.',
  },
  attestation_probate: {
    id: 'attestation_probate',
    term: 'Will, Attestation & Probate',
    simpleMeaning:
      'A Will records how someone wants their own property distributed after death. Attestation means at least two witnesses saw them sign and signed as witnesses. Probate is a court certificate confirming a Will.',
    whyItMatters:
      'Even a registered Will can be questioned if it lacks proper attestation, free consent, or mental fitness. In Karnataka, probate is not mandatory for Hindu Wills, but disputed Wills must still be proved in court.',
  },
  stridhan: {
    id: 'stridhan',
    term: 'Stridhan',
    simpleMeaning:
      'Gold, jewellery, cash, clothes, gifts, or property given to a woman before, at, or after marriage by parents, relatives, friends, or in-laws.',
    whyItMatters: 'The law recognises the woman as the sole owner of her Stridhan—even if others hold it for safekeeping.',
  },
  shared_household: {
    id: 'shared_household',
    term: 'Shared household',
    simpleMeaning:
      'The home where a woman lives (or has lived with some permanency) in a family or marriage relationship—whether rented, owned by her husband, or owned by in-laws.',
    whyItMatters:
      'Section 17 of the Domestic Violence Act protects her against being locked out or evicted without lawful court procedure.',
  },
  nominee: {
    id: 'nominee',
    term: 'Nominee',
    simpleMeaning:
      'A person named in a bank account, deposit, policy, or investment form to receive money from the institution after the holder dies.',
    whyItMatters:
      'In most financial assets (such as bank deposits and shares), a nominee receives funds only as a caretaker/trustee for lawful heirs—subject to specific rules like post-2015 Life Insurance family beneficial nominees.',
  },
  karnataka_records: {
    id: 'karnataka_records',
    term: 'RTC (Pahani), Khata, Mutation & EC',
    simpleMeaning:
      'Karnataka property records: RTC/Pahani (agricultural land record on Bhoomi), Khata (city tax record), Mutation (updating names in revenue records), and EC / Encumbrance Certificate (Sub-Registrar history of registered deeds on Kaveri Online).',
    whyItMatters:
      'A revenue mutation or Khata entry is for tax records and does not by itself erase a woman’s legal inheritance share, though checking and objecting early helps prevent third-party sales.',
  },
  injunction_lis_pendens: {
    id: 'injunction_lis_pendens',
    term: 'Temporary Injunction & Lis Pendens',
    simpleMeaning:
      'A Temporary Injunction is an urgent Civil Court order stopping someone from selling or altering disputed property while a lawsuit is heard. Lis Pendens means any sale during an active property lawsuit remains subject to the court’s final order.',
    whyItMatters: 'Unlike a newspaper notice alone, a court injunction provides enforceable legal protection against secret sales.',
  },
  prima_facie: {
    id: 'prima_facie',
    term: 'Prima facie case (Legal Aid review)',
    simpleMeaning:
      'An initial check showing there is a genuine legal dispute or defence worth pursuing.',
    whyItMatters:
      'While every woman is eligible to apply for free Legal Aid regardless of income (Section 12(c)), the Legal Services Authority checks for a prima facie case under Section 13 before assigning a court lawyer.',
  },
};

/**
 * Curated layperson overlays keyed by `${source_code}::${domain_category}` for all 11 provisions
 * currently served by `GET /api/v1/knowledge/provisions`.
 */
export const PROVISION_LAYPERSON_GUIDES: Record<string, LaypersonTopicPresentation> = {
  'HSA_1956::inheritance_succession': {
    everydayQuestionHeading:
      'Do daughters have an equal right in ancestral family property—even if they are married?',
    quickPlainSummary:
      'Under Hindu law, a daughter has the same right by birth as a son in joint family (ancestral/coparcenary) property, whether she is married or unmarried—unless a valid registered partition deed or final court decree was already completed before 20 December 2004.',
    whatTheLawSaysPlain:
      'Section 6 of the Hindu Succession Act, 1956 (as amended in 2005) and the Supreme Court’s 2020 decision in Vineeta Sharma v. Rakesh Sharma establish that a Hindu daughter is a coparcener (joint family co-owner) by birth in the same manner as a son, regardless of whether her father passed away before or after 9 September 2005.',
    everydayExample:
      'Meena’s father passed away leaving ancestral family land in Karnataka. Her brothers tell her that because she is married and wedding expenses were paid, she cannot ask for a share. Under the 2005 amendment, marriage or wedding gifts do not end a daughter’s birthright—unless the family property had already been formally divided by a registered partition deed or court decree before 20 December 2004.',
    explainedTermIds: ['coparcenary', 'partition', 'karnataka_records'],
  },

  'HSA_1956::ancestral_self_acquired': {
    everydayQuestionHeading:
      'If a Hindu parent dies without leaving a Will, who inherits property they bought or earned themselves?',
    quickPlainSummary:
      'When a Hindu man passes away without a valid Will, property he bought or earned himself (self-acquired property) is divided equally among his immediate "Class I" legal heirs—including his widow, all daughters (married or unmarried), all sons, and his mother.',
    whatTheLawSaysPlain:
      'Under Section 8 of the Hindu Succession Act, 1956, a male Hindu’s self-acquired property without a Will passes equally to surviving Class I heirs. Under Section 14(1), property lawfully inherited or acquired by a Hindu woman belongs to her as full owner, not merely as a temporary caretaker. (Separate rules under Section 15 govern how a deceased Hindu woman’s property passes.)',
    everydayExample:
      'Lakshmi’s father bought a house from his own savings and passed away without writing a Will. Even if her brothers update only their names in the municipal Khata or village revenue record, a tax-record entry alone does not cancel Lakshmi’s or her mother’s equal inheritance share—though filing a timely objection helps stop unauthorised transfers.',
    explainedTermIds: ['intestate', 'self_acquired', 'legal_heir', 'karnataka_records'],
  },

  'ISA_1925::inheritance_succession': {
    everydayQuestionHeading:
      'How do inheritance rules work for Christian, Muslim, or inter-faith families?',
    quickPlainSummary:
      'India does not follow one single inheritance formula for every family—rights depend on the deceased person’s religion and marriage registration law. Both the Indian Succession Act, 1925 and Muslim Personal Law protect defined inheritance rights for widows and daughters.',
    whatTheLawSaysPlain:
      'Under the Indian Succession Act, 1925 (covering Indian Christians and applicable Special Marriage Act estates), when a person dies without a Will leaving a widow and children, the widow generally receives one-third and the remaining two-thirds are shared equally among sons and daughters alike. Under Muslim Personal Law (Shariat Act, 1937), widows, mothers, and daughters hold protected Quranic/residuary shares, and a Will generally cannot dispose of more than one-third of the net estate without heirs’ consent after death.',
    everydayExample:
      'Mary’s husband, an Indian Christian, died without a Will leaving Mary, one daughter, and one son. Under the Indian Succession Act, Mary generally takes one-third, while the daughter and son divide the remaining two-thirds equally without gender difference.',
    explainedTermIds: ['succession', 'intestate', 'legal_heir'],
    additionalScopeCaution:
      'Marriage registration details matter: for example, statutory exceptions exist where certain couples marrying under the Special Marriage Act (such as two Hindus under Section 21A of that Act) may remain governed by their personal succession law. Always confirm the exact governing statute with an advocate before calculating fractions.',
  },

  'REG_ACT_1908::joint_ownership_partition': {
    everydayQuestionHeading:
      'Can I ask for my separate share of joint property—and did I lose my right if I signed an unregistered paper at home?',
    quickPlainSummary:
      'Every co-owner has the legal right to seek partition (separation of her share) of joint property. Under the Registration Act, 1908, giving up your legal ownership in immovable property worth ₹100 or more generally requires a formally stamped and registered deed at the Sub-Registrar’s office—not an oral promise or plain unregistered home paper.',
    whatTheLawSaysPlain:
      'Sections 17(1)(b) and 49 of the Registration Act, 1908 require compulsory registration for non-Will documents that extinguish rights worth ₹100 or more in immovable property, making unregistered release papers generally inadmissible to take away title (subject to narrow court-recognised family-arrangement exceptions). Even a registered deed obtained through fraud or pressure can be challenged in Civil Court within legal time limits.',
    everydayExample:
      'During a family meeting, Anita was pressured into signing an unregistered ₹100 stamp paper at home saying she did not want a share in the family house. Because it was never stamped and registered as a Release Deed before the Sub-Registrar, that paper generally does not cancel her legal share—though she should seek legal advice promptly before time limits pass.',
    explainedTermIds: ['partition', 'relinquishment', 'karnataka_records'],
  },

  'ISA_1925::wills_testamentary': {
    everydayQuestionHeading:
      'What if relatives suddenly show a Will claiming daughters or the widow were left nothing?',
    quickPlainSummary:
      'Courts do not accept a disputed Will automatically at face value—even if it was registered. The person relying on a Will must prove in court that the deceased was of sound mind, acted freely without pressure, and signed in front of at least two attesting witnesses.',
    whatTheLawSaysPlain:
      'Sections 59, 61, and 63 of the Indian Succession Act, 1925 require a maker of an ordinary Will to have sound mental capacity and free will, and require attestation by two or more witnesses. Under evidence law and settled Supreme Court precedent, the person putting forward the Will carries the legal burden of proving valid execution and clearing away suspicious circumstances.',
    everydayExample:
      'Shortly after Kavitha’s seriously ill father passed away in hospital, a relative produced a Will excluding his widow and daughters. Registration of a Will is optional, and registration alone does not make a suspicious Will unquestionable—the relative claiming under the Will must still prove mental fitness, genuine signature, and proper witness attestation in court.',
    explainedTermIds: ['attestation_probate', 'self_acquired', 'karnataka_records'],
  },

  'BNSS_MAINTENANCE_2023::marriage_divorce_maintenance': {
    everydayQuestionHeading:
      'Can I claim monthly financial support (maintenance) for myself and my children during separation or marriage disputes?',
    quickPlainSummary:
      'Yes. A wife unable to financially sustain herself (along with minor or dependent children) can seek monthly maintenance from a husband who has sufficient means and neglects support. Section 144 of the BNSS, 2023 applies across all religions—even without filing for divorce.',
    whatTheLawSaysPlain:
      'Section 144 of the Bharatiya Nagarik Suraksha Sanhita, 2023 (formerly Section 125 CrPC) empowers Family Courts and Magistrates to order monthly maintenance and interim support while the case is pending. Under the Supreme Court’s binding ruling in Rajnesh v. Neha (2021), maintenance runs from the date of application and both spouses must file a sworn Affidavit of Assets, Income, and Liabilities.',
    everydayExample:
      'Suma lives separately with her school-going child and earns a small part-time income that cannot cover rent and school expenses. Earning a modest amount does not automatically bar her claim—she can ask the Family Court or local Magistrate (JMFC) for interim monthly maintenance from the filing date, backed by mandatory financial disclosures from both spouses.',
    explainedTermIds: ['prima_facie'],
  },

  'SC_STRIDHAN_PRECEDENTS::stridhan_property': {
    everydayQuestionHeading:
      'Who legally owns my wedding jewellery, gifts, and Stridhan—and what if my husband or in-laws refuse to return them?',
    quickPlainSummary:
      'Everything gifted to a woman before, during, or after marriage—such as gold jewellery, cash, clothes, household items, or property from parents, relatives, friends, or in-laws—is her Stridhan (her exclusive property). Others holding it for safekeeping have no ownership right over it.',
    whatTheLawSaysPlain:
      'Settled Supreme Court decisions—including Pratibha Rani v. Suraj Kumar (1985) and Maya Gopinathan v. Anoop S.B. (2024 INSC 334)—confirm that marriage does not make Stridhan joint property; a husband or in-laws hold entrusted jewellery strictly as trustees. Under Section 19(8) of the Domestic Violence Act, 2005, a Magistrate can direct the return of a woman’s Stridhan or valuable securities.',
    everydayExample:
      'Deepa placed her wedding gold ornaments in her in-laws’ bank locker for safety, and after a marital dispute they refused to hand them back. They cannot legally keep or pledge her Stridhan without compensating her; even if some original purchase receipts are missing, wedding photographs, bank records, and family testimony can help support a court claim for return.',
    explainedTermIds: ['stridhan'],
  },

  'PWDVA_2005::matrimonial_residence': {
    everydayQuestionHeading:
      'Can my husband or in-laws force me out of our home if the house is not registered in my name?',
    quickPlainSummary:
      'No. Under Section 17 of the Protection of Women from Domestic Violence Act, 2005, every woman in a domestic relationship has a legal right to live in the "shared household"—whether the home is rented, owned by her husband, or owned by her in-laws. She cannot be locked out or evicted without a lawful court process.',
    whatTheLawSaysPlain:
      'Sections 17 and 19 of the Domestic Violence Act, 2005 (available to women of all religions) protect residence in the shared household regardless of whether the woman owns title in the house. In Satish Chander Ahuja v. Sneha Ahuja (2021), the Supreme Court confirmed that an in-laws’ house where the woman lived in a family relationship with some permanency can also be a shared household, and courts may also order alternate accommodation or rent.',
    everydayExample:
      'Rekha lives with her husband in a house owned by her father-in-law. During an argument, she is threatened with being thrown out overnight. Section 17 protects her against unlawful lock-out or eviction even without ownership title in her name, and she can seek urgent protection through a Protection Officer, Sakhi One Stop Centre (Helpline 181), or Magistrate Court.',
    explainedTermIds: ['shared_household'],
  },

  'SC_NOMINATION_PRECEDENTS::financial_assets_nominations': {
    everydayQuestionHeading:
      'If a brother or another relative is named as "nominee" on a bank account, FD, or investment, do legal heirs lose their share?',
    quickPlainSummary:
      'Generally, no. In Indian law, a nominee on bank deposits, mutual funds, or shares usually receives the funds only as a caretaker/trustee so the bank can release the money—not as the sole owner replacing lawful heirs (though specific statutory rules like post-2015 Life Insurance family beneficial nominees and EPF rules must be checked).',
    whatTheLawSaysPlain:
      'Supreme Court rulings from Sarbati Devi (1984) to Shakti Yezdani (2024) establish that nomination under Banking Regulation Act Section 45ZA, Companies Act, and Depository rules does not create a separate rule of inheritance overriding Wills or personal succession law. Exception to check: Section 39(7) of the Insurance Act (as amended in 2015) creates "beneficial nominee" status where immediate family (spouse, parents, or children) are nominated, and EPF rules restrict nomination to defined family members.',
    everydayExample:
      'Before marriage, Arun named his brother as nominee on his bank Fixed Deposit and later passed away without changing it. Because a bank nominee under Section 45ZA holds funds only as a trustee for legal heirs, Arun’s widow and eligible heirs can notify the bank in writing with the Death Certificate and Family Tree to claim their lawful share.',
    explainedTermIds: ['nominee', 'legal_heir', 'succession'],
  },

  'CPC_REMEDIES_1908::property_disputes_remedies': {
    everydayQuestionHeading:
      'How can I stop relatives from secretly selling shared property or leaving my name off Karnataka land records?',
    quickPlainSummary:
      'A newspaper public warning alone cannot legally block a sale. To stop relatives from selling or mortgaging disputed property behind your back, the binding legal step is filing a Civil Suit (such as for partition or title) together with an urgent request for a Court Temporary Injunction.',
    whatTheLawSaysPlain:
      'Under Order 39 Rules 1 & 2 of the Code of Civil Procedure, 1908, a Civil Court can grant a Temporary Injunction restraining sale or transfer while a suit is pending, and Section 52 of the Transfer of Property Act (lis pendens) binds pending-suit transfers to the court’s decree. In Karnataka, wrongful agricultural revenue mutations omitting female heirs can also be appealed to the Assistant Commissioner under Section 136(2) of the Karnataka Land Revenue Act, 1964.',
    everydayExample:
      'Shanthi checks Karnataka’s Bhoomi portal and discovers her brothers updated the land RTC mutation after their father’s death without listing the daughters, and are negotiating with a buyer. She can download the RTC and Kaveri Online Encumbrance Certificate (EC) and urgently approach a lawyer or District Legal Services Authority to file a Partition Suit with an Order 39 Temporary Injunction.',
    explainedTermIds: ['injunction_lis_pendens', 'karnataka_records', 'partition'],
  },

  'LSA_ACT_1987::free_legal_aid': {
    everydayQuestionHeading:
      'Can I get free legal assistance if I cannot afford a private lawyer?',
    quickPlainSummary:
      'Yes. Under Section 12(c) of the Legal Services Authorities Act, 1987, every woman in India is eligible to apply for free legal services—regardless of her annual income, religion, or marital status.',
    whatTheLawSaysPlain:
      'Section 12(c) of the Legal Services Authorities Act, 1987 entitles women and children to apply for free legal aid without any income limit (covering legal advice, drafting, panel advocate representation, and eligible court process fees). Under Section 13(1), the Legal Services Authority reviews identity and verifies that there is a genuine prima facie case to file or defend (or refers the dispute for mediation) before assigning a panel lawyer.',
    everydayExample:
      'Geetha needs legal representation for a family property and maintenance dispute in Karnataka but cannot afford private advocate fees. She can visit her District Legal Services Authority (inside the District Court complex) or Taluk Legal Services Committee, apply online via NALSA, or call the toll-free helpline 15100 to have her application reviewed for free representation.',
    explainedTermIds: ['prima_facie'],
  },
};

export function getLaypersonPresentation(item: any): LaypersonTopicPresentation | null {
  const key = `${item?.source?.source_code || ''}::${item?.domain_category || ''}`;
  return PROVISION_LAYPERSON_GUIDES[key] || null;
}

export function findConcernGroupForDomain(domainId: string): ConcernGroup | undefined {
  if (!domainId) return undefined;
  return USER_CONCERN_GROUPS.find((g) => g.domains.includes(domainId));
}
