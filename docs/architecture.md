# Architecture

SecureDoc Vault uses a simple but realistic AWS architecture.

## Components

- React frontend
- FastAPI backend
- RDS PostgreSQL database
- Private S3 bucket for documents
- IAM role attached to EC2
- CloudTrail for AWS API auditing
- CloudWatch log group for backend logging

## Data flow

1. User logs into frontend.
2. Frontend sends JWT-authenticated requests to FastAPI backend.
3. Backend validates role and department access.
4. File uploads are stored in S3.
5. File metadata and audit events are stored in PostgreSQL.
6. Downloads are served using temporary pre-signed S3 URLs.

## Security boundary

- EC2 is public-facing.
- RDS is private and only accepts PostgreSQL traffic from EC2 security group.
- S3 bucket blocks public access.
- EC2 does not need AWS access keys because it uses an IAM instance role.
