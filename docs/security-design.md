# Security Design

## Authentication

The backend uses JWT authentication. Passwords are hashed with bcrypt before storage.

## Authorisation

Roles:

- Admin: view all files, delete files, read audit logs.
- Manager: view files from own department, upload up to Confidential classification.
- Employee: view own files, upload Public/Internal files.

## Storage security

- S3 bucket is private.
- S3 public access block is enabled.
- Files are retrieved using pre-signed URLs.
- S3 server-side encryption is enabled.

## Database security

- RDS is private.
- RDS is encrypted.
- RDS security group only allows traffic from EC2 security group.
- Application queries use SQLAlchemy parameterization.

## IAM security

- EC2 uses an IAM role.
- IAM policy only allows access to the specific document bucket.
- No AWS keys are stored in source code.

## Audit logging

Application writes audit logs for:

- Login success
- Login failure
- File upload
- File download
- File delete
- Access denied
- User registration
