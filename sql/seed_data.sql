-- Prefer backend/scripts/seed.py for password hashing.
-- This file documents sample rows only and should not be used for production passwords.

INSERT INTO users (full_name, email, password_hash, role, department)
VALUES
('Admin User', 'admin@example.com', 'generated-by-seed-script', 'admin', 'IT'),
('Finance Manager', 'manager@example.com', 'generated-by-seed-script', 'manager', 'Finance'),
('Employee User', 'employee@example.com', 'generated-by-seed-script', 'employee', 'Finance')
ON CONFLICT (email) DO NOTHING;
