-- Storage usage by department
SELECT
    department,
    COUNT(*) AS file_count,
    ROUND(SUM(file_size) / 1024.0 / 1024.0, 2) AS total_mb
FROM files
WHERE status != 'Deleted'
GROUP BY department
ORDER BY total_mb DESC;

-- Most downloaded files
SELECT
    f.file_id,
    f.original_filename,
    COUNT(d.download_id) AS download_count
FROM files f
LEFT JOIN download_events d ON f.file_id = d.file_id
WHERE f.status != 'Deleted'
GROUP BY f.file_id, f.original_filename
ORDER BY download_count DESC;

-- Users with most access-denied events
SELECT
    u.email,
    COUNT(a.audit_id) AS denied_count
FROM audit_logs a
JOIN users u ON a.user_id = u.user_id
WHERE a.action = 'ACCESS_DENIED'
GROUP BY u.email
ORDER BY denied_count DESC;

-- Confidential files accessed in the last 30 days
SELECT
    f.original_filename,
    f.classification,
    u.email AS downloaded_by,
    d.download_time
FROM download_events d
JOIN files f ON f.file_id = d.file_id
JOIN users u ON u.user_id = d.downloaded_by
WHERE f.classification IN ('Confidential', 'Restricted')
  AND d.download_time >= NOW() - INTERVAL '30 days'
ORDER BY d.download_time DESC;
