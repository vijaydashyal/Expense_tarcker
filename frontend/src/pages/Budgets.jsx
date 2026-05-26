import { useEffect, useState } from 'react'
import api from '../services/api'
import toast from 'react-hot-toast'

const fmt = n => '₹' + Number(n).toLocaleString('en-IN', { minimumFractionDigits: 2 })

export default function Budgets() {
  const now = new Date()
  const [budgets, setBudgets] = useState([])
  const [cats, setCats]       = useState([])
  const [loading, setLoading] = useState(true)
  const [modal, setModal]     = useState(false)
  const [month, setMonth]     = useState(now.getMonth() + 1)
  const [year, setYear]       = useState(now.getFullYear())
  const [form, setForm]       = useState({ category: '', limit_amount: '', period: 'monthly' })

  const load = () => {
    setLoading(true)
    api.get(`/budgets/?month=${month}&year=${year}`).then(r => setBudgets(r.data.budgets)).finally(() => setLoading(false))
  }

  useEffect(() => { load() }, [month, year])
  useEffect(() => { api.get('/categories/?type=expense').then(r => setCats(r.data.categories)) }, [])

  const submit = async e => {
    e.preventDefault()
    try {
      await api.post('/budgets/', { ...form, month, year })
      toast.success('Budget saved!'); setModal(false); load()
    } catch (err) { toast.error('Error saving budget') }
  }

  const remove = async id => {
    if (!confirm('Delete this budget?')) return
    await api.delete(`/budgets/${id}`)
    toast.success('Budget deleted'); load()
  }

  const months = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']

  const totalLimit = budgets.reduce((s, b) => s + b.limit_amount, 0)
  const totalSpent = budgets.reduce((s, b) => s + b.spent, 0)
  const alerts     = budgets.filter(b => b.alert)

  return (
    <div className="fade-in">
      <div className="section-header">
        <div>
          <h2>🎯 Budgets</h2>
          <p className="text-muted" style={{ fontSize: 13, marginTop: 2 }}>
            {months[month - 1]} {year} · Budget: <strong>{fmt(totalLimit)}</strong> · Spent: <strong className="text-danger">{fmt(totalSpent)}</strong>
          </p>
        </div>
        <div style={{ display: 'flex', gap: 10 }}>
          <select className="filter-select" value={month} onChange={e => setMonth(+e.target.value)}>
            {months.map((m, i) => <option key={i} value={i + 1}>{m}</option>)}
          </select>
          <select className="filter-select" value={year} onChange={e => setYear(+e.target.value)}>
            {[2023,2024,2025,2026].map(y => <option key={y} value={y}>{y}</option>)}
          </select>
          <button className="btn btn-primary" onClick={() => { setForm({ category: '', limit_amount: '', period: 'monthly' }); setModal(true) }}>
            + Set Budget
          </button>
        </div>
      </div>

      {/* Alerts */}
      {alerts.length > 0 && (
        <div className="alert-box alert-warning" style={{ marginBottom: 20 }}>
          ⚠️ Budget alert: <strong>{alerts.map(a => a.category).join(', ')}</strong> — you've used 80%+ of your budget!
        </div>
      )}

      {loading ? <div className="loading-center"><div className="spinner" /></div> : budgets.length === 0 ? (
        <div className="empty"><div className="empty-icon">🎯</div><p>No budgets set for this month. Click "Set Budget" to start.</p></div>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: 16 }}>
          {budgets.map(b => {
            const pct   = Math.min(b.percentage, 100)
            const cls   = pct >= 100 ? 'progress-danger' : pct >= 80 ? 'progress-warning' : 'progress-ok'
            return (
              <div key={b.id} className="budget-card">
                <div className="budget-header">
                  <span className="budget-name">{b.category}</span>
                  <button className="btn-icon danger" onClick={() => remove(b.id)}>🗑️</button>
                </div>
                <div className="progress-bar">
                  <div className={`progress-fill ${cls}`} style={{ width: `${pct}%` }} />
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 13 }}>
                  <span className="text-muted">Spent: <strong className="text-danger">{fmt(b.spent)}</strong></span>
                  <span className="text-muted">Limit: <strong>{fmt(b.limit_amount)}</strong></span>
                </div>
                <div style={{ marginTop: 6, fontSize: 13 }}>
                  <span className={b.remaining >= 0 ? 'text-success' : 'text-danger'}>
                    {b.remaining >= 0 ? `✅ ${fmt(b.remaining)} remaining` : `❌ Over by ${fmt(Math.abs(b.remaining))}`}
                  </span>
                  <span style={{ float: 'right', fontWeight: 700 }}>{b.percentage}%</span>
                </div>
              </div>
            )
          })}
        </div>
      )}

      {modal && (
        <div className="modal-overlay" onClick={e => e.target === e.currentTarget && setModal(false)}>
          <div className="modal">
            <h2>🎯 Set Budget</h2>
            <form onSubmit={submit}>
              <div className="form-group">
                <label>Category</label>
                <select value={form.category} onChange={e => setForm(f => ({ ...f, category: e.target.value }))} required>
                  <option value="">Select category</option>
                  {cats.map(c => <option key={c.id} value={c.name}>{c.name}</option>)}
                </select>
              </div>
              <div className="form-group">
                <label>Monthly Limit (₹)</label>
                <input type="number" step="0.01" min="1" placeholder="5000" value={form.limit_amount}
                  onChange={e => setForm(f => ({ ...f, limit_amount: e.target.value }))} required />
              </div>
              <div className="modal-actions">
                <button type="button" className="btn btn-outline" onClick={() => setModal(false)}>Cancel</button>
                <button type="submit" className="btn btn-primary">💾 Save Budget</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}
