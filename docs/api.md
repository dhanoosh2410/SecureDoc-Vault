# API Summary

## Auth

- `POST /auth/register`
- `POST /auth/login`
- `GET /users/me`

## Files

- `POST /files/upload`
- `GET /files`
- `GET /files/{file_id}`
- `GET /files/{file_id}/download`
- `DELETE /files/{file_id}`

## Audit

- `GET /audit-logs` admin only

## Reports

- `GET /reports/storage-by-department`
- `GET /reports/most-downloaded-files`
- `GET /reports/access-denied-users` admin only
- `GET /reports/confidential-access`
