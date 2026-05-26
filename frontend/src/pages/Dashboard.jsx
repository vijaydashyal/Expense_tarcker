import { useEffect, useState } from 'react'
import { useAuth } from '../context/AuthContext'
import api from '../services/api'
import { Line, Doughnut } from 'react-chartjs-2'
import { Chart, ArcElement, LineElement, PointElement, LinearScale, CategoryScale, Tooltip, Legend, Filler } from 'chart.js'
Chart.register(ArcElement, LineElement, PointElement, LinearScale, CategoryScale, Tooltip, Legend, Filler)

const fmt = n => '₹' + Number(n).toLocaleString('en-IN', { minimumFractionDigits: 2 })

export default function Dashboard() {
  const { user } = useAuth()
  const [data, setData]     = useState(null)
  const [loading, setLoading] = useState(true)
  const now = new Date()

  useEffect(() => {
    api.get(`/dashboard/?month=${now.getMonth() + 1}&year=${now.getFullYear()}`)
      .then(r => setData(r.data))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="loading-center"><div className="spinner" /></div>

  const s = data?.summary || {}
  const trend = data?.monthly_trend || []
  const cats  = data?.category_breakdown || []

  const lineData = {
    labels: trend.map(t => t.label),
    datasets: [
      { label: 'Income',   data: trend.map(t => t.income),   borderColor: '#22c55e', backgroundColor: 'rgba(34,197,94,.1)',   fill: true, tension: 0.4 },
      { label: 'Expenses', data: trend.map(t => t.expenses), borderColor: '#ef4444', backgroundColor: 'rgba(239,68,68,.1)', fill: true, tension: 0.4 },
    ]
  }

  const pieData = {
    labels: cats.map(c => c.category),
    datasets: [{ data: cats.map(c => c.total), backgroundColor: ['#6366f1','#22c55e','#ef4444','#f59e0b','#06b6d4','#ec4899','#8b5cf6','#14b8a6','#f97316'] }]
  }

  const chartOpts = { responsive: true, plugins: { legend: { labels: { color: 'var(--text2)', font: { size: 12 } } } }, scales: { x: { ticks: { color: 'var(--text2)' }, grid: { color: 'var(--border)' } }, y: { ticks: { color: 'var(--text2)' }, grid: { color: 'var(--border)' } } } }
  const pieOpts   = { responsive: true, plugins: { legend: { position: 'bottom', labels: { color: 'var(--text2)', font: { size: 12 } } } } }

  return (
    <div className="fade-in">
      <div className="topbar">
        <div>
          <h1>👋 Hello, {user?.name?.split(' ')[0]}!</h1>
          <p className="text-muted" style={{ fontSize: 14, marginTop: 4 }}>Here's your financial overview for {now.toLocaleString('default', { month: 'long', year: 'numeric' })}</p>
        </div>
      </div>

      {/* Stat Cards */}
      <div className="cards-grid">
        <div className="stat-card income">
          <div className="card-icon">💰</div>
          <div className="card-label">Total Income</div>
          <div className="card-value text-success">{fmt(s.total_income)}</div>
          <div className="card-sub">This month</div>
        </div>
        <div className="stat-card expense">
          <div className="card-icon">💸</div>
          <div className="card-label">Total Expenses</div>
          <div className="card-value text-danger">{fmt(s.total_expenses)}</div>
          <div className="card-sub">This month</div>
        </div>
        <div className="stat-card balance">
          <div className="card-icon">🏦</div>
          <div className="card-label">Net Balance</div>
          <div className={`card-value ${s.balance >= 0 ? 'text-success' : 'text-danger'}`}>{fmt(s.balance)}</div>
          <div className="card-sub">Income − Expenses</div>
        </div>
        <div className="stat-card savings">
          <div className="card-icon">📈</div>
          <div className="card-label">Savings Rate</div>
          <div className="card-value text-warning">{s.savings_rate || 0}%</div>
          <div className="card-sub">Of income saved</div>
        </div>
      </div>

      {/* Charts */}
      <div className="charts-grid">
        <div className="chart-card" style={{ gridColumn: 'span 2' }}>
          <h3>📉 Income vs Expenses — Last 6 Months</h3>
          <Line data={lineData} options={chartOpts} />
        </div>
        <div className="chart-card">
          <h3>🍩 Spending by Category</h3>
          {cats.length > 0 ? <Doughnut data={pieData} options={pieOpts} /> : <div className="empty"><p>No expenses yet</p></div>}
        </div>
        <div className="chart-card">
          <h3>🕐 Recent Transactions</h3>
          {data?.recent_transactions?.length > 0 ? (
            <div>
              {data.recent_transactions.slice(0, 8).map((t, i) => (
                <div key={i} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '10px 0', borderBottom: '1px solid var(--border)' }}>
                  <div>
                    <div style={{ fontWeight: 600, fontSize: 14 }}>{t.category || t.source}</div>
                    <div style={{ fontSize: 12, color: 'var(--text3)' }}>{t.date}</div>
                  </div>
                  <span className={`font-bold ${t.transaction_type === 'income' ? 'text-success' : 'text-danger'}`}>
                    {t.transaction_type === 'income' ? '+' : '-'}{fmt(t.amount)}
                  </span>
                </div>
              ))}
            </div>
          ) : <div className="empty"><p>No transactions yet</p></div>}
        </div>
      </div>
    </div>
  )
}
