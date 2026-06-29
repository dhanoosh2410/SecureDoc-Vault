from sqlalchemy.orm import Session
from app.database import SessionLocal, Base, engine
from app.models import AuditLog, DownloadEvent, FileRecord, User
from app.security import hash_password


def upsert_user(db: Session, full_name: str, email: str, password: str, role: str, department: str):
    user = db.query(User).filter(User.email == email).first()
    if user:
        return user
    user = User(
        full_name=full_name,
        email=email,
        password_hash=hash_password(password),
        role=role,
        department=department,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        admin = upsert_user(db, "Admin User", "admin@example.com", "AdminPass123!", "admin", "IT")
        manager = upsert_user(db, "Finance Manager", "manager@example.com", "ManagerPass123!", "manager", "Finance")
        employee = upsert_user(db, "Employee User", "employee@example.com", "EmployeePass123!", "employee", "Finance")

        if db.query(FileRecord).count() == 0:
            sample_files = [
                FileRecord(uploaded_by=admin.user_id, original_filename="cloud-security-checklist.pdf", s3_object_key="seed/cloud-security-checklist.pdf", file_type="application/pdf", file_size=240000, classification="Confidential", department="IT"),
                FileRecord(uploaded_by=manager.user_id, original_filename="finance-invoice-april.xlsx", s3_object_key="seed/finance-invoice-april.xlsx", file_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", file_size=180000, classification="Internal", department="Finance"),
                FileRecord(uploaded_by=employee.user_id, original_filename="claim-form.pdf", s3_object_key="seed/claim-form.pdf", file_type="application/pdf", file_size=90000, classification="Internal", department="Finance"),
            ]
            db.add_all(sample_files)
            db.commit()

        if db.query(AuditLog).count() == 0:
            db.add_all([
                AuditLog(user_id=admin.user_id, action="LOGIN_SUCCESS", resource_type="auth", details="seed"),
                AuditLog(user_id=manager.user_id, action="FILE_UPLOADED", resource_type="file", resource_id="2", details="seed"),
                AuditLog(user_id=employee.user_id, action="ACCESS_DENIED", resource_type="file", resource_id="1", details="seed"),
            ])
            db.commit()

        print("Seed complete.")
        print("admin@example.com / AdminPass123!")
        print("manager@example.com / ManagerPass123!")
        print("employee@example.com / EmployeePass123!")
    finally:
        db.close()
