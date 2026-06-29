import os
from pathlib import Path
from uuid import uuid4
import boto3
from botocore.exceptions import ClientError
from fastapi import HTTPException, UploadFile

from app.config import get_settings

settings = get_settings()


def safe_filename(filename: str) -> str:
    return filename.replace("/", "_").replace("\\", "_").strip()


def build_object_key(user_id: int, original_filename: str) -> str:
    return f"documents/user-{user_id}/{uuid4().hex}-{safe_filename(original_filename)}"


class StorageService:
    def __init__(self):
        self.settings = settings
        self.s3 = boto3.client("s3", region_name=settings.aws_region)

    def upload_file(self, user_id: int, upload: UploadFile, content: bytes) -> str:
        object_key = build_object_key(user_id, upload.filename or "uploaded-file")

        if self.settings.use_local_storage or not self.settings.s3_bucket_name:
            local_root = Path(self.settings.local_storage_dir)
            local_path = local_root / object_key
            local_path.parent.mkdir(parents=True, exist_ok=True)
            local_path.write_bytes(content)
            return object_key

        try:
            self.s3.put_object(
                Bucket=self.settings.s3_bucket_name,
                Key=object_key,
                Body=content,
                ContentType=upload.content_type or "application/octet-stream",
                ServerSideEncryption="AES256",
            )
            return object_key
        except ClientError as exc:
            raise HTTPException(status_code=500, detail=f"S3 upload failed: {exc.response['Error']['Message']}")

    def generate_download_url(self, object_key: str, expires_in: int = 300) -> str:
        if self.settings.use_local_storage or not self.settings.s3_bucket_name:
            return f"/files/raw/{object_key}"

        try:
            return self.s3.generate_presigned_url(
                ClientMethod="get_object",
                Params={"Bucket": self.settings.s3_bucket_name, "Key": object_key},
                ExpiresIn=expires_in,
            )
        except ClientError as exc:
            raise HTTPException(status_code=500, detail=f"Could not generate download URL: {exc.response['Error']['Message']}")

    def delete_file(self, object_key: str) -> None:
        if self.settings.use_local_storage or not self.settings.s3_bucket_name:
            local_path = Path(self.settings.local_storage_dir) / object_key
            if local_path.exists():
                local_path.unlink()
            return

        try:
            self.s3.delete_object(Bucket=self.settings.s3_bucket_name, Key=object_key)
        except ClientError as exc:
            raise HTTPException(status_code=500, detail=f"S3 delete failed: {exc.response['Error']['Message']}")


storage_service = StorageService()
