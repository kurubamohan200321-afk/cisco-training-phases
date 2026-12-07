import { useEffect, useState } from 'react';
import { Activity, Bell, Network, Plus, Power, RefreshCw, Router, Search, ShieldCheck, Wifi } from 'lucide-react';

const blankDevice = { device_id: '', name: '', device_type: 'router', ip_address: '', status: 'online' };

async function api(path, options = {}) {
  const response = await fetch(`/api${path}`, {
    ...options,
    headers: { ...(options.body ? { 'Content-Type': 'application/json' } : {}), ...(options.headers || {}) },
  });
  const data = response.status === 204 ? null : await response.json();
  if (!response.ok) throw new Error(data?.detail || `Request failed (${response.status})`);
  return data;
}

export default function App() {
  const [devices, setDevices] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [summary, setSummary] = useState({ total_devices: 0, online_count: 0, offline_count: 0, device_types: [] });
  const [form, setForm] = useState(blankDevice);
  const [notice, setNotice] = useState('');
  const [busy, setBusy] = useState(false);

  async function load() {
    try {
      const [deviceRows, alertRows, totals] = await Promise.all([
        api('/devices'), api('/alerts'), api('/devices/summary'),
      ]);
      setDevices(deviceRows);
      setAlerts(alertRows);
      setSummary(totals);
    } catch (error) {
      setNotice(`Cannot reach NetPulse API: ${error.message}. Start FastAPI on port 8000.`);
    }
  }

  useEffect(() => { load(); }, []);

  async function register(event) {
    event.preventDefault();
    setBusy(true);
    setNotice('');
    try {
      await api('/devices', { method: 'POST', body: JSON.stringify(form) });
      setNotice(`${form.device_id} registered successfully.`);
      setForm(blankDevice);
      await load();
    } catch (error) {
      setNotice(error.message);
    } finally {
      setBusy(false);
    }
  }

  async function toggleStatus(device) {
    const status = device.status === 'online' ? 'offline' : 'online';
    try {
      await api(`/devices/${encodeURIComponent(device.device_id)}/status`, {
        method: 'PATCH', body: JSON.stringify({ status }),
      });
      setNotice(`${device.device_id} is now ${status}.`);
      await load();
    } catch (error) { setNotice(error.message); }
  }

  async function probe(device) {
    try {
      const result = await api(`/devices/${encodeURIComponent(device.device_id)}/probe`);
      setNotice(`${result.device_id}: ${result.reachable ? 'reachable' : 'unreachable'} (simulated check).`);
    } catch (error) { setNotice(error.message); }
  }

  return (
    <div className="shell">
      <header className="topbar">
        <div className="brand"><div className="brandmark"><Activity size={21} /></div>NetPulse <span className="muted">/ Network Ops</span></div>
        <div className="status-pill"><span className="dot" /> Persistent monitoring workspace</div>
      </header>
      <div className="eyebrow">Infrastructure visibility · Capstone Hands-on 2–4</div>
      <h1>Your network, at a glance.</h1>
      <p className="subtitle">Manage your routers, switches and servers. Track status changes, persistent inventory and offline alerts.</p>

      <section className="stats">
        <div className="stat"><div className="stat-label">Registered devices</div><div className="stat-value">{summary.total_devices}</div></div>
        <div className="stat"><div className="stat-label">Online devices</div><div className="stat-value">{summary.online_count}</div></div>
        <div className="stat"><div className="stat-label">Offline devices</div><div className="stat-value">{summary.offline_count}</div></div>
        <div className="stat"><div className="stat-label">Offline alerts</div><div className="stat-value">{alerts.length}</div></div>
      </section>

      {notice && <div className={`notice ${notice.startsWith('Cannot') || notice.includes('failed') || notice.includes('already') || notice.includes('not found') ? 'error' : ''}`}>{notice}</div>}

      <div className="content-grid">
        <section className="panel">
          <div className="panel-head"><h2><Network size={17} /> Device inventory</h2><button className="btn secondary" onClick={load} aria-label="Refresh"><RefreshCw size={14} /></button></div>
          {devices.length === 0 ? <div className="empty"><Router size={30} /><p>No devices registered yet.</p></div> : (
            <div className="table-wrap"><table><thead><tr><th>Device</th><th>IP address</th><th>Status</th><th>Actions</th></tr></thead>
              <tbody>{devices.map(device => <tr key={device.device_id}>
                <td><b>{device.name}</b><div className="muted">{device.device_id} · {device.device_type}</div></td>
                <td>{device.ip_address}</td><td><span className={`tag ${device.status}`}>{device.status}</span></td>
                <td><div className="actions"><button className="btn secondary small" onClick={() => probe(device)}><Search size={13} /> Probe</button><button className={`btn ${device.status === 'online' ? 'danger' : 'secondary'} small`} onClick={() => toggleStatus(device)}><Power size={13} /> {device.status === 'online' ? 'Set offline' : 'Set online'}</button></div></td>
              </tr>)}</tbody></table></div>
          )}
        </section>

        <section className="panel">
          <div className="panel-head"><h2><Plus size={17} /> Register a device</h2><span className="tag">POST /devices</span></div>
          <form onSubmit={register}>
            <div className="field"><label>Device ID</label><input required maxLength="40" placeholder="RTR-401" value={form.device_id} onChange={e => setForm({ ...form, device_id: e.target.value })} /></div>
            <div className="field"><label>Display name</label><input required maxLength="100" placeholder="Branch Router" value={form.name} onChange={e => setForm({ ...form, name: e.target.value })} /></div>
            <div className="row2">
              <div className="field"><label>Device type</label><select value={form.device_type} onChange={e => setForm({ ...form, device_type: e.target.value })}><option value="router">Router</option><option value="switch">Switch</option><option value="server">Server</option></select></div>
              <div className="field"><label>Initial status</label><select value={form.status} onChange={e => setForm({ ...form, status: e.target.value })}><option value="online">Online</option><option value="offline">Offline</option></select></div>
            </div>
            <div className="field"><label>IPv4 address</label><input required placeholder="192.168.10.41" value={form.ip_address} onChange={e => setForm({ ...form, ip_address: e.target.value })} /></div>
            <button className="btn full" disabled={busy}>{busy ? 'Registering…' : 'Register device'}</button>
          </form>
          <p className="muted">Duplicate IDs return 409. Invalid IPv4 addresses return 422.</p>
        </section>
      </div>

      <section className="panel" style={{ marginTop: 18 }}>
        <div className="panel-head"><h2><Bell size={17} /> Recent alerts</h2><span className="tag">GET /alerts</span></div>
        {alerts.length === 0 ? <div className="empty"><ShieldCheck size={28} /><p>All quiet. No offline transitions recorded.</p></div> : alerts.slice().reverse().map((alert, index) => (
          <div className="alert-card" key={`${alert.device_id}-${alert.timestamp}-${index}`}><strong>{alert.device_id} went offline</strong><p>{alert.message}</p><span className="muted">{new Date(alert.timestamp).toLocaleString()}</span></div>
        ))}
      </section>
      <div className="footer"><Wifi size={13} /> NetPulse · React + FastAPI + SQLite · Probes are simulated, not live network polling</div>
    </div>
  );
}
