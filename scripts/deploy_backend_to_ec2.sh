#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -lt 5 ]; then
  echo "Usage: $0 <ec2_public_ip> <ssh_key_path> <rds_endpoint> <db_username> <s3_bucket_name>"
  echo "Example: $0 13.250.x.x ~/.ssh/securedoc-vault securedoc-vault-postgres.xxxx.ap-southeast-1.rds.amazonaws.com securedoc_admin securedoc-vault-documents-abcd1234"
  exit 1
fi

EC2_IP="$1"
SSH_KEY="$2"
RDS_ENDPOINT="$3"
DB_USER="$4"
S3_BUCKET="$5"

read -rsp "Enter RDS password: " DB_PASSWORD
echo
read -rsp "Enter JWT secret: " JWT_SECRET
echo

tar --exclude='.venv' --exclude='__pycache__' --exclude='local_storage' -czf /tmp/securedoc-backend.tar.gz -C backend .
scp -i "$SSH_KEY" -o StrictHostKeyChecking=no /tmp/securedoc-backend.tar.gz ubuntu@"$EC2_IP":/home/ubuntu/

ssh -i "$SSH_KEY" -o StrictHostKeyChecking=no ubuntu@"$EC2_IP" <<EOF
set -e
rm -rf /home/ubuntu/securedoc-backend
mkdir -p /home/ubuntu/securedoc-backend
tar -xzf /home/ubuntu/securedoc-backend.tar.gz -C /home/ubuntu/securedoc-backend
cd /home/ubuntu/securedoc-backend
python3 -m venv .venv
. .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
cat > .env <<ENV
APP_NAME=SecureDoc Vault
ENVIRONMENT=aws
API_CORS_ORIGINS=http://$EC2_IP,http://localhost:5173
DATABASE_URL=postgresql+psycopg://$DB_USER:$DB_PASSWORD@$RDS_ENDPOINT:5432/securedocdb
JWT_SECRET=$JWT_SECRET
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=120
AWS_REGION=ap-southeast-1
S3_BUCKET_NAME=$S3_BUCKET
USE_LOCAL_STORAGE=false
MAX_UPLOAD_MB=10
ENV
python scripts/init_db.py
python scripts/seed.py
sudo tee /etc/systemd/system/securedoc-api.service >/dev/null <<SERVICE
[Unit]
Description=SecureDoc Vault FastAPI
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/securedoc-backend
EnvironmentFile=/home/ubuntu/securedoc-backend/.env
ExecStart=/home/ubuntu/securedoc-backend/.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
SERVICE
sudo systemctl daemon-reload
sudo systemctl enable securedoc-api
sudo systemctl restart securedoc-api
sudo systemctl status securedoc-api --no-pager
EOF

echo "Backend deployed. API should be reachable at http://$EC2_IP/health"
