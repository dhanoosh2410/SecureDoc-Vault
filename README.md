# SecureDoc Vault

SecureDoc Vault is a practical AWS cloud-security engineering project. It is a secure document-management platform where users upload documents through a web application, metadata is stored in PostgreSQL, and files are stored privately in Amazon S3. Infrastructure is provisioned with Terraform.

## What this project demonstrates

- AWS infrastructure design using Terraform
- EC2 backend hosting
- RDS PostgreSQL for relational data and SQL reporting
- S3 private object storage with pre-signed download URLs
- IAM least-privilege role for EC2 access to S3
- VPC networking and security groups
- Application authentication and role-based access control
- Audit logging for file activity and access-denied events
- Practical SQL reporting
- CloudTrail and CloudWatch-ready logging design

## Architecture

```mermaid
flowchart LR
    User[User Browser] --> Frontend[React Frontend]
    Frontend --> Backend[FastAPI Backend on EC2]
    Backend --> RDS[(RDS PostgreSQL)]
    Backend --> S3[(Private S3 Bucket)]
    EC2Role[IAM Role for EC2] --> S3
    CloudTrail[CloudTrail] --> LogsS3[(Audit Logs S3 Bucket)]
    Backend --> CW[CloudWatch Logs]
```

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | React + Vite |
| Backend | Python FastAPI |
| Database | PostgreSQL / Amazon RDS PostgreSQL |
| Storage | Amazon S3 |
| Cloud | AWS EC2, RDS, S3, IAM, VPC, CloudTrail, CloudWatch |
| Infrastructure | Terraform |
| Local Dev | Docker Compose |

## Demo users

After running the seed script:

| Role | Email | Password |
|---|---|---|
| Admin | admin@example.com | AdminPass123! |
| Manager | manager@example.com | ManagerPass123! |
| Employee | employee@example.com | EmployeePass123! |

## Local quick start

### 1. Backend + database

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Start PostgreSQL locally using Docker:

```bash
cd ..
docker compose up -d postgres
```

Create tables and seed data:

```bash
cd backend
python scripts/init_db.py
python scripts/seed.py
```

Run API:

```bash
uvicorn app.main:app --reload
```

API docs:

```text
http://localhost:8000/docs
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend:

```text
http://localhost:5173
```

## Terraform deployment

Terraform files are in `terraform/`.

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
terraform init
terraform fmt
terraform validate
terraform plan
terraform apply
```

Do not commit:

```text
terraform.tfvars
*.tfstate
.terraform/
```

When finished testing:

```bash
terraform destroy
```

## Main application features

- User login with JWT
- Role-based access control
- File upload to S3
- File metadata stored in PostgreSQL
- Secure download using pre-signed S3 URLs
- Audit logs for login, upload, download, delete, and access denied
- SQL reports:
  - Storage by department
  - Most downloaded files
  - Confidential files accessed in the last 30 days
  - Users with most access-denied events

## Security design choices

- S3 bucket is private
- S3 Block Public Access enabled in Terraform
- Files are downloaded through temporary pre-signed URLs
- RDS is not publicly accessible
- RDS security group only allows PostgreSQL access from EC2 security group
- EC2 uses IAM role to access S3
- No AWS access keys required inside application code on EC2
- Passwords are hashed
- SQLAlchemy uses parameterized queries
- Audit logs are written for important security events

## Resume bullets

- Built and deployed a secure document-management platform using FastAPI, React, Terraform, AWS EC2, RDS PostgreSQL, and S3.
- Provisioned AWS infrastructure as code with Terraform, including VPC, subnets, EC2, private RDS, encrypted S3, IAM role, security groups, CloudTrail, and CloudWatch log group.
- Implemented role-based access control, private S3 file storage, pre-signed download URLs, audit logging, and SQL-based reporting.
- Secured infrastructure using least-privilege IAM, private database networking, restricted SSH access, S3 Block Public Access, encryption, and no hardcoded AWS credentials.

## Important cost note

This project can incur AWS charges. RDS, EC2, NAT gateways, CloudTrail log storage, and S3 storage can cost money. This Terraform setup avoids NAT gateways to reduce cost, but you should still destroy resources after testing.
