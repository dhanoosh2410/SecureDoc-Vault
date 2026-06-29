CREATE INDEX IF NOT EXISTS idx_files_uploaded_by ON files(uploaded_by);
CREATE INDEX IF NOT EXISTS idx_files_department ON files(department);
CREATE INDEX IF NOT EXISTS idx_files_classification ON files(classification);
CREATE INDEX IF NOT EXISTS idx_audit_action ON audit_logs(action);
CREATE INDEX IF NOT EXISTS idx_audit_user_id ON audit_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_download_file_id ON download_events(file_id);
CREATE INDEX IF NOT EXISTS idx_download_downloaded_by ON download_events(downloaded_by);
