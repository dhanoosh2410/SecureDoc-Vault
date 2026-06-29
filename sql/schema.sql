CREATE TABLE IF NOT EXISTS users (
    user_id SERIAL PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(30) NOT NULL DEFAULT 'employee',
    department VARCHAR(80) NOT NULL DEFAULT 'General',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS files (
    file_id SERIAL PRIMARY KEY,
    uploaded_by INTEGER NOT NULL REFERENCES users(user_id),
    original_filename VARCHAR(255) NOT NULL,
    s3_object_key VARCHAR(500) NOT NULL,
    file_type VARCHAR(100) NOT NULL,
    file_size BIGINT NOT NULL,
    classification VARCHAR(30) NOT NULL DEFAULT 'Internal',
    department VARCHAR(80) NOT NULL DEFAULT 'General',
    status VARCHAR(30) NOT NULL DEFAULT 'Available',
    uploaded_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS audit_logs (
    audit_id SERIAL PRIMARY KEY,
    user_id INTEGER NULL REFERENCES users(user_id),
    action VARCHAR(80) NOT NULL,
    resource_type VARCHAR(80),
    resource_id VARCHAR(80),
    ip_address VARCHAR(80),
    user_agent VARCHAR(255),
    details TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS download_events (
    download_id SERIAL PRIMARY KEY,
    file_id INTEGER NOT NULL REFERENCES files(file_id),
    downloaded_by INTEGER NOT NULL REFERENCES users(user_id),
    download_time TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    ip_address VARCHAR(80)
);
