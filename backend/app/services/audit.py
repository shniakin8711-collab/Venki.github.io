from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models import AuditLog


def audit(
    db: Session,
    *,
    action: str,
    user_id: int | None = None,
    tenant_id: int | None = None,
    entity_type: str | None = None,
    entity_id: int | None = None,
    meta: str | None = None,
) -> None:
    db.add(
        AuditLog(
            tenant_id=tenant_id,
            user_id=user_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            meta=meta,
            created_at=datetime.now(timezone.utc),
        )
    )
    db.commit()
