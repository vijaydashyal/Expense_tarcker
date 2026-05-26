import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { Toaster } from 'react-hot-toast'
import { AuthProvider, useAuth } from './context/AuthContext'
import { ThemeProvider } from './context/ThemeContext'
import Sidebar from './components/Sidebar'
import Dashboard from './pages/Dashboard'
import Expenses from './pages/Expenses'
import Income from './pages/Income'
import Budgets from './pages/Budgets'
import Reports from './pages/Reports'
import Login from './pages/Login'
import Register from './pages/Register'
import { useState } from 'react'

function ProtectedLayout() {
  const { user } = useAuth()
  const [collapsed, setCollapsed] = useState(false)
  if (!user) return <Navigate to="/login" replace />
  return (
    <div className="app-layout">
      <Sidebar collapsed={collapsed} setCollapsed={setCollapsed} />
      <div className={`main-content${collapsed ? ' collapsed' : ''}`}>
        <Routes>
          <Route path="/"         element={<Dashboard />} />
          <Route path="/expenses" element={<Expenses />} />
          <Route path="/income"   element={<Income />} />
          <Route path="/budgets"  element={<Budgets />} />
          <Route path="/reports"  element={<Reports />} />
          <Route path="*"         element={<Navigate to="/" replace />} />
        </Routes>
      </div>
    </div>
  )
}

function PublicRoute({ children }) {
  const { user } = useAuth()
  return user ? <Navigate to="/" replace /> : children
}

export default function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <BrowserRouter>
          <Toaster position="top-right" toastOptions={{
            style: { background: 'var(--card)', color: 'var(--text)', border: '1px solid var(--border)' }
          }} />
          <Routes>
            <Route path="/login"    element={<PublicRoute><Login /></PublicRoute>} />
            <Route path="/register" element={<PublicRoute><Register /></PublicRoute>} />
            <Route path="/*"        element={<ProtectedLayout />} />
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </ThemeProvider>
  )
}
