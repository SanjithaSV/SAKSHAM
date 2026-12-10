from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    AccessPermission,
    AuditLog,
    ClientProfile,
    ConsentRecord,
    LawyerProfile,
    LawyerVerification,
    User,
)
from app.schemas import (
    ClientProfileUpdateRequest,
    ClientRegisterRequest,
    LawyerProfileUpdateRequest,
    LawyerRegisterRequest,
    LoginRequest,
    PasswordRecoveryRequest,
)
from app.security import (
    create_access_token,
    get_current_user,
    hash_password,
    record_audit_event,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["Authentication & Profiles"])


def serialize_user_bundle(user: User) -> dict:
    bundle = {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "phone": user.phone,
        "role": user.role,
        "preferred_language": user.preferred_language,
        "is_demo": user.is_demo,
        "created_at": user.created_at.isoformat() if user.created_at else None,
        "client_profile": None,
        "lawyer_profile": None,
    }
    if user.client_profile:
        cp = user.client_profile
        bundle["client_profile"] = {
            "state": cp.state,
            "district": cp.district,
            "taluk_or_city": cp.taluk_or_city,
            "marital_status": cp.marital_status,
            "preferred_contact_mode": cp.preferred_contact_mode,
            "legal_aid_interest": cp.legal_aid_interest,
            "safety_quick_exit_enabled": cp.safety_quick_exit_enabled,
            "onboarding_completed": cp.onboarding_completed,
        }
    if user.lawyer_profile:
        lp = user.lawyer_profile
        bundle["lawyer_profile"] = {
            "id": lp.id,
            "bar_council_number": lp.bar_council_number,
            "state_bar_council": lp.state_bar_council,
            "enrollment_year": lp.enrollment_year,
            "years_experience": lp.years_experience,
            "practice_districts": lp.practice_districts or [],
            "practice_courts": lp.practice_courts or [],
            "specialisations": lp.specialisations or [],
            "languages": lp.languages or [],
            "office_city": lp.office_city,
            "bio": lp.bio,
            "consultation_mode": lp.consultation_mode,
            "fee_structure_note": lp.fee_structure_note,
            "accepts_legal_aid_referrals": lp.accepts_legal_aid_referrals,
            "verification_status": lp.verification_status,
            "is_demo": lp.is_demo,
        }
    return bundle


@router.post("/register/client", status_code=status.HTTP_201_CREATED)
def register_client(payload: ClientRegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email.lower()).first()
    if existing:
        raise HTTPException(status_code=400, detail="An account with this email already exists.")

    user = User(
        email=payload.email.lower(),
        password_hash=hash_password(payload.password),
        full_name=payload.full_name.strip(),
        phone=payload.phone,
        role="CLIENT",
        preferred_language=payload.preferred_language,
        is_demo=False,
    )
    db.add(user)
    db.flush()

    db.add(
        ClientProfile(
            user_id=user.id,
            state="Karnataka",
            district=payload.district,
            taluk_or_city=payload.taluk_or_city,
            onboarding_completed=True,
        )
    )
    db.add(
        ConsentRecord(
            client_user_id=user.id,
            consent_scope="DATA_PROCESSING",
            purpose_statement="Account creation for private storage of user's own legal inquiries and documents. No Aadhaar required.",
            is_active=True,
        )
    )
    record_audit_event(db, actor=user, action="CLIENT_REGISTERED", resource_type="User", resource_id=user.id)
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id, user.role)
    return {"access_token": token, "token_type": "bearer", "user": serialize_user_bundle(user)}


@router.post("/register/lawyer", status_code=status.HTTP_201_CREATED)
def register_lawyer(payload: LawyerRegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email.lower()).first()
    if existing:
        raise HTTPException(status_code=400, detail="An account with this email already exists.")

    user = User(
        email=payload.email.lower(),
        password_hash=hash_password(payload.password),
        full_name=payload.full_name.strip(),
        phone=payload.phone,
        role="LAWYER",
        preferred_language="en",
        is_demo=False,
    )
    db.add(user)
    db.flush()

    lp = LawyerProfile(
        user_id=user.id,
        bar_council_number=payload.bar_council_number.strip(),
        state_bar_council=payload.state_bar_council.strip(),
        enrollment_year=payload.enrollment_year,
        years_experience=payload.years_experience,
        practice_districts=payload.practice_districts,
        practice_courts=payload.practice_courts,
        specialisations=payload.specialisations,
        languages=payload.languages,
        office_city=payload.office_city,
        bio=payload.bio,
        accepts_legal_aid_referrals=payload.accepts_legal_aid_referrals,
        # Newly registered advocates are explicitly marked PENDING_VERIFICATION — never auto-verified!
        verification_status="PENDING_VERIFICATION",
        is_demo=False,
    )
    db.add(lp)
    db.flush()

    db.add(
        LawyerVerification(
            lawyer_profile_id=lp.id,
            submitted_bar_number=lp.bar_council_number,
            status="PENDING_VERIFICATION",
            verification_notes="Submitted upon lawyer registration; awaiting State Bar Council roll verification.",
        )
    )
    record_audit_event(db, actor=user, action="LAWYER_REGISTERED_PENDING_VERIFICATION", resource_type="LawyerProfile", resource_id=lp.id)
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id, user.role)
    return {"access_token": token, "token_type": "bearer", "user": serialize_user_bundle(user)}


@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower(), User.is_active.is_(True)).first()
    if not user or not verify_password(payload.password, user.password_hash):
        record_audit_event(
            db,
            actor=None,
            action="LOGIN_FAILED",
            resource_type="Auth",
            outcome="DENIED",
        )
        db.commit()
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    record_audit_event(db, actor=user, action="LOGIN_SUCCESS", resource_type="User", resource_id=user.id)
    db.commit()

    token = create_access_token(user.id, user.role)
    return {"access_token": token, "token_type": "bearer", "user": serialize_user_bundle(user)}


@router.post("/logout")
def logout(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    record_audit_event(db, actor=user, action="LOGOUT", resource_type="User", resource_id=user.id)
    db.commit()
    return {"status": "logged_out"}


@router.post("/password-recovery")
def request_password_recovery(payload: PasswordRecoveryRequest, db: Session = Depends(get_db)):
    """Privacy-preserving recovery response (never leaks whether an email is registered)."""
    record_audit_event(
        db,
        actor=None,
        action="PASSWORD_RECOVERY_REQUESTED",
        resource_type="Auth",
        safe_metadata={"workflow": "email_reset_dispatch"},
    )
    db.commit()
    return {
        "status": "recovery_initiated",
        "message": (
            "If an account exists for this email address, password reset instructions have been queued. "
            "(Development note: SMTP adapter ready for production mail configuration; demo credentials are listed on the login card.)"
        ),
    }


@router.get("/me")
def get_me(user: User = Depends(get_current_user)):
    return serialize_user_bundle(user)


@router.put("/me/client-profile")
def update_client_profile(
    payload: ClientProfileUpdateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if user.role != "CLIENT":
        raise HTTPException(status_code=403, detail="Only client accounts have a client profile.")
    if payload.full_name is not None:
        user.full_name = payload.full_name.strip()
    if payload.phone is not None:
        user.phone = payload.phone.strip()
    if payload.preferred_language is not None:
        user.preferred_language = payload.preferred_language

    cp = user.client_profile or ClientProfile(user_id=user.id)
    for field in (
        "district",
        "taluk_or_city",
        "marital_status",
        "preferred_contact_mode",
        "legal_aid_interest",
        "safety_quick_exit_enabled",
    ):
        val = getattr(payload, field)
        if val is not None:
            setattr(cp, field, val)
    cp.onboarding_completed = True
    db.add(cp)
    record_audit_event(db, actor=user, action="CLIENT_PROFILE_UPDATED", resource_type="ClientProfile", resource_id=cp.id)
    db.commit()
    db.refresh(user)
    return serialize_user_bundle(user)


@router.put("/me/lawyer-profile")
def update_lawyer_profile(
    payload: LawyerProfileUpdateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if user.role != "LAWYER" or not user.lawyer_profile:
        raise HTTPException(status_code=403, detail="Only lawyer accounts have a professional lawyer profile.")
    if payload.full_name is not None:
        user.full_name = payload.full_name.strip()
    if payload.phone is not None:
        user.phone = payload.phone.strip()

    lp = user.lawyer_profile
    for field in (
        "office_city",
        "years_experience",
        "practice_districts",
        "practice_courts",
        "specialisations",
        "languages",
        "bio",
        "consultation_mode",
        "fee_structure_note",
        "accepts_legal_aid_referrals",
    ):
        val = getattr(payload, field)
        if val is not None:
            setattr(lp, field, val)

    record_audit_event(db, actor=user, action="LAWYER_PROFILE_UPDATED", resource_type="LawyerProfile", resource_id=lp.id)
    db.commit()
    db.refresh(user)
    return serialize_user_bundle(user)


@router.get("/me/privacy-and-consents")
def get_privacy_and_consents(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    consents = (
        db.query(ConsentRecord)
        .filter(ConsentRecord.client_user_id == user.id)
        .order_by(ConsentRecord.granted_at.desc())
        .all()
    )
    permissions = (
        db.query(AccessPermission)
        .filter(AccessPermission.granted_by_user_id == user.id)
        .order_by(AccessPermission.granted_at.desc())
        .all()
    )
    audits = (
        db.query(AuditLog)
        .filter(AuditLog.actor_user_id == user.id)
        .order_by(AuditLog.created_at.desc())
        .limit(25)
        .all()
    )
    grantee_names = {
        u.id: u.full_name
        for u in db.query(User).filter(User.id.in_([p.grantee_user_id for p in permissions] + [c.grantee_user_id for c in consents if c.grantee_user_id])).all()
    }
    return {
        "consents": [
            {
                "id": c.id,
                "case_id": c.case_id,
                "grantee_name": grantee_names.get(c.grantee_user_id, "SAKSHAM Platform"),
                "consent_scope": c.consent_scope,
                "purpose_statement": c.purpose_statement,
                "is_active": c.is_active,
                "granted_at": c.granted_at.isoformat() if c.granted_at else None,
                "revoked_at": c.revoked_at.isoformat() if c.revoked_at else None,
            }
            for c in consents
        ],
        "active_permissions_count": sum(1 for p in permissions if p.is_active),
        "recent_audit_events": [
            {
                "id": a.id,
                "action": a.action,
                "resource_type": a.resource_type,
                "outcome": a.outcome,
                "created_at": a.created_at.isoformat() if a.created_at else None,
            }
            for a in audits
        ],
    }
