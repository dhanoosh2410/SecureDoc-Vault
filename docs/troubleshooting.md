# Troubleshooting

## Backend cannot connect to RDS

Check:

- RDS security group allows 5432 from EC2 security group.
- RDS is in the same VPC.
- Backend `.env` has correct RDS endpoint and password.
- RDS status is `available`.

From EC2:

```bash
psql -h <rds_endpoint> -U <db_user> -d securedocdb
```

## S3 upload fails

Check:

- EC2 has the IAM instance profile attached.
- IAM policy allows PutObject/GetObject/DeleteObject on the document bucket.
- `S3_BUCKET_NAME` is correct.
- `USE_LOCAL_STORAGE=false` on EC2.

## Frontend cannot call API

Check:

- `VITE_API_BASE_URL` points to backend URL.
- Backend CORS allows the frontend URL.
- EC2 security group allows port 80.
- Nginx is running.

```bash
sudo systemctl status nginx
sudo systemctl status securedoc-api
```

## Terraform apply fails due to key path

Create key first:

```bash
bash scripts/create_ssh_key.sh
```

Then confirm `public_key_path` in `terraform.tfvars`.

## AWS charges

Destroy resources after testing:

```bash
terraform destroy
```
