import { useState, useEffect } from 'react'
import * as api from './api'
import './index.css'

const BACKEND_URL = import.meta.env.VITE_BACKEND_URL || "http://localhost:8000";

function App() {
  const [view, setView] = useState('landing');
  const [selectedItemId, setSelectedItemId] = useState(null);
  const [matches, setMatches] = useState([]);
  const [targetItem, setTargetItem] = useState(null);

  // Admin State
  const [adminAuthed, setAdminAuthed] = useState(false);
  const [adminPassword, setAdminPassword] = useState('');
  const [adminItems, setAdminItems] = useState([]);

  const [formData, setFormData] = useState({
    title: '', description: '', category: 'Electronics', color: '', location_keyword: '', contact_info: '', image: null
  });

  const handleInputChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleFileChange = (e) => {
    setFormData({ ...formData, image: e.target.files[0] });
  };

  const handleReport = async (e, type) => {
    e.preventDefault();
    try {
      const fd = new FormData();
      fd.append('item_type', type);
      fd.append('title', formData.title);
      fd.append('description', formData.description);
      fd.append('category', formData.category);
      fd.append('color', formData.color);
      fd.append('location_keyword', formData.location_keyword);
      fd.append('contact_info', formData.contact_info);
      if (formData.image) {
        fd.append('image', formData.image);
      }

      const newItem = await api.createItem(fd);
      setFormData({ title: '', description: '', category: 'Electronics', color: '', location_keyword: '', contact_info: '', image: null });

      if (type === 'lost') {
        setTargetItem(newItem);
        handleViewMatches(newItem.id);
      } else {
        alert("Thank you! Your found report and image are logged securely. The owner will be notified if a match occurs.");
        setView('landing');
      }
    } catch (err) {
      alert("Error submitting. " + err);
    }
  };

  const handleViewMatches = async (id) => {
    setSelectedItemId(id);
    setView('matches');
    setMatches([]);
    try {
      const ms = await api.getMatches(id);
      setMatches(ms);
    } catch (e) {
      console.error(e);
    }
  };

  const handleAdminLogin = (e) => {
    e.preventDefault();
    if (adminPassword === 'admin123') {
      setAdminAuthed(true);
      loadAdminItems();
    } else {
      alert("Incorrect password");
    }
  };

  const loadAdminItems = async () => {
    try {
      const items = await api.getAdminItems();
      setAdminItems(items);
    } catch (e) { console.error(e) }
  };

  // --- Views ---

  const renderLanding = () => (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', margin: '40px 0', textAlign: 'center', position: 'relative' }}>
      <h2 style={{ fontSize: '2.5rem', marginBottom: '16px' }}>Welcome to Campus Radar</h2>
      <p style={{ color: 'var(--text-secondary)', fontSize: '1.2rem', maxWidth: '600px', marginBottom: '40px', lineHeight: '1.5' }}>
        Our AI securely matches lost and found items. Active reports are kept completely private to ensure that only the true owner can claim an item.
      </p>
      <div className="grid-2" style={{ width: '100%', maxWidth: '800px', gap: '40px' }}>
        <div className="match-card glass-panel" style={{ padding: '50px 30px', cursor: 'pointer', display: 'flex', flexDirection: 'column', alignItems: 'center', border: '2px solid rgba(88, 166, 255, 0.4)' }} onClick={() => setView('report_lost')}>
          <div style={{ fontSize: '3rem', marginBottom: '16px' }}>🔍</div>
          <h3 style={{ fontSize: '1.8rem', margin: '0 0 10px 0', color: 'var(--text-primary)' }}>I Lost Something</h3>
          <p style={{ color: 'var(--text-secondary)', margin: 0 }}>Submit details & photos to scan for matches.</p>
        </div>
        <div className="match-card glass-panel" style={{ padding: '50px 30px', cursor: 'pointer', display: 'flex', flexDirection: 'column', alignItems: 'center', border: '2px solid rgba(46, 160, 67, 0.4)' }} onClick={() => setView('report_found')}>
          <div style={{ fontSize: '3rem', marginBottom: '16px' }}>✅</div>
          <h3 style={{ fontSize: '1.8rem', margin: '0 0 10px 0', color: 'var(--text-primary)' }}>I Found Something</h3>
          <p style={{ color: 'var(--text-secondary)', margin: 0 }}>Upload a photo to securely run the visual AI.</p>
        </div>
      </div>
      <div style={{ marginTop: '60px', color: 'var(--text-secondary)', fontSize: '0.8rem', cursor: 'pointer', opacity: 0.5 }} onClick={() => setView('admin')}>
        Admin Access
      </div>
    </div>
  );

  const renderForm = (type) => (
    <div className="glass-panel" style={{ maxWidth: '700px', margin: '0 auto' }}>
      <button className="btn btn-secondary" onClick={() => setView('landing')} style={{ marginBottom: '20px', padding: '8px 16px', fontSize: '0.9rem' }}>
        &larr; Back Home
      </button>
      <h2>Report {type === 'lost' ? 'Lost' : 'Found'} Item</h2>
      <p style={{ color: 'var(--text-secondary)', marginBottom: '30px' }}>
        {type === 'lost'
          ? "Provide a photo of the item from the past (optional) to trigger visual AI matching."
          : "Please upload a clear photo of the item (Required). This enables our Visual AI Hash algorithm to match it against lost reports."}
      </p>
      <form onSubmit={(e) => handleReport(e, type)}>
        <div className="form-group">
          <label>Item Name / Short Title</label>
          <input required name="title" value={formData.title} onChange={handleInputChange} className="input-field" placeholder="e.g. Apple AirPods Pro" />
        </div>
        <div className="grid-2">
          <div className="form-group">
            <label>Category</label>
            <select name="category" value={formData.category} onChange={handleInputChange} className="input-field">
              <option>Electronics</option>
              <option>Clothing</option>
              <option>Accessories</option>
              <option>Stationery</option>
              <option>Other</option>
            </select>
          </div>
          <div className="form-group">
            <label>Your Contact Info (Email / Phone)</label>
            <input required name="contact_info" value={formData.contact_info} onChange={handleInputChange} className="input-field" placeholder="e.g. user@college.edu or 555-0123" />
          </div>
        </div>
        <div className="grid-2">
          <div className="form-group">
            <label>Dominant Color</label>
            <input required name="color" value={formData.color} onChange={handleInputChange} className="input-field" placeholder="e.g. White" />
          </div>
          <div className="form-group">
            <label>Location Area (Where it was {type === 'lost' ? 'lost' : 'found'})</label>
            <input required name="location_keyword" value={formData.location_keyword} onChange={handleInputChange} className="input-field" placeholder="e.g. Science Building Floor 1" />
          </div>
        </div>
        <div className="form-group">
          <label>Upload Authentication Image {type === 'lost' ? '(Optional)' : '*'}</label>
          <input type="file" accept="image/*" onChange={handleFileChange} className="input-field" style={{ padding: '9px' }} required={type === 'found'} />
        </div>
        <div className="form-group">
          <label>Detailed Description</label>
          <textarea required name="description" value={formData.description} onChange={handleInputChange} className="input-field" rows="4" placeholder="Describe unique identifying features, serial numbers, scratches, specific stickers, etc."></textarea>
        </div>
        <button type="submit" className="btn btn-primary" style={{ width: '100%', padding: '16px', fontSize: '1.2rem' }}>Submit Secure Report</button>
      </form>
    </div>
  );

  const renderMatches = () => {
    return (
      <div>
        <button className="btn btn-secondary" onClick={() => {
          setView(adminAuthed ? 'admin' : 'landing')
        }} style={{ marginBottom: '20px' }}>
          &larr; Back
        </button>
        <div className="glass-panel" style={{ marginBottom: '30px', borderColor: 'var(--accent-color)', padding: '20px', display: 'flex', gap: '20px' }}>
          {targetItem?.image_filename && (
            <img src={`${BACKEND_URL}/uploads/${targetItem.image_filename}`} alt="Target" style={{ width: '120px', height: '120px', objectFit: 'cover', borderRadius: '8px' }} />
          )}
          <div>
            <h2 style={{ margin: '0 0 10px 0' }}>Your Lost Item Scan: {targetItem?.title}</h2>
            <p style={{ color: 'var(--text-secondary)', margin: 0 }}>Comparing description NLP + Vision Hash against secure database.</p>
          </div>
        </div>

        <h2>AI Algorithmic Matches</h2>
        <p style={{ color: 'var(--text-secondary)' }}>Only items exceeding our strict &gt;50% cumulative AI threshold are displayed here to prevent false claims.</p>

        {matches.length === 0 ? (
          <div className="glass-panel" style={{ textAlign: 'center', padding: '50px' }}>
            <div style={{ fontSize: '3rem', marginBottom: '20px' }}>🛡️</div>
            <h3 style={{ color: 'var(--text-secondary)', margin: 0 }}>No highly confident matches found (Threshold &gt; 50%)</h3>
            <p style={{ color: 'var(--text-secondary)' }}>Please check back later as new found items are explicitly reported.</p>
          </div>
        ) : (
          <div className="grid-2">
            {matches.map((m, idx) => (
              <div key={idx} className="glass-panel match-card" style={{ borderTop: m.confidence_score > 70 ? '4px solid var(--success)' : '4px solid #d29922' }}>
                <span className={`confidence-badge ${m.confidence_score > 70 ? '' : 'medium'}`}>
                  {m.confidence_score}% Total Match
                </span>
                <div style={{ display: 'flex', gap: '15px', marginTop: '10px' }}>
                  {m.item.image_filename && (
                    <img src={`${BACKEND_URL}/uploads/${m.item.image_filename}`} alt="Match" style={{ width: '100px', height: '100px', objectFit: 'cover', borderRadius: '8px' }} />
                  )}
                  <div>
                    <h3 style={{ marginTop: 0, marginBottom: '5px' }}>{m.item.title}</h3>
                    <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '10px' }}>
                      {m.item.category} | {m.item.color}
                    </div>
                  </div>
                </div>
                <p style={{ fontSize: '0.95rem', margin: '16px 0' }}>
                  {m.item.description}
                </p>
                <div style={{ background: 'rgba(255,255,255,0.05)', padding: '16px', borderRadius: '8px', fontSize: '0.95rem', marginBottom: '16px' }}>
                  <strong style={{ color: 'var(--success)' }}>Finder Contact Info: </strong> {m.item.contact_info}
                </div>
                <div style={{ background: 'rgba(255,255,255,0.05)', padding: '12px', borderRadius: '8px', fontSize: '0.85rem' }}>
                  <strong style={{ color: 'var(--accent-color)' }}>AI Reasoning System:</strong>
                  <ul style={{ margin: '5px 0 0 0', paddingLeft: '20px', color: 'var(--text-primary)' }}>
                    {m.match_reasons.map((r, i) => <li key={i}>{r}</li>)}
                  </ul>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    );
  };

  const renderAdmin = () => {
    if (!adminAuthed) {
      return (
        <div className="glass-panel" style={{ maxWidth: '400px', margin: '40px auto', textAlign: 'center' }}>
          <h2>Admin Portal Access</h2>
          <form onSubmit={handleAdminLogin}>
            <input type="password" value={adminPassword} onChange={e => setAdminPassword(e.target.value)} className="input-field" placeholder="Admin Password (admin123)" required style={{ marginBottom: '20px' }} />
            <button type="submit" className="btn btn-primary" style={{ width: '100%' }}>Authenticate</button>
          </form>
          <button className="btn btn-secondary" onClick={() => setView('landing')} style={{ marginTop: '20px' }}>Back</button>
        </div>
      )
    }

    return (
      <div>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
          <h2>Global Admin Dashboard</h2>
          <button className="btn btn-secondary" onClick={() => setView('landing')}>Exit Admin</button>
        </div>
        <p style={{ color: 'var(--text-secondary)' }}>Total Secure Database Extracted. Click a lost item to trigger matching.</p>
        <div className="glass-panel" style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', textAlign: 'left', borderCollapse: 'collapse', fontSize: '0.9rem' }}>
            <thead>
              <tr style={{ borderBottom: '1px solid var(--border-color)', color: 'var(--text-secondary)' }}>
                <th style={{ padding: '12px' }}>ID</th>
                <th style={{ padding: '12px' }}>Type</th>
                <th style={{ padding: '12px' }}>Image</th>
                <th style={{ padding: '12px' }}>Title & Desc</th>
                <th style={{ padding: '12px' }}>Contact</th>
                <th style={{ padding: '12px' }}>Action</th>
              </tr>
            </thead>
            <tbody>
              {adminItems.map(item => (
                <tr key={item.id} style={{ borderBottom: '1px solid rgba(255,255,255,0.1)' }}>
                  <td style={{ padding: '12px' }}>{item.id}</td>
                  <td style={{ padding: '12px' }}>
                    <span className={`confidence-badge ${item.item_type === 'lost' ? 'medium' : ''}`} style={{ position: 'static' }}>
                      {item.item_type.toUpperCase()}
                    </span>
                  </td>
                  <td style={{ padding: '12px' }}>
                    {item.image_filename ? <img src={`${BACKEND_URL}/uploads/${item.image_filename}`} width="40" height="40" style={{ objectFit: 'cover', borderRadius: '4px' }} /> : 'None'}
                  </td>
                  <td style={{ padding: '12px' }}><strong>{item.title}</strong><br /><span style={{ opacity: 0.6 }}>{item.description.substring(0, 40)}...</span></td>
                  <td style={{ padding: '12px' }}>{item.contact_info}</td>
                  <td style={{ padding: '12px' }}>
                    {item.item_type === 'lost' ? (
                      <button className="btn btn-primary" style={{ padding: '6px 12px', fontSize: '0.8rem' }} onClick={() => {
                        setTargetItem(item);
                        handleViewMatches(item.id);
                      }}>Run Matches</button>
                    ) : '-'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    )
  };

  return (
    <div className="container">
      <div className="header" style={{ textAlign: 'center', display: 'flex', justifyContent: 'center', padding: '20px 0' }}>
        <div style={{ cursor: 'pointer' }} onClick={() => setView('landing')}>
          <h1 className="title-gradient" style={{ fontSize: '3rem' }}>Campus Radar</h1>
          <p style={{ color: 'var(--text-secondary)', fontSize: '1.2rem', margin: 0 }}>Secure AI Lost & Found Recovery</p>
        </div>
      </div>

      {view === 'landing' && renderLanding()}
      {view === 'report_lost' && renderForm('lost')}
      {view === 'report_found' && renderForm('found')}
      {view === 'matches' && renderMatches()}
      {view === 'admin' && renderAdmin()}
    </div>
  )
}

export default App
