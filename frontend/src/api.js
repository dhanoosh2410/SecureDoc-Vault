const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

export function getToken() {
  return localStorage.getItem('securedoc_token');
}

export function setToken(token) {
  localStorage.setItem('securedoc_token', token);
}

export function clearToken() {
  localStorage.removeItem('securedoc_token');
}

async function request(path, options = {}) {
  const headers = options.headers || {};
  const token = getToken();

  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });

  const contentType = response.headers.get('content-type') || '';
  const data = contentType.includes('application/json') ? await response.json() : await response.text();

  if (!response.ok) {
    const message = typeof data === 'object' ? data.detail || 'Request failed' : data;
    throw new Error(message);
  }

  return data;
}

export const api = {
  login: (email, password) => request('/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password }),
  }),
  me: () => request('/users/me'),
  users: () => request('/users'),
  files: () => request('/files'),
  uploadFile: (formData) => request('/files/upload', {
    method: 'POST',
    body: formData,
  }),
  downloadFile: (fileId) => request(`/files/${fileId}/download`),
  deleteFile: (fileId) => request(`/files/${fileId}`, { method: 'DELETE' }),
  auditLogs: () => request('/audit-logs'),
  storageByDepartment: () => request('/reports/storage-by-department'),
  mostDownloaded: () => request('/reports/most-downloaded-files'),
  accessDeniedUsers: () => request('/reports/access-denied-users'),
  confidentialAccess: () => request('/reports/confidential-access'),
};
