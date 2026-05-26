import { useEffect, useState } from 'react'
import api from '../services/api'
import { Bar, Doughnut, Line } from 'react-chartjs-2'
import { Chart, BarElement, ArcElement, LineElement, PointElement, LinearScale, CategoryScale, Tooltip, Legend, Filler } from 'chart.js'
Chart.register(BarElement, ArcElement, LineElement, PointElement, LinearScale, CategoryScale, Tooltip, Legend, Filler)

const fmt = n => '₹' + Number(n).toLocaleString('en-IN', { minimumFractionDigits: 2 })
const MONTHS = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
const CAT_COLORS = ['#6366f1','#22c55e','#ef4444','#f59e0b','#06b6d4','#ec4899','#8b5cf6','#14b8a6','#f97316','#a3e635']

export default function Reports() {
  const now = new Date()
  const [month, setMonth]   = useState(now.getMonth() + 1)
  const [year, setYear]     = useState(now.getFullYear())
  const [report, setReport] = useState(null)
  const [trend, setTrend]   = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    setLoading(true)
    Promise.all([
      api.get(`/reports/monthly?month=${month}&year=${year}`),
      api.get(`/reports/trend?months=6`)
    ]).then(([r, t]) => { setReport(r.data); setTrend(t.data.trend) }).finally(() => setLoading(false))
  }, [month, year])

  const chartOpts = (title) => ({
    responsive: true,
    plugins: { legend: { labels: { color: 'var(--text2)', font: { size: 12 } } }, title: { display: false } },
    scales: { x: { ticks: { color: 'var(--text2)' }, grid: { color: 'var(--border)' } }, y: { ticks: { color: 'var(--text2)' }, grid: { color: 'var(--border)' } } }
  })
  const pieOpts = { responsive: true, plugins: { legend: { position: 'bottom', labels: { color: 'var(--text2)', font: { size: 12 } } } } }

  const cats     = report?.category_breakdown || []
  const incCats  = report?.income_breakdown   || []
  const daily    = report?.daily_expenses     || []

  const pieData = {
    labels: cats.map(c => c.category),
    datasets: [{ data: cats.map(c => c.total), backgroundColor: CAT_COLORS }]
  }

  const barData = {
    labels: trend.map(t => t.label),
    datasets: [
      { label: 'Income',   data: trend.map(t => t.income),   backgroundColor: 'rgba(34,197,94,.7)'  },
      { label: 'Expenses', data: trend.map(t => t.expenses), backgroundColor: 'rgba(239,68,68,.7)' },
      { label: 'Savings',  data: trend.map(t => t.savings),  backgroundColor: 'rgba(99,102,241,.7)' },
    ]
  }

  const lineData = {
    labels: daily.map(d => d.date),
    datasets: [{ label: 'Daily Spending', data: daily.map(d => d.total), borderColor: '#ef4444', backgroundColor: 'rgba(239,68,68,.1)', fill: true, tension: 0.4 }]
  }

  const doExport = async (type) => {
    const url = `/api/reports/export/${type}?month=${month}&year=${year}`
    const token = localStorage.getItem('token')
    const res = await fetch(url, { headers: { Authorization: `Bearer ${token}` } })
    const blob = await res.blob()
    const a = document.createElement('a')
    a.href = URL.createObjectURL(blob)
    a.download = `report_${MONTHS[month-1]}_${year}.${type === 'excel' ? 'xlsx' : type}`
    a.click()
  }

  return (
    <div className="fade-in">
      <div className="section-header">
        <h2>📈 Reports & Analytics</h2>
        <div style={{ display: 'flex', gap: 10 }}>
          <select className="filter-select" value={month} onChange={e => setMonth(+e.target.value)}>
            {MONTHS.map((m, i) => <option key={i} value={i+1}>{m}</option>)}
          </select>
          <select className="filter-select" value={year} onChange={e => setYear(+e.target.value)}>
            {[2023,2024,2025,2026].map(y => <option key={y} value={y}>{y}</option>)}
          </select>
        </div>
      </div>

      {/* Export buttons */}
      <div className="report-actions">
        <button className="btn btn-outline" onClick={() => doExport('pdf')}>📄 Export PDF</button>
        <button className="btn btn-outline" onClick={() => doExport('csv')}>📊 Export CSV</button>
        <button className="btn btn-outline" onClick={() => doExport('excel')}>📋 Export Excel</button>
      </div>

      {/* Summary Cards */}
      {report && (
        <div className="cards-grid" style={{ marginBottom: 24 }}>
          <div className="stat-card income">
            <div className="card-icon">💰</div>
            <div className="card-label">Total Income</div>
            <div className="card-value text-success">{fmt(report.total_income)}</div>
            <div className="card-sub">{MONTHS[month-1]} {year}</div>
          </div>
          <div className="stat-card expense">
            <div className="card-icon">💸</div>
            <div className="card-label">Total Expenses</div>
            <div className="card-value text-danger">{fmt(report.total_expenses)}</div>
            <div className="card-sub">{incCats.length} income sources</div>
          </div>
          <div className="stat-card balance">
            <div className="card-icon">💎</div>
            <div className="card-label">Net Savings</div>
            <div className={`card-value ${report.savings >= 0 ? 'text-success' : 'text-danger'}`}>{fmt(report.savings)}</div>
            <div className="card-sub">Savings rate: {report.savings_rate}%</div>
          </div>
        </div>
      )}

      {loading ? <div className="loading-center"><div className="spinner" /></div> : (
        <div className="charts-grid">
          {/* Bar: 6-month trend */}
          <div className="chart-card" style={{ gridColumn: 'span 2' }}>
            <h3>📊 6-Month Income vs Expenses vs Savings</h3>
            <Bar data={barData} options={chartOpts()} />
          </div>

          {/* Doughnut: category spending */}
          <div className="chart-card">
            <h3>🍩 Spending by Category</h3>
            {cats.length > 0 ? <Doughnut data={pieData} options={pieOpts} /> : <div className="empty"><p>No data</p></div>}
          </div>

          {/* Category table */}
          <div className="chart-card">
            <h3>📋 Category Breakdown</h3>
            {cats.length > 0 ? (
              <table style={{ width: '100%', fontSize: 13 }}>
                <thead><tr>
                  <th style={{ textAlign: 'left', padding: '6px 0', color: 'var(--text2)' }}>Category</th>
                  <th style={{ textAlign: 'right', padding: '6px 0', color: 'var(--text2)' }}>Amount</th>
                  <th style={{ textAlign: 'right', padding: '6px 0', color: 'var(--text2)' }}>%</th>
                </tr></thead>
                <tbody>
                  {cats.map((c, i) => (
                    <tr key={i}>
                      <td style={{ padding: '8px 0', borderBottom: '1px solid var(--border)', display: 'flex', alignItems: 'center', gap: 8 }}>
                        <span style={{ width: 10, height: 10, borderRadius: '50%', background: CAT_COLORS[i % CAT_COLORS.length], display: 'inline-block' }} />
                        {c.category}
                      </td>
                      <td style={{ textAlign: 'right', padding: '8px 0', borderBottom: '1px solid var(--border)', fontWeight: 600 }}>{fmt(c.total)}</td>
                      <td style={{ textAlign: 'right', padding: '8px 0', borderBottom: '1px solid var(--border)', color: 'var(--text2)' }}>{c.percentage}%</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            ) : <div className="empty"><p>No expenses this month</p></div>}
          </div>

          {/* Line: daily spending */}
          <div className="chart-card" style={{ gridColumn: 'span 2' }}>
            <h3>📉 Daily Spending Pattern</h3>
            {daily.length > 0 ? <Line data={lineData} options={chartOpts()} /> : <div className="empty"><p>No daily data</p></div>}
          </div>
        </div>
      )}
    </div>
  )
}
