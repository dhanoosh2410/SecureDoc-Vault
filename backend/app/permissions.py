from app.models import User, FileRecord


def can_view_file(user: User, file_record: FileRecord) -> bool:
    if user.role == "admin":
        return True
    if user.role == "manager":
        return file_record.department == user.department
    return file_record.uploaded_by == user.user_id


def can_upload_classification(user: User, classification: str) -> bool:
    classification = classification.lower()
    if user.role == "admin":
        return True
    if user.role == "manager":
        return classification in {"public", "internal", "confidential"}
    return classification in {"public", "internal"}


def can_delete_file(user: User, file_record: FileRecord) -> bool:
    if user.role == "admin":
        return True
    if user.role == "manager" and file_record.department == user.department:
        return file_record.classification.lower() in {"public", "internal"}
    return False
