"""
Seeds clearly labelled [DEMO] accounts, lawyer profiles, and one realistic Karnataka demonstration case.

IMPORTANT ETHICAL SAFEGUARD:
- Never fabricates real advocates or Bar Council credentials.
- All seeded profiles carry `is_demo=True` and explicit `[DEMO PROFILE]` labels in names/bios/IDs.
"""
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session

from app.crypto import inspect_encryption_key_status
from app.intelligence.evidence_pipeline import run_document_intelligence_pipeline
from app.models import (
    AccessPermission,
    Appointment,
    Case,
    CaseFact,
    CaseParticipant,
    CaseTimelineEvent,
    ClientProfile,
    ConsentRecord,
    ConsultationRequest,
    Document,
    EvidenceItem,
    LawyerProfile,
    LawyerVerification,
    Message,
    Notification,
    ResearchReference,
    Task,
    User,
    LegalProvision,
)
from app.security import hash_password
from app.storage import get_storage_adapter


def seed_demonstration_data(db: Session) -> None:
    if db.query(User).filter(User.email == "ananya.demo@saksham.example").first():
        return

    demo_pw = hash_password("SakshamDemo@123")

    # 1. Demo Client
    client_user = User(
        email="ananya.demo@saksham.example",
        password_hash=demo_pw,
        full_name="Ananya Rao (Demo Client)",
        phone="+91-90000-00101",
        role="CLIENT",
        preferred_language="en",
        is_demo=True,
    )
    db.add(client_user)
    db.flush()

    db.add(
        ClientProfile(
            user_id=client_user.id,
            state="Karnataka",
            district="Mysuru",
            taluk_or_city="Mysuru City",
            marital_status="Married",
            preferred_contact_mode="IN_APP",
            legal_aid_interest=True,
            onboarding_completed=True,
        )
    )

    # 2. Three Clearly Labelled Demo Lawyer Profiles (covering Verified, Verified, and Pending Verification)
    lawyer_1 = User(
        email="meera.kulkarni.demo@saksham.example",
        password_hash=demo_pw,
        full_name="Adv. Meera Kulkarni [DEMO PROFILE]",
        phone="+91-90000-00201",
        role="LAWYER",
        preferred_language="en",
        is_demo=True,
    )
    lawyer_2 = User(
        email="suresh.gowda.demo@saksham.example",
        password_hash=demo_pw,
        full_name="Adv. Suresh N. Gowda [DEMO PROFILE]",
        phone="+91-90000-00202",
        role="LAWYER",
        preferred_language="kn",
        is_demo=True,
    )
    lawyer_3 = User(
        email="farah.syed.demo@saksham.example",
        password_hash=demo_pw,
        full_name="Adv. Farah Syed [DEMO PROFILE]",
        phone="+91-90000-00203",
        role="LAWYER",
        preferred_language="en",
        is_demo=True,
    )
    db.add_all([lawyer_1, lawyer_2, lawyer_3])
    db.flush()

    lp1 = LawyerProfile(
        user_id=lawyer_1.id,
        bar_council_number="DEMO/KAR/1042/2014 (Demonstration Only)",
        state_bar_council="Karnataka State Bar Council (Demo Record)",
        enrollment_year=2014,
        years_experience=12,
        practice_districts=["Mysuru", "Bengaluru Urban", "Mandya"],
        practice_courts=["Principal Civil Judge & CJM Court, Mysuru", "Family Court, Mysuru", "High Court of Karnataka (Bengaluru)"],
        specialisations=[
            "inheritance_succession",
            "ancestral_self_acquired",
            "joint_ownership_partition",
            "wills_testamentary",
        ],
        languages=["English", "Kannada", "Hindi"],
        office_city="Mysuru",
        bio=(
            "[DEMONSTRATION PROFILE — NOT A REAL PRACTISING ADVOCATE] Focuses on women's coparcenary partition suits, "
            "Karnataka revenue mutation appeals (RTC/Pahani), and intestate succession certificates."
        ),
        consultation_mode="Video & In-Person (Mysuru / Bengaluru)",
        fee_structure_note="Initial consultation subsidized; accepts DLSA/Legal Aid referrals",
        accepts_legal_aid_referrals=True,
        verification_status="VERIFIED",
        is_demo=True,
    )
    lp2 = LawyerProfile(
        user_id=lawyer_2.id,
        bar_council_number="DEMO/KAR/2298/2016 (Demonstration Only)",
        state_bar_council="Karnataka State Bar Council (Demo Record)",
        enrollment_year=2016,
        years_experience=10,
        practice_districts=["Bengaluru Urban", "Bengaluru Rural", "Tumakuru"],
        practice_courts=["Family Court, Bengaluru", "MMTC / JMFC Courts, Bengaluru", "City Civil Court, Bengaluru"],
        specialisations=[
            "matrimonial_residence",
            "stridhan_property",
            "marriage_divorce_maintenance",
            "free_legal_aid",
        ],
        languages=["Kannada", "English", "Telugu"],
        office_city="Bengaluru",
        bio=(
            "[DEMONSTRATION PROFILE — NOT A REAL PRACTISING ADVOCATE] Handles PWDVA shared-household residence orders, "
            "Section 19(8) Stridhan recovery, and Section 144 BNSS interim maintenance petitions."
        ),
        consultation_mode="Video, Phone & In-Person",
        fee_structure_note="Sliding scale & Pro-bono panel assistance",
        accepts_legal_aid_referrals=True,
        verification_status="VERIFIED",
        is_demo=True,
    )
    lp3 = LawyerProfile(
        user_id=lawyer_3.id,
        bar_council_number="DEMO/KAR/3811/2021 (Pending Demo Verification)",
        state_bar_council="Karnataka State Bar Council (Demo Record)",
        enrollment_year=2021,
        years_experience=5,
        practice_districts=["Dharwad", "Belagavi"],
        practice_courts=["District & Sessions Court, Dharwad", "Family Court, Hubballi-Dharwad"],
        specialisations=[
            "inheritance_succession",
            "financial_assets_nominations",
            "property_disputes_remedies",
        ],
        languages=["English", "Hindi", "Kannada", "Urdu"],
        office_city="Dharwad",
        bio=(
            "[DEMONSTRATION PROFILE — PENDING VERIFICATION STATE] Specialises in multi-personal-law succession, "
            "bank/insurance nominee disputes, and civil injunctions."
        ),
        consultation_mode="Video Consultation",
        fee_structure_note="Standard consultation fee",
        accepts_legal_aid_referrals=False,
        verification_status="PENDING_VERIFICATION",
        is_demo=True,
    )
    db.add_all([lp1, lp2, lp3])
    db.flush()

    db.add(
        LawyerVerification(
            lawyer_profile_id=lp1.id,
            submitted_bar_number=lp1.bar_council_number,
            supporting_reference="DEMO-KSBC-CERT-2014",
            status="VERIFIED",
            verification_notes="Demonstration profile pre-verified to showcase verified lawyer badge workflow.",
            reviewed_at=datetime.now(timezone.utc),
        )
    )
    db.add(
        LawyerVerification(
            lawyer_profile_id=lp3.id,
            submitted_bar_number=lp3.bar_council_number,
            supporting_reference="DEMO-KSBC-CERT-2021",
            status="PENDING_VERIFICATION",
            verification_notes="Awaiting Bar Council roll cross-check (demonstration state).",
        )
    )

    # 3. Demonstration Case for Ananya Rao assigned to Adv. Meera Kulkarni [DEMO]
    demo_case = Case(
        case_number="SKM-KA-DEMO-0001",
        client_user_id=client_user.id,
        assigned_lawyer_user_id=lawyer_1.id,
        title="[DEMO] Claim for Equal Daughter's Share in Late Father's Mysuru Property",
        domain_category="inheritance_succession",
        summary=(
            "Father (Late Sri. Prakash Rao) passed away in February 2025 in Mysuru without leaving a known Will. "
            "Two elder brothers are claiming that because Ananya is married, she has no share in the Mysuru "
            "agricultural land (Survey No. 48/2) and residential house, and have applied for revenue mutation omitting her name."
        ),
        state_jurisdiction="Karnataka",
        district="Mysuru",
        personal_law_context="Hindu / Jain / Buddhist / Sikh",
        property_type_context="Both ancestral agricultural land and self-acquired residential house",
        status="ACTIVE_LAWYER_ASSIGNED",
        urgency="HIGH",
        is_demo=True,
    )
    db.add(demo_case)
    db.flush()

    db.add_all(
        [
            CaseParticipant(
                case_id=demo_case.id,
                user_id=client_user.id,
                participant_name=client_user.full_name,
                role_in_case="CLIENT",
                relationship_note="Daughter of Late Sri. Prakash Rao",
                access_enabled=True,
            ),
            CaseParticipant(
                case_id=demo_case.id,
                user_id=lawyer_1.id,
                participant_name=lawyer_1.full_name,
                role_in_case="ASSIGNED_LAWYER",
                relationship_note="Consented Legal Counsel",
                access_enabled=True,
            ),
            CaseParticipant(
                case_id=demo_case.id,
                participant_name="Raghavendra Rao & Mahesh Rao [Demo Opposing Co-heirs]",
                role_in_case="CO_HEIR",
                relationship_note="Elder brothers of Client",
                access_enabled=False,
            ),
        ]
    )

    db.add_all(
        [
            CaseFact(
                case_id=demo_case.id,
                source_type="USER_STATED",
                fact_category="Family & Death",
                fact_label="Father's Passing & Surviving Heirs",
                fact_value="Father Late Sri. Prakash Rao passed away on 14 Feb 2025 survived by widow Smt. Savithri Rao, two sons, and one married daughter (Ananya).",
                verified_by_lawyer=True,
            ),
            CaseFact(
                case_id=demo_case.id,
                source_type="USER_STATED",
                fact_category="Dispute Context",
                fact_label="Brothers' Objection & Mutation Attempt",
                fact_value="Brothers asserted married daughter has no right and initiated RTC mutation for Survey No. 48/2 in Mysuru Taluk.",
                verified_by_lawyer=False,
            ),
            CaseFact(
                case_id=demo_case.id,
                source_type="UNESTABLISHED",
                fact_category="Title & Testamentary Check",
                fact_label="Encumbrance Certificate (2004-2026) & Will Check",
                fact_value="Need Kaveri Online Encumbrance Certificate (Form 15) from 01-04-2004 to date to confirm no pre-20.12.2004 registered partition or third-party sale deed exists.",
                verified_by_lawyer=False,
            ),
            CaseFact(
                case_id=demo_case.id,
                source_type="LAWYER_NOTE",
                fact_category="Legal Strategy",
                fact_label="Preliminary Counsel Assessment",
                fact_value="Prima facie 1/4th share each for widow, 2 sons, and daughter under Sec 6 / Sec 8 HSA 1956. File KLR Act Sec 129 mutation objection immediately while preparing Partition Legal Notice.",
                verified_by_lawyer=True,
            ),
        ]
    )

    db.add_all(
        [
            CaseTimelineEvent(
                case_id=demo_case.id,
                event_date_display="14 Feb 2025",
                title="Demise of Father (Late Sri. Prakash Rao)",
                description="Deceased passed away in Mysuru; reported intestate by client.",
                source_type="USER_STATED",
                sort_order=10,
            ),
            CaseTimelineEvent(
                case_id=demo_case.id,
                event_date_display="18 Nov 2026",
                title="Verbal Refusal of Share & Mutation Attempt Discovered",
                description="Brothers informed client she cannot claim a share due to her marriage in 2017.",
                source_type="USER_STATED",
                sort_order=20,
            ),
            CaseTimelineEvent(
                case_id=demo_case.id,
                event_date_display="05 Dec 2026",
                title="SAKSHAM Guided Intake Completed & Lawyer Access Granted",
                description="Client created case and explicitly consented to share Case Summary + 1 document with Adv. Meera Kulkarni [DEMO].",
                source_type="WORKFLOW_EVENT",
                sort_order=30,
            ),
        ]
    )

    # 4. Two Demo Documents (seeded when encryption key is configured; skipped cleanly otherwise so startup never crashes)
    key_ready, _ = inspect_encryption_key_status()
    doc1 = None
    if key_ready:
        storage = get_storage_adapter()
        doc1_bytes = (
            b"DEMO EXTRACT - KARNATAKA BHOOMI RTC / PAHANI SUMMARY (DEMONSTRATION DATA)\n"
            b"District: Mysuru | Taluk: Mysuru | Village: Ilavala\n"
            b"Survey No: 48/2 | Extent: 2 Acres 15 Guntas\n"
            b"Recorded Khatedar: Late Sri. Prakash Rao S/o Narayana Rao\n"
            b"Mutation Reference: MR No. H14/2026-27 (Pending Objection)\n"
            b"Date of Extract: 02/12/2026\n"
        )
        key1, hash1 = storage.save_bytes(doc1_bytes, "demo_mysuru_rtc_sy48_2.txt")
        doc1 = Document(
            owner_user_id=client_user.id,
            case_id=demo_case.id,
            original_filename="demo_mysuru_rtc_sy48_2.txt",
            storage_key=key1,
            mime_type="text/plain",
            file_size_bytes=len(doc1_bytes),
            sha256_hash=hash1,
            category="PROPERTY_DOCUMENT",
            description="[DEMO DOCUMENT] Bhoomi RTC extract for Survey No. 48/2, Mysuru (Shared with Lawyer)",
            is_demo=True,
        )
        db.add(doc1)
        db.flush()

        doc2_bytes = (
            b"DEMO PERSONAL FINANCIAL NOTE (PRIVATE CLIENT VAULT - NOT SHARED WITH LAWYER YET)\n"
            b"Father's Bank Fixed Deposit Reference at Mysuru Main Branch: Rs. 8,50,000\n"
            b"Date noted: 20/02/2025 | Elder brother Sri. Raghavendra Rao listed as nominee.\n"
        )
        key2, hash2 = storage.save_bytes(doc2_bytes, "demo_private_fd_notes_unshared.txt")
        doc2 = Document(
            owner_user_id=client_user.id,
            case_id=demo_case.id,
            original_filename="demo_private_fd_notes_unshared.txt",
            storage_key=key2,
            mime_type="text/plain",
            file_size_bytes=len(doc2_bytes),
            sha256_hash=hash2,
            category="FINANCIAL_RECORD",
            description="[DEMO PRIVATE DOCUMENT] Personal notes on Father's FD — Kept private by client until explicitly shared",
            is_demo=True,
        )
        db.add(doc2)
        db.flush()

        run_document_intelligence_pipeline(db, doc1, doc1_bytes)
        run_document_intelligence_pipeline(db, doc2, doc2_bytes)

    # 5. Explicit ConsentRecord & AccessPermissions (Case access + ONLY doc1 access; doc2 is NOT shared!)
    consent = ConsentRecord(
        client_user_id=client_user.id,
        grantee_user_id=lawyer_1.id,
        case_id=demo_case.id,
        consent_scope="CASE_AND_SELECTED_DOCUMENTS",
        purpose_statement=(
            "Client explicitly authorised Adv. Meera Kulkarni [DEMO] to view case facts and selected property document "
            "(demo_mysuru_rtc_sy48_2.txt) for legal consultation. Revocable at any time."
        ),
        is_active=True,
    )
    db.add(consent)
    db.flush()

    perms_to_add = [
        AccessPermission(
            case_id=demo_case.id,
            document_id=None,
            granted_by_user_id=client_user.id,
            grantee_user_id=lawyer_1.id,
            consent_record_id=consent.id,
            permission_type="CASE_COLLABORATE",
            is_active=True,
        )
    ]
    if doc1 is not None:
        perms_to_add.append(
            AccessPermission(
                case_id=demo_case.id,
                document_id=doc1.id,
                granted_by_user_id=client_user.id,
                grantee_user_id=lawyer_1.id,
                consent_record_id=consent.id,
                permission_type="DOCUMENT_READ",
                is_active=True,
            )
        )
    db.add_all(perms_to_add)

    db.add(
        ConsultationRequest(
            case_id=demo_case.id,
            client_user_id=client_user.id,
            lawyer_user_id=lawyer_1.id,
            status="ACCEPTED",
            client_message="Namaste Madam, please review my father's Mysuru property RTC and guide me on stopping unilateral mutation.",
            lawyer_response_note="Accepted. I have reviewed the Survey No. 48/2 RTC summary. Please upload the Death Certificate and Family Tree (Vamshavruksha) prior to our video call.",
            preferred_mode="VIDEO",
            shared_document_ids=[doc1.id] if doc1 is not None else [],
            consent_record_id=consent.id,
            responded_at=datetime.now(timezone.utc),
        )
    )

    # 6. Pending Document Request from Lawyer -> shows up on Client Dashboard & My Cases!
    pending_ev = EvidenceItem(
        case_id=demo_case.id,
        document_id=None,
        title="Father's Death Certificate & Genealogical Tree (Vamshavruksha)",
        evidence_category="DEATH_CERTIFICATE",
        relevance_explanation="Required to enclose with the Section 129 Karnataka Land Revenue Act mutation objection before Mysuru Tahsildar.",
        status="REQUESTED_FROM_CLIENT",
        requested_by_user_id=lawyer_1.id,
    )
    db.add(pending_ev)
    db.flush()

    db.add_all(
        [
            Message(
                case_id=demo_case.id,
                sender_user_id=client_user.id,
                recipient_user_id=lawyer_1.id,
                message_type="MESSAGE",
                content="Thank you for accepting my request. Should I apply for the Family Tree at Nadakacheri first?",
                is_read=True,
            ),
            Message(
                case_id=demo_case.id,
                sender_user_id=lawyer_1.id,
                recipient_user_id=client_user.id,
                message_type="DOCUMENT_REQUEST",
                content="Yes—please upload the Death Certificate right away so we can file an urgent mutation objection this week, and apply for the Nadakacheri Genealogical Tree alongside.",
                related_evidence_item_id=pending_ev.id,
                is_read=False,
            ),
        ]
    )

    # Link a curated provision into Lawyer Research References
    hsa_prov = db.query(LegalProvision).filter(LegalProvision.domain_category == "inheritance_succession").first()
    if hsa_prov:
        db.add(
            ResearchReference(
                case_id=demo_case.id,
                added_by_user_id=lawyer_1.id,
                legal_provision_id=hsa_prov.id,
                title=hsa_prov.heading,
                citation=hsa_prov.section_or_citation,
                lawyer_analysis_note="Directly rebuts brothers' argument that 2017 marriage extinguishes coparcenary/Class-I heir entitlement.",
                is_ai_suggested=True,
                verified_by_lawyer=True,
            )
        )

    # Appointments & Tasks
    db.add(
        Appointment(
            case_id=demo_case.id,
            client_user_id=client_user.id,
            lawyer_user_id=lawyer_1.id,
            title="Initial Partition & Revenue Objection Strategy Call",
            scheduled_at=datetime.now(timezone.utc) + timedelta(days=2),
            duration_minutes=30,
            mode="VIDEO",
            location_or_link="SAKSHAM Secure Consultation Room (Mysuru Matter)",
            status="SCHEDULED",
            notes="Review Survey No. 48/2 mutation status and draft Legal Notice.",
        )
    )

    db.add_all(
        [
            Task(
                case_id=demo_case.id,
                assigned_to_user_id=client_user.id,
                created_by_user_id=lawyer_1.id,
                title="Upload Father's Death Certificate",
                description="Requested by Adv. Meera Kulkarni [DEMO] for Mysuru Tahsildar mutation objection.",
                task_type="DOCUMENT_REQUEST",
                priority="HIGH",
                status="PENDING",
                due_date_display="Within 3 days",
            ),
            Task(
                case_id=demo_case.id,
                assigned_to_user_id=lawyer_1.id,
                created_by_user_id=lawyer_1.id,
                title="Draft KLR Act Sec 129 Mutation Objection & Partition Notice",
                description="Verify Survey No. 48/2 boundaries and prepare draft for client confirmation.",
                task_type="DRAFTING",
                priority="HIGH",
                status="PENDING",
                due_date_display="Before Video Consultation",
            ),
        ]
    )

    db.add(
        Notification(
            user_id=client_user.id,
            title="Document Request on Case SKM-KA-DEMO-0001",
            body="Adv. Meera Kulkarni [DEMO] requested the Death Certificate to prepare your mutation objection.",
            notification_type="DOCUMENT_REQUEST",
            related_case_id=demo_case.id,
        )
    )

    db.commit()
