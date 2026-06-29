output "ec2_public_ip" {
  description = "Public IP of backend EC2 instance."
  value       = aws_instance.backend.public_ip
}

output "ec2_public_dns" {
  description = "Public DNS of backend EC2 instance."
  value       = aws_instance.backend.public_dns
}

output "rds_endpoint" {
  description = "RDS PostgreSQL endpoint."
  value       = aws_db_instance.postgres.address
}

output "s3_documents_bucket" {
  description = "Private S3 bucket for uploaded documents."
  value       = aws_s3_bucket.documents.bucket
}

output "cloudtrail_bucket" {
  description = "Private S3 bucket for CloudTrail logs."
  value       = aws_s3_bucket.cloudtrail_logs.bucket
}
