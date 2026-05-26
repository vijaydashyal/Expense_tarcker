import { useEffect, useState, useCallback } from 'react'
import api from '../services/api'
import toast from 'react-hot-toast'

const fmt = n => '₹' + Number(n).toLocaleString('en-IN', { minimumFractionDigits: 2 })
const today = () => new Date().toISOString().split('T')[0]

const EMPTY = { amount: '', category: '', description: '', date: today() }

export default function Expenses() {
  const [items, setItems]   = useState([])
  const [cats, setCats]     = useState([])
  const [total, setTotal]   = useState(0)
  const [loading, setLoading] = useState(true)
  const [modal, setModal]   = useState(false)
  const [editing, setEditing] = useState(null)
  const [form, setForm]     = useState(EMPTY)
  const [search, setSearch] = useState('')
  const [filterCat, setFilterCat] = useState('')
  const [sortBy, setSortBy] = useState('date')
  const [sortDir, setSortDir] = useState('desc')

  const load = useCallback(() => {
    setLoading(true)
    const params = new URLSearchParams({ sort_by: sortBy, sort_dir: sortDir, per_page: 100 })
    if (search)    params.append('search', search)
    if (filterCat) params.append('category', filterCat)
    api.get(`/expenses/?${params}`).then(r => { setItems(r.data.expenses); setTotal(r.data.total) }).finally(() => setLoading(false))
  }, [search, filterCat, sortBy, sortDir])

  useEffect(() => { load() }, [load])
  useEffect(() => { api.get('/categories/?type=expense').then(r => setCats(r.data.categories)) }, [])

  const openAdd  = () => { setEditing(null); setForm(EMPTY); setModal(true) }
  const openEdit = (e) => { setEditing(e); setForm({ amount: e.amount, category: e.category, description: e.description, date: e.date }); setModal(true) }

  const submit = async e => {
    e.preventDefault()
    try {
      if (editing) { await api.put(`/expenses/${editing.id}`, form); toast.success('Expense updated!') }
      else          { await api.post('/expenses/', form);             toast.success('Expense added!') }
      setModal(false); load()
    } catch (err) { toast.error(err.response?.data?.error || 'Error saving') }
  }

  const remove = async id => {
    if (!confirm('Delete this expense?')) return
    await api.delete(`/expenses/${id}`)
    toast.success('Deleted!'); load()
  }

  const totalAmt = items.reduce((s, e) => s + e.amount, 0)

  return (
    <div className="fade-in">
      <div className="section-header">
        <div>
          <h2>💸 Expenses</h2>
          <p className="text-muted" style={{ fontSize: 13, marginTop: 2 }}>{total} records · Total: <strong className="text-danger">{fmt(totalAmt)}</strong></p>
        </div>
        <button className="btn btn-primary" onClick={openAdd}>+ Add Expense</button>
      </div>

      <div className="table-wrap">
        <div className="table-header">
          <div className="table-filters">
            <input className="search-input" placeholder="🔍 Search description..." value={search} onChange={e => setSearch(e.target.value)} />
            <select className="filter-select" value={filterCat} onChange={e => setFilterCat(e.target.value)}>
              <option value="">All Categories</option>
              {cats.map(c => <option key={c.id} value={c.name}>{c.name}</option>)}
            </select>
            <select className="filter-select" value={sortBy} onChange={e => setSortBy(e.target.value)}>
              <option value="date">Sort: Date</option>
              <option value="amount">Sort: Amount</option>
              <option value="category">Sort: Category</option>
            </select>
            <select className="filter-select" value={sortDir} onChange={e => setSortDir(e.target.value)}>
              <option value="desc">↓ Desc</option>
              <option value="asc">↑ Asc</option>
            </select>
          </div>
        </div>

        {loading ? <div className="loading-center"><div className="spinner" /></div> : items.length === 0 ? (
          <div className="empty"><div className="empty-icon">💸</div><p>No expenses found. Add your first expense!</p></div>
        ) : (
          <table>
            <thead><tr>
              <th>Date</th><th>Category</th><th>Description</th><th className="text-right">Amount</th><th>Actions</th>
            </tr></thead>
            <tbody>
              {items.map(e => (
                <tr key={e.id}>
                  <td style={{ color: 'var(--text2)', fontSize: 13 }}>{e.date}</td>
                  <td><span className="badge badge-expense">{e.category}</span></td>
                  <td>{e.description || <span className="text-muted">—</span>}</td>
                  <td className="text-right font-bold text-danger">{fmt(e.amount)}</td>
                  <td>
                    <div style={{ display: 'flex', gap: 4 }}>
                      <button className="btn-icon" onClick={() => openEdit(e)} title="Edit">✏️</button>
                      <button className="btn-icon danger" onClick={() => remove(e.id)} title="Delete">🗑️</button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {/* Modal */}
      {modal && (
        <div className="modal-overlay" onClick={e => e.target === e.currentTarget && setModal(false)}>
          <div className="modal">
            <h2>{editing ? '✏️ Edit Expense' : '+ Add Expense'}</h2>
            <form onSubmit={submit}>
              <div className="form-row">
                <div className="form-group">
                  <label>Amount (₹)</label>
                  <input type="number" step="0.01" min="0" placeholder="0.00" value={form.amount}
                    onChange={e => setForm(f => ({ ...f, amount: e.target.value }))} required />
                </div>
                <div className="form-group">
                  <label>Date</label>
                  <input type="date" value={form.date}
                    onChange={e => setForm(f => ({ ...f, date: e.target.value }))} required />
                </div>
              </div>
              <div className="form-group">
                <label>Category</label>
                <select value={form.category} onChange={e => setForm(f => ({ ...f, category: e.target.value }))} required>
                  <option value="">Select category</option>
                  {cats.map(c => <option key={c.id} value={c.name}>{c.name}</option>)}
                </select>
              </div>
              <div className="form-group">
                <label>Description (optional)</label>
                <textarea placeholder="What was this expense for?" value={form.description}
                  onChange={e => setForm(f => ({ ...f, description: e.target.value }))} />
              </div>
              <div className="modal-actions">
                <button type="button" className="btn btn-outline" onClick={() => setModal(false)}>Cancel</button>
                <button type="submit" className="btn btn-primary">
                  {editing ? '💾 Update' : '➕ Add Expense'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}
