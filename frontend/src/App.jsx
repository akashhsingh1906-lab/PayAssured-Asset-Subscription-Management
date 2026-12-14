import React, { useEffect, useMemo, useState } from 'react';

const API = (import.meta.env.VITE_API_URL || 'http://localhost:8000').replace(/\/$/, '');
const cash = n => new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 0 }).format(Number(n || 0));
async function request(path, options = {}) {
  const response = await fetch(`${API}${path}`, { headers: { 'Content-Type': 'application/json', ...options.headers }, ...options });
  if (!response.ok) {
    let message = `Request failed (${response.status})`;
    try { const body = await response.json(); message = body.detail || message; } catch {}
    throw new Error(message);
  }
  return response.status === 204 ? null : response.json();
}
const today = new Date().toISOString().slice(0, 10);

export default function App() {
  const [data, setData] = useState({ employees: [], assets: [], subscriptions: [], dashboard: {} });
  const [tab, setTab] = useState('Overview');
  const [query, setQuery] = useState('');
  const [modal, setModal] = useState(false);
  const [form, setForm] = useState({});
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');

  async function refresh() {
    const [employees, assets, subscriptions, dashboard] = await Promise.all([
      request('/api/employees'), request('/api/assets'), request('/api/subscriptions'), request('/api/dashboard')
    ]);
    setData({ employees, assets, subscriptions, dashboard });
  }
  useEffect(() => { refresh().catch(e => setError(e.message)); }, []);

  const monthly = Number(data.dashboard.monthly_spend || 0);
  const rows = tab === 'Assets' ? data.assets : tab === 'Employees' ? data.employees : data.subscriptions;
  const shown = useMemo(() => rows.filter(x => JSON.stringify(x).toLowerCase().includes(query.toLowerCase())), [rows, query]);

  function openCreate() {
    setError(''); setForm(tab === 'Assets'
      ? { name: '', serial: '', type: 'Laptop', cost: 0, employee_id: '' }
      : tab === 'Employees'
        ? { name: '', email: '', department: 'General', role: 'Employee' }
        : { name: '', vendor: '', seats: 1, used: 0, billing: 'Monthly', cost: 0, renewal_date: today });
    setModal(true);
  }
  async function createRecord(e) {
    e.preventDefault(); setBusy(true); setError('');
    try {
      const path = tab === 'Assets' ? '/api/assets' : tab === 'Employees' ? '/api/employees' : '/api/subscriptions';
      const payload = { ...form };
      if (tab === 'Assets') payload.employee_id = payload.employee_id ? Number(payload.employee_id) : null;
      if (tab === 'Assets' || tab === 'Subscriptions') payload.cost = Number(payload.cost || 0);
      if (tab === 'Subscriptions') { payload.seats = Number(payload.seats); payload.used = Number(payload.used); }
      await request(path, { method: 'POST', body: JSON.stringify(payload) });
      setModal(false); setNotice(`${tab.slice(0, -1)} created successfully.`); await refresh();
    } catch (e) { setError(e.message); } finally { setBusy(false); }
  }
  async function assign(assetId, employeeId) {
    try {
      const suffix = employeeId ? `?employee_id=${employeeId}` : '';
      await request(`/api/assets/${assetId}/assignment${suffix}`, { method: 'PATCH' });
      await refresh(); setNotice('Asset assignment updated.');
    } catch (e) { setError(e.message); }
  }
  async function remove(kind, id) {
    if (!window.confirm('Delete this record?')) return;
    const path = kind === 'Assets' ? 'assets' : kind === 'Employees' ? 'employees' : 'subscriptions';
    try { await request(`/api/${path}/${id}`, { method: 'DELETE' }); await refresh(); setNotice('Record deleted.'); }
    catch (e) { setError(e.message); }
  }
  const Field = ({ label, name, type = 'text', ...props }) => <label>{label}<input type={type} value={form[name] ?? ''} onChange={e => setForm(v => ({ ...v, [name]: e.target.value }))} required={props.required !== false} {...props} /></label>;

  return <div className="shell">
    <aside><h2>Pay<span>Assured</span></h2><p className="org">ACME CORPORATION</p>
      {['Overview', 'Assets', 'Employees', 'Subscriptions'].map(x => <button key={x} className={tab === x ? 'sel' : ''} onClick={() => setTab(x)}>{x}</button>)}
      <div className="admin">✓ &nbsp; Workspace health<br/><small>API-connected workspace</small></div>
    </aside>
    <main><header><span>Workspace / {tab}</span><input placeholder="Search records" value={query} onChange={e => setQuery(e.target.value)}/><b>AM</b></header>
      <section><div className="intro"><div><small>PAYASSURED WORKSPACE</small><h1>{tab === 'Overview' ? 'Asset management overview' : tab}</h1><p>Manage company assets, employees and software subscriptions.</p></div>{tab !== 'Overview' && <button className="primary" onClick={openCreate}>＋ Add {tab.slice(0, -1)}</button>}</div>
        {error && <div className="alert error">{error}</div>}{notice && <div className="alert">{notice}<button onClick={() => setNotice('')}>×</button></div>}
        {tab === 'Overview' ? <>
          <div className="stats">{[['Total assets', data.dashboard.total_assets || 0, 'Tracked devices'], ['Assigned assets', data.dashboard.assigned_assets || 0, 'Currently in use'], ['Employees', data.dashboard.employees || 0, 'People directory'], ['Monthly spend', cash(monthly), 'Recurring subscription cost']].map(x => <article key={x[0]}><small>{x[0]}</small><h2>{x[1]}</h2><p>{x[2]}</p></article>)}</div>
          <div className="panels"><article><h3>Subscription spend</h3><p>Monthly equivalent across active plans</p><h1>{cash(monthly)}</h1><div className="bars">{[40,55,48,68,60,78,65,85,70,92,77,100].map((v,i)=><i key={i} style={{height:v+'%'}}/>)}</div></article>
            <article><h3>Upcoming renewals</h3><p>Next subscription renewal dates</p>{data.subscriptions.slice().sort((a,b)=>a.renewal_date.localeCompare(b.renewal_date)).slice(0,5).map(s=><div className="renew" key={s.id}><b>{s.name}</b><span>{s.renewal_date}</span></div>)}</article></div>
          <article className="table"><h3>Asset inventory</h3>{assetTable(data.assets.slice(0,5), data.employees, assign, remove)}</article>
        </> : <article className="table"><div className="tabletop"><div><h3>{tab} directory</h3><p>{shown.length} records</p></div></div>
          {tab === 'Assets' ? assetTable(shown, data.employees, assign, remove) : tab === 'Employees' ?
            <table><thead><tr><th>EMPLOYEE</th><th>EMAIL</th><th>DEPARTMENT</th><th>ROLE</th><th></th></tr></thead><tbody>{shown.map(x=><tr key={x.id}><td>{x.name}</td><td>{x.email}</td><td>{x.department}</td><td>{x.role}</td><td><button className="danger" onClick={()=>remove('Employees',x.id)}>Delete</button></td></tr>)}</tbody></table> :
            <table><thead><tr><th>SUBSCRIPTION</th><th>LICENSES</th><th>BILLING</th><th>COST</th><th>RENEWAL</th><th></th></tr></thead><tbody>{shown.map(x=><tr key={x.id}><td>{x.name}<small>{x.vendor}</small></td><td>{x.used}/{x.seats}</td><td>{x.billing}</td><td>{cash(x.cost)}</td><td>{x.renewal_date}</td><td><button className="danger" onClick={()=>remove('Subscriptions',x.id)}>Delete</button></td></tr>)}</tbody></table>}
        </article>}
        <footer>© 2026 PayAssured · Smart IT asset and subscription management.</footer>
      </section>
    </main>
    {modal && <div className="overlay"><form className="dialog" onSubmit={createRecord}><h2>Add {tab.slice(0,-1)}</h2>
      <Field label="Name" name="name"/>
      {tab === 'Employees' ? <><Field label="Email" name="email" type="email"/><Field label="Department" name="department"/><Field label="Role" name="role"/></> :
       tab === 'Assets' ? <><Field label="Serial number" name="serial"/><label>Type<select value={form.type} onChange={e=>setForm(v=>({...v,type:e.target.value}))}><option>Laptop</option><option>Monitor</option><option>Mobile</option><option>Tablet</option><option>Other</option></select></label><Field label="Cost (USD)" name="cost" type="number" min="0"/><label>Assign to<select value={form.employee_id} onChange={e=>setForm(v=>({...v,employee_id:e.target.value}))}><option value="">Unassigned</option>{data.employees.map(p=><option key={p.id} value={p.id}>{p.name}</option>)}</select></label></> :
       <><Field label="Vendor" name="vendor"/><Field label="Seats" name="seats" type="number" min="1"/><Field label="Used licenses" name="used" type="number" min="0"/><label>Billing<select value={form.billing} onChange={e=>setForm(v=>({...v,billing:e.target.value}))}><option>Monthly</option><option>Annual</option></select></label><Field label="Cost per billing period (USD)" name="cost" type="number" min="0"/><Field label="Renewal date" name="renewal_date" type="date"/></>}
      <div className="right"><button type="button" onClick={()=>setModal(false)}>Cancel</button><button className="primary" disabled={busy}>{busy?'Saving…':'Create'}</button></div>
    </form></div>}
  </div>;
}
function assetTable(assets, employees, assign, remove) {
  return <table><thead><tr><th>ASSET</th><th>SERIAL</th><th>ASSIGNED TO</th><th>WARRANTY</th><th>STATUS</th><th></th></tr></thead><tbody>{assets.map(x=><tr key={x.id}><td>{x.name}<small>{x.type}</small></td><td>{x.serial}</td><td><select value={x.employee_id || ''} onChange={e=>assign(x.id,e.target.value)}><option value="">Unassigned</option>{employees.map(p=><option key={p.id} value={p.id}>{p.name}</option>)}</select></td><td>{x.warranty_end || '—'}</td><td><span className="pill">{x.employee_id?'Assigned':'Available'}</span></td><td><button className="danger" onClick={()=>remove('Assets',x.id)}>Delete</button></td></tr>)}</tbody></table>;
}
