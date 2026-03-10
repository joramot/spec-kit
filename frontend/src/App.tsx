import { Route, Routes } from 'react-router-dom'
import { Layout } from './components/shared/Layout'
import { ProtectedRoute } from './components/shared/ProtectedRoute'
import { LoginPage } from './pages/LoginPage'
import { AssetsPage } from './pages/AssetsPage'
import { WorkOrdersPage } from './pages/WorkOrdersPage'
import { MaintenancePage } from './pages/MaintenancePage'
import { DashboardPage } from './pages/DashboardPage'
import { ReportsPage } from './pages/ReportsPage'

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route element={<ProtectedRoute />}>
        <Route element={<Layout />}>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/assets/*" element={<AssetsPage />} />
          <Route path="/work-orders/*" element={<WorkOrdersPage />} />
          <Route path="/maintenance/*" element={<MaintenancePage />} />
          <Route path="/reports/*" element={<ReportsPage />} />
        </Route>
      </Route>
    </Routes>
  )
}
