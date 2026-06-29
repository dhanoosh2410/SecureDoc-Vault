# Cost Notes

This project is designed to be cost-conscious, but AWS can still charge you.

Potential cost sources:

- EC2 running time
- RDS running time and storage
- S3 storage
- CloudTrail S3 log storage
- Data transfer

Cost-control choices in this project:

- No NAT Gateway is used.
- EC2 defaults to t3.micro.
- RDS defaults to db.t3.micro.
- S3 buckets use force_destroy for easier cleanup.

For a portfolio demo, create the infrastructure, take screenshots, test it, and destroy it when done.
