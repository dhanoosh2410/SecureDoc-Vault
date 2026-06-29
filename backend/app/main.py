from pathlib import Path
from fastapi import Depends, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sqlalchemy import func, text
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import Base, engine, get_db
from app.models import AuditLog, DownloadEvent, FileRecord, User
from app.permissions import can_delete_file, can_upload_classification, can_view_file
from app.schemas import AuditLogOut, DownloadUrlOut, FileOut, LoginRequest, TokenResponse, UserCreate, UserOut
from app.security import create_access_token, get_current_user, hash_password, require_roles, verify_password
from app.services.audit import get_client_ip, write_audit_log
from app.services.storage import storage_service

settings = get_settings()
app = FastAPI(title=settings.app_name, version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health():
    return {"status": "ok", "service": settings.app_name}


@app.post("/auth/register", response_model=UserOut)
def register(payload: UserCreate, request: Request, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=409, detail="Email is already registered")

    allowed_roles = {"admin", "manager", "employee"}
    requested_role = payload.role.lower()
    if requested_role not in allowed_roles:
        raise HTTPException(status_code=400, detail="Invalid role")

    # Security note: only the first registered user may choose a privileged role.
    # After that, self-registration always creates an employee account.
    # Admin-created user management can be added later as a separate endpoint.
    user_count = db.query(User).count()
    role = requested_role if user_count == 0 else "employee"

    user = User(
        full_name=payload.full_name,
        email=str(payload.email).lower(),
        password_hash=hash_password(payload.password),
        role=role,
        department=payload.department,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    write_audit_log(db, "USER_REGISTERED", request=request, user=user, resource_type="user", resource_id=user.user_id)
    return user


@app.post("/auth/login", response_model=TokenResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == str(payload.email).lower()).first()
    if not user or not verify_password(payload.password, user.password_hash):
        write_audit_log(db, "LOGIN_FAILED", request=request, details=f"email={payload.email}")
        raise HTTPException(status_code=401, detail="Invalid email or password")

    if not user.is_active:
        write_audit_log(db, "LOGIN_BLOCKED", request=request, user=user)
        raise HTTPException(status_code=403, detail="User is inactive")

    token = create_access_token(subject=user.email)
    write_audit_log(db, "LOGIN_SUCCESS", request=request, user=user)
    return TokenResponse(access_token=token, user=user)


@app.get("/users/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    return current_user


@app.get("/users", response_model=list[UserOut])
def list_users(_: User = Depends(require_roles("admin")), db: Session = Depends(get_db)):
    return db.query(User).order_by(User.created_at.desc()).all()


@app.post("/files/upload", response_model=FileOut)
async def upload_file(
    request: Request,
    file: UploadFile = File(...),
    classification: str = Form("Internal"),
    department: str = Form("General"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    classification = classification.capitalize()
    valid_classifications = {"Public", "Internal", "Confidential", "Restricted"}
    if classification not in valid_classifications:
        raise HTTPException(status_code=400, detail="Invalid classification")

    if not can_upload_classification(current_user, classification):
        write_audit_log(db, "ACCESS_DENIED", request=request, user=current_user, resource_type="file", details="Upload classification not allowed")
        raise HTTPException(status_code=403, detail="You are not allowed to upload files with this classification")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    max_bytes = settings.max_upload_mb * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(status_code=400, detail=f"File exceeds {settings.max_upload_mb}MB limit")

    object_key = storage_service.upload_file(current_user.user_id, file, content)
    record = FileRecord(
        uploaded_by=current_user.user_id,
        original_filename=file.filename or "uploaded-file",
        s3_object_key=object_key,
        file_type=file.content_type or "application/octet-stream",
        file_size=len(content),
        classification=classification,
        department=department or current_user.department,
        status="Available",
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    write_audit_log(db, "FILE_UPLOADED", request=request, user=current_user, resource_type="file", resource_id=record.file_id)
    return record


@app.get("/files", response_model=list[FileOut])
def list_files(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(FileRecord).filter(FileRecord.status != "Deleted")
    if current_user.role == "admin":
        pass
    elif current_user.role == "manager":
        query = query.filter(FileRecord.department == current_user.department)
    else:
        query = query.filter(FileRecord.uploaded_by == current_user.user_id)
    return query.order_by(FileRecord.uploaded_at.desc()).all()


@app.get("/files/{file_id}", response_model=FileOut)
def get_file(file_id: int, request: Request, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    record = db.query(FileRecord).filter(FileRecord.file_id == file_id, FileRecord.status != "Deleted").first()
    if not record:
        raise HTTPException(status_code=404, detail="File not found")
    if not can_view_file(current_user, record):
        write_audit_log(db, "ACCESS_DENIED", request=request, user=current_user, resource_type="file", resource_id=file_id)
        raise HTTPException(status_code=403, detail="Access denied")
    return record


@app.get("/files/{file_id}/download", response_model=DownloadUrlOut)
def create_download_url(file_id: int, request: Request, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    record = db.query(FileRecord).filter(FileRecord.file_id == file_id, FileRecord.status != "Deleted").first()
    if not record:
        raise HTTPException(status_code=404, detail="File not found")
    if not can_view_file(current_user, record):
        write_audit_log(db, "ACCESS_DENIED", request=request, user=current_user, resource_type="file", resource_id=file_id)
        raise HTTPException(status_code=403, detail="Access denied")

    expires_in = 300
    url = storage_service.generate_download_url(record.s3_object_key, expires_in=expires_in)
    if url.startswith("/"):
        url = str(request.base_url).rstrip("/") + url
    download = DownloadEvent(file_id=record.file_id, downloaded_by=current_user.user_id, ip_address=get_client_ip(request))
    db.add(download)
    db.commit()
    write_audit_log(db, "FILE_DOWNLOADED", request=request, user=current_user, resource_type="file", resource_id=file_id)
    return DownloadUrlOut(file_id=file_id, download_url=url, expires_in_seconds=expires_in)


@app.get("/files/raw/{object_key:path}")
def local_raw_download(object_key: str):
    if not settings.use_local_storage:
        raise HTTPException(status_code=404, detail="Local downloads are disabled")
    local_path = Path(settings.local_storage_dir) / object_key
    if not local_path.exists():
        raise HTTPException(status_code=404, detail="Local file not found")
    return FileResponse(local_path)


@app.delete("/files/{file_id}")
def delete_file(file_id: int, request: Request, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    record = db.query(FileRecord).filter(FileRecord.file_id == file_id, FileRecord.status != "Deleted").first()
    if not record:
        raise HTTPException(status_code=404, detail="File not found")
    if not can_delete_file(current_user, record):
        write_audit_log(db, "ACCESS_DENIED", request=request, user=current_user, resource_type="file", resource_id=file_id)
        raise HTTPException(status_code=403, detail="You are not allowed to delete this file")

    storage_service.delete_file(record.s3_object_key)
    record.status = "Deleted"
    db.commit()
    write_audit_log(db, "FILE_DELETED", request=request, user=current_user, resource_type="file", resource_id=file_id)
    return {"message": "File deleted"}


@app.get("/audit-logs", response_model=list[AuditLogOut])
def audit_logs(_: User = Depends(require_roles("admin")), db: Session = Depends(get_db), limit: int = 100):
    limit = min(limit, 500)
    return db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit).all()


@app.get("/reports/storage-by-department")
def storage_by_department(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(
        FileRecord.department.label("department"),
        func.count(FileRecord.file_id).label("file_count"),
        func.coalesce(func.sum(FileRecord.file_size), 0).label("total_bytes"),
    ).filter(FileRecord.status != "Deleted")

    if current_user.role == "manager":
        query = query.filter(FileRecord.department == current_user.department)
    elif current_user.role == "employee":
        query = query.filter(FileRecord.uploaded_by == current_user.user_id)

    rows = query.group_by(FileRecord.department).order_by(func.sum(FileRecord.file_size).desc()).all()
    return [{"department": r.department, "file_count": r.file_count, "total_mb": round((r.total_bytes or 0) / 1024 / 1024, 2)} for r in rows]


@app.get("/reports/most-downloaded-files")
def most_downloaded_files(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(
        FileRecord.file_id,
        FileRecord.original_filename,
        FileRecord.department,
        FileRecord.classification,
        func.count(DownloadEvent.download_id).label("download_count"),
    ).outerjoin(DownloadEvent, DownloadEvent.file_id == FileRecord.file_id).filter(FileRecord.status != "Deleted")

    if current_user.role == "manager":
        query = query.filter(FileRecord.department == current_user.department)
    elif current_user.role == "employee":
        query = query.filter(FileRecord.uploaded_by == current_user.user_id)

    rows = query.group_by(FileRecord.file_id).order_by(func.count(DownloadEvent.download_id).desc()).limit(20).all()
    return [dict(r._mapping) for r in rows]


@app.get("/reports/access-denied-users")
def access_denied_users(_: User = Depends(require_roles("admin")), db: Session = Depends(get_db)):
    rows = db.query(
        User.email,
        func.count(AuditLog.audit_id).label("denied_count"),
    ).join(AuditLog, AuditLog.user_id == User.user_id).filter(AuditLog.action == "ACCESS_DENIED").group_by(User.email).order_by(func.count(AuditLog.audit_id).desc()).all()
    return [dict(r._mapping) for r in rows]


@app.get("/reports/confidential-access")
def confidential_access(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    sql = text("""
        SELECT
            f.file_id,
            f.original_filename,
            f.classification,
            f.department,
            u.email AS downloaded_by,
            d.download_time
        FROM download_events d
        JOIN files f ON f.file_id = d.file_id
        JOIN users u ON u.user_id = d.downloaded_by
        WHERE f.classification IN ('Confidential', 'Restricted')
          AND d.download_time >= NOW() - INTERVAL '30 days'
        ORDER BY d.download_time DESC
        LIMIT 50
    """)
    rows = db.execute(sql).mappings().all()

    if current_user.role == "admin":
        return [dict(row) for row in rows]
    if current_user.role == "manager":
        return [dict(row) for row in rows if row["department"] == current_user.department]
    return [dict(row) for row in rows if row["downloaded_by"] == current_user.email]
