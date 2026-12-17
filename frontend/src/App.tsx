import {
  Routes,
  Route,
  Navigate,
} from 'react-router-dom'

import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import DashboardPage from './pages/DashboardPage'
import MemoriesPage from './pages/MemoriesPage'
import AskPage from './pages/AskPage'
import ProductivityPage from './pages/ProductivityPage'
import WorkspacePlaceholder from './pages/WorkspacePlaceholder'
import CalendarPage from './pages/CalendarPage'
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

          <Route
            path="/dashboard"
            element={<DashboardPage />}
          />

          <Route
            path="/memories"
            element={<MemoriesPage />}
          />

          <Route
            path="/ask"
            element={<AskPage />}
          />

          <Route
            path="/chat"
            element={
              <Navigate to="/ask" replace />
            }
          />

          <Route
            path="/calendar"
            element={<CalendarPage />}
          />

          {/* TASKS AND REMINDERS */}

          <Route
            path="/reminders"
            element={<ProductivityPage />}
          />

          <Route
            path="/tasks"
            element={
              <Navigate
                to="/reminders"
                replace
              />
            }
          />

          <Route
            path="/actions"
            element={<WorkspacePlaceholder />}
          />

          <Route
            path="/integrations"
            element={<WorkspacePlaceholder />}
          />

          <Route
            path="/settings"
            element={<WorkspacePlaceholder />}
          />

        </Route>

      </Route>


      <Route
        path="/"
        element={
          <Navigate
            to="/dashboard"
            replace
          />
        }
      />

      <Route
        path="*"
        element={
          <Navigate
            to="/dashboard"
            replace
          />
        }
      />

    </Routes>
  )
}