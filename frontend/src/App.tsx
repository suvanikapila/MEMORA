
import {
  Routes,
  Route,
  Navigate,
} from 'react-router-dom'

import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import DashboardPage from './pages/DashboardPage'
import MemoriesPage from './pages/MemoriesPage'
import WorkspacePlaceholder from './pages/WorkspacePlaceholder'

import AppLayout from './components/layout/AppLayout'

import {
  ProtectedRoute,
  GuestRoute,
} from './components/auth/ProtectedRoute'

export default function App() {
  return (
    <Routes>

      {/* PUBLIC AUTHENTICATION ROUTES */}

      <Route element={<GuestRoute />}>

        <Route
          path="/login"
          element={<LoginPage />}
        />

        <Route
          path="/register"
          element={<RegisterPage />}
        />

      </Route>

      {/* PROTECTED APPLICATION ROUTES */}

      <Route element={<ProtectedRoute />}>

        <Route element={<AppLayout />}>

          {/* DASHBOARD */}

          <Route
            path="/dashboard"
            element={<DashboardPage />}
          />

          {/* MEMORY LIBRARY */}

          <Route
            path="/memories"
            element={<MemoriesPage />}
          />

          {/* AI ASSISTANT */}

          <Route
            path="/ask"
            element={<WorkspacePlaceholder />}
          />

          {/* LEGACY CHAT ROUTE */}

          <Route
            path="/chat"
            element={<Navigate to="/ask" replace />}
          />

          {/* CALENDAR */}

          <Route
            path="/calendar"
            element={<WorkspacePlaceholder />}
          />

          {/* TASKS AND REMINDERS */}

          <Route
            path="/reminders"
            element={<WorkspacePlaceholder />}
          />

          {/* AGENT ACTIONS */}

          <Route
            path="/actions"
            element={<WorkspacePlaceholder />}
          />

          {/* INTEGRATIONS */}

          <Route
            path="/integrations"
            element={<WorkspacePlaceholder />}
          />

          {/* SETTINGS */}

          <Route
            path="/settings"
            element={<WorkspacePlaceholder />}
          />

        </Route>

      </Route>

      {/* DEFAULT REDIRECT */}

      <Route
        path="/"
        element={
          <Navigate to="/dashboard" replace />
        }
      />

      {/* UNKNOWN ROUTES */}

      <Route
        path="*"
        element={
          <Navigate to="/dashboard" replace />
        }
      />

    </Routes>
  )
}
