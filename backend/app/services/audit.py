from fastapi import Request
from sqlalchemy.orm import Session
from app.models import AuditLog, User


def get_client_ip(request: Request) -> str | None:
    forwarded_for = request.headers.get("x-forwarded-for")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()
    if request.client:
        return request.client.host
    return None


def write_audit_log(
    db: Session,
    action: str,
    request: Request | None = None,
    user: User | None = None,
    resource_type: str | None = None,
    resource_id: str | int | None = None,
    details: str | None = None,
) -> AuditLog:
    log = AuditLog(
        user_id=user.user_id if user else None,
        action=action,
        resource_type=resource_type,
        resource_id=str(resource_id) if resource_id is not None else None,
        ip_address=get_client_ip(request) if request else None,
        user_agent=request.headers.get("user-agent") if request else None,
        details=details,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log
