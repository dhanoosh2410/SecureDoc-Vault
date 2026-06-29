# Deployment Guide

## 1. Create SSH key

```bash
bash scripts/create_ssh_key.sh
```

## 2. Configure Terraform variables

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
```

Edit:

```text
my_ip
public_key_path
db_username
db_password
```

## 3. Apply Terraform

```bash
terraform init
terraform fmt
terraform validate
terraform plan
terraform apply
```

Save the outputs:

```text
ec2_public_ip
rds_endpoint
s3_documents_bucket
```

## 4. Deploy backend to EC2

From project root:

```bash
bash scripts/deploy_backend_to_ec2.sh <ec2_public_ip> ~/.ssh/securedoc-vault <rds_endpoint> <db_username> <s3_bucket_name>
```

Example:

```bash
bash scripts/deploy_backend_to_ec2.sh 13.250.10.10 ~/.ssh/securedoc-vault securedoc-vault-postgres.xxxxx.ap-southeast-1.rds.amazonaws.com securedoc_admin securedoc-vault-documents-abcd1234
```

## 5. Test backend

```text
http://<ec2_public_ip>/health
```

## 6. Run frontend locally against AWS backend

Create `frontend/.env`:

```env
VITE_API_BASE_URL=http://<ec2_public_ip>
```

Then:

```bash
cd frontend
npm install
npm run dev
```

## 7. Cleanup

```bash
cd terraform
terraform destroy
```
