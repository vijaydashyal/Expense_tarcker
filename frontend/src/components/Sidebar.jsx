import { NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { useTheme } from '../context/ThemeContext'

const NAV = [
  { to: '/',         icon: '📊', label: 'Dashboard'  },
  { to: '/expenses', icon: '💸', label: 'Expenses'   },
  { to: '/income',   icon: '💰', label: 'Income'     },
  { to: '/budgets',  icon: '🎯', label: 'Budgets'    },
  { to: '/reports',  icon: '📈', label: 'Reports'    },
]

export default function Sidebar({ collapsed, setCollapsed }) {
  const { user, logout } = useAuth()
  const { theme, toggle } = useTheme()
  const navigate = useNavigate()

  const handleLogout = () => { logout(); navigate('/login') }

  return (
    <aside className={`sidebar${collapsed ? ' collapsed' : ''}`}>
      {/* Logo */}
      <div className="sidebar-logo">
        <span className="logo-icon">💰</span>
        {!collapsed && <span className="logo-text">ExpenseTracker</span>}
      </div>

      {/* Nav links */}
      <nav style={{ flex: 1 }}>
        {NAV.map(({ to, icon, label }) => (
          <NavLink
            key={to} to={to} end={to === '/'}
            className={({ isActive }) => `nav-item${isActive ? ' active' : ''}`}
          >
            <span className="nav-icon">{icon}</span>
            {!collapsed && <span>{label}</span>}
          </NavLink>
        ))}
      </nav>

      {/* Footer: user + theme + collapse */}
      <div className="sidebar-footer">
        {!collapsed && (
          <div style={{ padding: '8px 12px', marginBottom: 8 }}>
            <div style={{ fontWeight: 600, fontSize: 14 }}>{user?.name}</div>
            <div style={{ fontSize: 12, color: 'var(--text3)' }}>{user?.email}</div>
          </div>
        )}
        <button className="nav-item" onClick={toggle} style={{ width: '100%', background: 'none', border: 'none', textAlign: 'left' }}>
          <span className="nav-icon">{theme === 'dark' ? '☀️' : '🌙'}</span>
          {!collapsed && <span>{theme === 'dark' ? 'Light Mode' : 'Dark Mode'}</span>}
        </button>
        <button className="nav-item" onClick={handleLogout} style={{ width: '100%', background: 'none', border: 'none', textAlign: 'left', color: 'var(--danger)' }}>
          <span className="nav-icon">🚪</span>
          {!collapsed && <span>Logout</span>}
        </button>
        <button className="collapse-btn" onClick={() => setCollapsed(c => !c)} style={{ width: '100%', textAlign: collapsed ? 'center' : 'left' }}>
          {collapsed ? '▶' : '◀'}
        </button>
      </div>
    </aside>
  )
}
