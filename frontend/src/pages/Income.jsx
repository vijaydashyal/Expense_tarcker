import { useEffect, useState, useCallback } from 'react'
import api from '../services/api'
import toast from 'react-hot-toast'

const fmt = n => '₹' + Number(n).toLocaleString('en-IN', { minimumFractionDigits: 2 })
const today = () => new Date().toISOString().split('T')[0]
const EMPTY = { amount: '', source: '', description: '', date: today() }

const SOURCES = ['Salary', 'Freelance', 'Business', 'Investments', 'Rental', 'Gift', 'Other Income']

export default function Income() {
  const [items, setItems]     = useState([])
  const [total, setTotal]     = useState(0)
  const [loading, setLoading] = useState(true)
  const [modal, setModal]     = useState(false)
  const [editing, setEditing] = useState(null)
  const [form, setForm]       = useState(EMPTY)
  const [search, setSearch]   = useState('')
  const [sortBy, setSortBy]   = useState('date')
  const [sortDir, setSortDir] = useState('desc')

  const load = useCallback(() => {
    setLoading(true)
    const params = new URLSearchParams({ sort_by: sortBy, sort_dir: sortDir, per_page: 100 })
    if (search) params.append('search', search)
    api.get(`/income/?${params}`).then(r => { setItems(r.data.income); setTotal(r.data.total) }).finally(() => setLoading(false))
  }, [search, sortBy, sortDir])

  useEffect(() => { load() }, [load])

  const openAdd  = () => { setEditing(null); setForm(EMPTY); setModal(true) }
  const openEdit = (i) => { setEditing(i); setForm({ amount: i.amount, source: i.source, description: i.description, date: i.date }); setModal(true) }

  const submit = async e => {
    e.preventDefault()
    try {
      if (editing) { await api.put(`/income/${editing.id}`, form); toast.success('Income updated!') }
      else          { await api.post('/income/', form);              toast.success('Income added!') }
      setModal(false); load()
    } catch (err) { toast.error(err.response?.data?.error || 'Error saving') }
  }

  const remove = async id => {
    if (!confirm('Delete this income record?')) return
    await api.delete(`/income/${id}`)
    toast.success('Deleted!'); load()
  }

  const totalAmt = items.reduce((s, i) => s + i.amount, 0)

  return (
    <div className="fade-in">
      <div className="section-header">
        <div>
          <h2>💰 Income</h2>
          <p className="text-muted" style={{ fontSize: 13, marginTop: 2 }}>{total} records · Total: <strong className="text-success">{fmt(totalAmt)}</strong></p>
        </div>
        <button className="btn btn-success" onClick={openAdd}>+ Add Income</button>
      </div>

      <div className="table-wrap">
        <div className="table-header">
          <div className="table-filters">
            <input className="search-input" placeholder="🔍 Search..." value={search} onChange={e => setSearch(e.target.value)} />
            <select className="filter-select" value={sortBy} onChange={e => setSortBy(e.target.value)}>
              <option value="date">Sort: Date</option>
              <option value="amount">Sort: Amount</option>
            </select>
            <select className="filter-select" value={sortDir} onChange={e => setSortDir(e.target.value)}>
              <option value="desc">↓ Desc</option>
              <option value="asc">↑ Asc</option>
            </select>
          </div>
        </div>

        {loading ? <div className="loading-center"><div className="spinner" /></div> : items.length === 0 ? (
          <div className="empty"><div className="empty-icon">💰</div><p>No income records yet. Add your first!</p></div>
        ) : (
          <table>
            <thead><tr>
              <th>Date</th><th>Source</th><th>Description</th><th className="text-right">Amount</th><th>Actions</th>
            </tr></thead>
            <tbody>
              {items.map(i => (
                <tr key={i.id}>
                  <td style={{ color: 'var(--text2)', fontSize: 13 }}>{i.date}</td>
                  <td><span className="badge badge-income">{i.source}</span></td>
                  <td>{i.description || <span className="text-muted">—</span>}</td>
                  <td className="text-right font-bold text-success">{fmt(i.amount)}</td>
                  <td>
                    <div style={{ display: 'flex', gap: 4 }}>
                      <button className="btn-icon" onClick={() => openEdit(i)}>✏️</button>
                      <button className="btn-icon danger" onClick={() => remove(i.id)}>🗑️</button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {modal && (
        <div className="modal-overlay" onClick={e => e.target === e.currentTarget && setModal(false)}>
          <div className="modal">
            <h2>{editing ? '✏️ Edit Income' : '+ Add Income'}</h2>
            <form onSubmit={submit}>
              <div className="form-row">
                <div className="form-group">
                  <label>Amount (₹)</label>
                  <input type="number" step="0.01" min="0" placeholder="0.00" value={form.amount}
                    onChange={e => setForm(f => ({ ...f, amount: e.target.value }))} required />
                </div>
                <div className="form-group">
                  <label>Date</label>
                  <input type="date" value={form.date} onChange={e => setForm(f => ({ ...f, date: e.target.value }))} required />
                </div>
              </div>
              <div className="form-group">
                <label>Source</label>
                <select value={form.source} onChange={e => setForm(f => ({ ...f, source: e.target.value }))} required>
                  <option value="">Select source</option>
                  {SOURCES.map(s => <option key={s} value={s}>{s}</option>)}
                </select>
              </div>
              <div className="form-group">
                <label>Description (optional)</label>
                <textarea placeholder="Details about this income..." value={form.description}
                  onChange={e => setForm(f => ({ ...f, description: e.target.value }))} />
              </div>
              <div className="modal-actions">
                <button type="button" className="btn btn-outline" onClick={() => setModal(false)}>Cancel</button>
                <button type="submit" className="btn btn-success">{editing ? '💾 Update' : '➕ Add Income'}</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}
