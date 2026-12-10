from datetime import datetime, timedelta, timezone
from typing import Optional

import bcrypt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import AccessPermission, AuditLog, Case, Document, User

ALGORITHM = "HS256"
bearer_scheme = HTTPBearer(auto_error=False)


def hash_password(plain_password: str) -> str:
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(plain_password.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
    except Exception:
        return False


def create_access_token(user_id: str, role: str, expires_delta: Optional[timedelta] = None) -> str:
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=settings.access_token_expire_minutes)
    )
    payload = {
        "sub": user_id,
        "role": role,
        "exp": expire,
        "iat": datetime.now(timezone.utc),
    }
    return jwt.encode(payload, settings.secret_key, algorithm=ALGORITHM)


def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> Optional[User]:
    if not credentials or not credentials.credentials:
        return None
    try:
        payload = jwt.decode(credentials.credentials, settings.secret_key, algorithms=[ALGORITHM])
        user_id: Optional[str] = payload.get("sub")
        if not user_id:
            return None
    except jwt.PyJWTError:
        return None
    user = db.query(User).filter(User.id == user_id, User.is_active.is_(True)).first()
    return user


def get_current_user(user: Optional[User] = Depends(get_optional_user)) -> User:
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required to access personal case or document records.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def require_role(*allowed_roles: str):
    def _checker(user: User = Depends(get_current_user)) -> User:
        if user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access restricted to roles: {', '.join(allowed_roles)}",
            )
        return user

    return _checker


def record_audit_event(
    db: Session,
    *,
    actor: Optional[User],
    action: str,
    resource_type: str,
    resource_id: Optional[str] = None,
    case_id: Optional[str] = None,
    outcome: str = "SUCCESS",
    safe_metadata: Optional[dict] = None,
) -> None:
    """Record a privacy-safe audit event (never stores confidential personal narratives)."""
    entry = AuditLog(
        actor_user_id=actor.id if actor else None,
        actor_role=actor.role if actor else "ANONYMOUS",
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        case_id=case_id,
        outcome=outcome,
        safe_metadata_json=safe_metadata or {},
    )
    db.add(entry)


def verify_case_access(db: Session, user: User, case: Case) -> str:
    """
    Enforces strict case-level access control:
    - Client owns their own case -> 'OWNER'
    - Lawyer ONLY gets access if an active AccessPermission exists for this case -> permission_type
    - Otherwise raises 403 and logs DENIED audit event.
    """
    if user.role == "CLIENT" and case.client_user_id == user.id:
        return "OWNER"
    if user.role == "ADMIN":
        return "ADMIN"
    if user.role == "LAWYER":
        perm = (
            db.query(AccessPermission)
            .filter(
                AccessPermission.case_id == case.id,
                AccessPermission.grantee_user_id == user.id,
                AccessPermission.is_active.is_(True),
                AccessPermission.document_id.is_(None),
            )
            .first()
        )
        if perm:
            return perm.permission_type

    record_audit_event(
        db,
        actor=user,
        action="UNAUTHORIZED_CASE_ACCESS_ATTEMPT",
        resource_type="Case",
        resource_id=case.id,
        case_id=case.id,
        outcome="DENIED",
    )
    db.commit()
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have active client-authorised permission to access this case.",
    )


def verify_document_access(db: Session, user: User, doc: Document) -> bool:
    """
    Enforces strict document-level access control:
    - A lawyer NEVER automatically gains access to all client documents.
    - Explicit active DOCUMENT_READ AccessPermission for this specific document_id is required.
    """
    if doc.owner_user_id == user.id or user.role == "ADMIN":
        return True

    if user.role == "LAWYER":
        perm = (
            db.query(AccessPermission)
            .filter(
                AccessPermission.document_id == doc.id,
                AccessPermission.grantee_user_id == user.id,
                AccessPermission.permission_type == "DOCUMENT_READ",
                AccessPermission.is_active.is_(True),
            )
            .first()
        )
        if perm:
            return True

    record_audit_event(
        db,
        actor=user,
        action="UNAUTHORIZED_DOCUMENT_ACCESS_ATTEMPT",
        resource_type="Document",
        resource_id=doc.id,
        case_id=doc.case_id,
        outcome="DENIED",
    )
    db.commit()
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Client has not granted explicit permission to view or download this document.",
    )
