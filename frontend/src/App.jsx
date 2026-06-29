import { useEffect, useState } from 'react';
import { api, clearToken, setToken } from './api.js';

const tabs = ['Dashboard', 'Files', 'Upload', 'Reports', 'Audit Logs'];

function Login({ onLogin }) {
  const [email, setEmail] = useState('admin@example.com');
  const [password, setPassword] = useState('AdminPass123!');
  const [error, setError] = useState('');

  async function handleSubmit(event) {
    event.preventDefault();
    setError('');
    try {
      const result = await api.login(email, password);
      setToken(result.access_token);
      onLogin(result.user);
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <main className="login-page">
      <section className="login-card">
        <p className="eyebrow">AWS + SQL + Secure App Project</p>
        <h1>SecureDoc Vault</h1>
        <p className="muted">Secure document storage with S3, RDS PostgreSQL, IAM, audit logs and SQL reports.</p>
        <form onSubmit={handleSubmit}>
          <label>Email</label>
          <input value={email} onChange={(e) => setEmail(e.target.value)} />
          <label>Password</label>
          <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
          {error && <p className="error">{error}</p>}
          <button type="submit">Login</button>
        </form>
        <div className="demo-users">
          <strong>Demo users</strong>
          <span>admin@example.com / AdminPass123!</span>
          <span>manager@example.com / ManagerPass123!</span>
          <span>employee@example.com / EmployeePass123!</span>
        </div>
      </section>
    </main>
  );
}

function Header({ user, activeTab, setActiveTab, onLogout }) {
  return (
    <header className="topbar">
      <div>
        <h2>SecureDoc Vault</h2>
        <p>{user.full_name} · {user.role} · {user.department}</p>
      </div>
      <nav>
        {tabs.map((tab) => (
          <button key={tab} className={activeTab === tab ? 'active' : ''} onClick={() => setActiveTab(tab)}>
            {tab}
          </button>
        ))}
        <button onClick={onLogout}>Logout</button>
      </nav>
    </header>
  );
}

function Dashboard({ files, reports }) {
  const totalBytes = files.reduce((sum, file) => sum + file.file_size, 0);
  const confidentialCount = files.filter((file) => ['Confidential', 'Restricted'].includes(file.classification)).length;

  return (
    <section>
      <div className="grid cards">
        <div className="card"><span>Total Files</span><strong>{files.length}</strong></div>
        <div className="card"><span>Total Storage</span><strong>{(totalBytes / 1024 / 1024).toFixed(2)} MB</strong></div>
        <div className="card"><span>Confidential / Restricted</span><strong>{confidentialCount}</strong></div>
        <div className="card"><span>Departments</span><strong>{reports.storage.length}</strong></div>
      </div>
      <div className="panel">
        <h3>Storage by department</h3>
        <Table rows={reports.storage} />
      </div>
    </section>
  );
}

function Files({ files, reload }) {
  const [error, setError] = useState('');

  async function download(file) {
    setError('');
    try {
      const result = await api.downloadFile(file.file_id);
      window.open(result.download_url, '_blank');
    } catch (err) {
      setError(err.message);
    }
  }

  async function remove(file) {
    setError('');
    try {
      await api.deleteFile(file.file_id);
      reload();
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <section className="panel">
      <h3>Files</h3>
      {error && <p className="error">{error}</p>}
      <table>
        <thead>
          <tr>
            <th>Name</th><th>Classification</th><th>Department</th><th>Size</th><th>Uploaded</th><th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {files.map((file) => (
            <tr key={file.file_id}>
              <td>{file.original_filename}</td>
              <td>{file.classification}</td>
              <td>{file.department}</td>
              <td>{(file.file_size / 1024).toFixed(1)} KB</td>
              <td>{new Date(file.uploaded_at).toLocaleString()}</td>
              <td className="actions">
                <button onClick={() => download(file)}>Download</button>
                <button onClick={() => remove(file)}>Delete</button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}

function Upload({ reload }) {
  const [file, setFile] = useState(null);
  const [classification, setClassification] = useState('Internal');
  const [department, setDepartment] = useState('Finance');
  const [message, setMessage] = useState('');

  async function handleSubmit(event) {
    event.preventDefault();
    setMessage('');
    if (!file) {
      setMessage('Select a file first.');
      return;
    }
    const formData = new FormData();
    formData.append('file', file);
    formData.append('classification', classification);
    formData.append('department', department);
    try {
      await api.uploadFile(formData);
      setMessage('File uploaded successfully.');
      setFile(null);
      reload();
    } catch (err) {
      setMessage(err.message);
    }
  }

  return (
    <section className="panel form-panel">
      <h3>Upload file</h3>
      <form onSubmit={handleSubmit}>
        <label>File</label>
        <input type="file" onChange={(e) => setFile(e.target.files[0])} />
        <label>Classification</label>
        <select value={classification} onChange={(e) => setClassification(e.target.value)}>
          <option>Public</option>
          <option>Internal</option>
          <option>Confidential</option>
          <option>Restricted</option>
        </select>
        <label>Department</label>
        <input value={department} onChange={(e) => setDepartment(e.target.value)} />
        {message && <p className={message.includes('success') ? 'success' : 'error'}>{message}</p>}
        <button type="submit">Upload</button>
      </form>
    </section>
  );
}

function Reports({ reports }) {
  return (
    <section className="reports">
      <div className="panel"><h3>Storage by department</h3><Table rows={reports.storage} /></div>
      <div className="panel"><h3>Most downloaded files</h3><Table rows={reports.downloads} /></div>
      <div className="panel"><h3>Confidential access</h3><Table rows={reports.confidential} /></div>
      <div className="panel"><h3>Access denied users</h3><Table rows={reports.denied} /></div>
    </section>
  );
}

function AuditLogs({ logs }) {
  return (
    <section className="panel">
      <h3>Audit logs</h3>
      <Table rows={logs} />
    </section>
  );
}

function Table({ rows }) {
  if (!rows || rows.length === 0) return <p className="muted">No data.</p>;
  const columns = Object.keys(rows[0]);
  return (
    <table>
      <thead>
        <tr>{columns.map((col) => <th key={col}>{col}</th>)}</tr>
      </thead>
      <tbody>
        {rows.map((row, index) => (
          <tr key={index}>{columns.map((col) => <td key={col}>{String(row[col] ?? '')}</td>)}</tr>
        ))}
      </tbody>
    </table>
  );
}

export default function App() {
  const [user, setUser] = useState(null);
  const [activeTab, setActiveTab] = useState('Dashboard');
  const [files, setFiles] = useState([]);
  const [logs, setLogs] = useState([]);
  const [reports, setReports] = useState({ storage: [], downloads: [], confidential: [], denied: [] });
  const [error, setError] = useState('');

  async function loadData() {
    setError('');
    try {
      const [filesResult, storage, downloads, confidential] = await Promise.all([
        api.files(),
        api.storageByDepartment(),
        api.mostDownloaded(),
        api.confidentialAccess(),
      ]);
      setFiles(filesResult);
      let denied = [];
      let audit = [];
      if (user?.role === 'admin') {
        denied = await api.accessDeniedUsers();
        audit = await api.auditLogs();
      }
      setReports({ storage, downloads, confidential, denied });
      setLogs(audit);
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    api.me().then(setUser).catch(() => clearToken());
  }, []);

  useEffect(() => {
    if (user) loadData();
  }, [user]);

  if (!user) return <Login onLogin={setUser} />;

  function logout() {
    clearToken();
    setUser(null);
  }

  return (
    <div>
      <Header user={user} activeTab={activeTab} setActiveTab={setActiveTab} onLogout={logout} />
      <main className="container">
        {error && <p className="error">{error}</p>}
        {activeTab === 'Dashboard' && <Dashboard files={files} reports={reports} />}
        {activeTab === 'Files' && <Files files={files} reload={loadData} />}
        {activeTab === 'Upload' && <Upload reload={loadData} />}
        {activeTab === 'Reports' && <Reports reports={reports} />}
        {activeTab === 'Audit Logs' && <AuditLogs logs={logs} />}
      </main>
    </div>
  );
}
