import {
  lazy,
  Suspense,
} from 'react'

import type { ReactNode } from 'react'

import {
  Routes,
  Route,
  Navigate,
} from 'react-router-dom'



import {
  ProtectedRoute,
  GuestRoute,
} from './components/auth/ProtectedRoute'


// ==========================================
// LAZY-LOADED PAGES
// ==========================================

const LoginPage = lazy(
  () => import('./pages/LoginPage')
)

const RegisterPage = lazy(
  () => import('./pages/RegisterPage')
)

const DashboardPage = lazy(
  () => import('./pages/DashboardPage')
)

const MemoriesPage = lazy(
  () => import('./pages/MemoriesPage')
)

const AskPage = lazy(
  () => import('./pages/AskPage')
)

const ProductivityPage = lazy(
  () => import('./pages/ProductivityPage')
)

const CalendarPage = lazy(
  () => import('./pages/CalendarPage')
)

const WorkspacePlaceholder = lazy(
  () => import('./pages/WorkspacePlaceholder')
)

import { LoaderCircle } from 'lucide-react'

const AppLayout = lazy(
  () => import('./components/layout/AppLayout')
)

// ==========================================
// PAGE LOADING FALLBACK
// ==========================================

function PageLoading() {

  return (

    <div
      role="status"
      aria-live="polite"
      className="flex min-h-[50vh] flex-col
        items-center justify-center gap-3"
    >

      <LoaderCircle
        size={30}
        aria-hidden="true"
        className="animate-spin text-[#8ba879]"
      />

      <p className="text-sm opacity-70">

        Loading workspace...

      </p>

    </div>
  )
}


// ==========================================
// ROUTE-LEVEL SUSPENSE BOUNDARY
// ==========================================

function LazyPage({
  children,
}: {
  children: ReactNode
}) {

  return (

    <Suspense fallback={<PageLoading />}>

      {children}

    </Suspense>
  )
}


// ==========================================
// APPLICATION ROUTES
// ==========================================

export default function App() {

  return (

    <Routes>

      {/* PUBLIC AUTHENTICATION ROUTES */}

      <Route element={<GuestRoute />}>

        <Route
          path="/login"
          element={
            <LazyPage>
              <LoginPage />
            </LazyPage>
          }
        />

        <Route
          path="/register"
          element={
            <LazyPage>
              <RegisterPage />
            </LazyPage>
          }
        />

      </Route>


      {/* PROTECTED APPLICATION ROUTES */}

      <Route element={<ProtectedRoute />}>

        <Route element={
          <LazyPage>
            <AppLayout />
          </LazyPage>
        }>

          {/* DASHBOARD */}

          <Route
            path="/dashboard"
            element={
              <LazyPage>
                <DashboardPage />
              </LazyPage>
            }
          />

          {/* MEMORY LIBRARY */}

          <Route
            path="/memories"
            element={
              <LazyPage>
                <MemoriesPage />
              </LazyPage>
            }
          />

          {/* AI ASSISTANT */}

          <Route
            path="/ask"
            element={
              <LazyPage>
                <AskPage />
              </LazyPage>
            }
          />

          {/* LEGACY CHAT ROUTE */}

          <Route
            path="/chat"
            element={
              <Navigate to="/ask" replace />
            }
          />

          {/* CALENDAR */}

          <Route
            path="/calendar"
            element={
              <LazyPage>
                <CalendarPage />
              </LazyPage>
            }
          />

          {/* TASKS AND REMINDERS */}

          <Route
            path="/reminders"
            element={
              <LazyPage>
                <ProductivityPage />
              </LazyPage>
            }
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

          {/* AGENT ACTIONS */}

          <Route
            path="/actions"
            element={
              <LazyPage>
                <WorkspacePlaceholder />
              </LazyPage>
            }
          />

          {/* INTEGRATIONS */}

          <Route
            path="/integrations"
            element={
              <LazyPage>
                <WorkspacePlaceholder />
              </LazyPage>
            }
          />

          {/* SETTINGS */}

          <Route
            path="/settings"
            element={
              <LazyPage>
                <WorkspacePlaceholder />
              </LazyPage>
            }
          />

        </Route>

      </Route>


      {/* DEFAULT REDIRECT */}

      <Route
        path="/"
        element={
          <Navigate
            to="/dashboard"
            replace
          />
        }
      />


      {/* UNKNOWN ROUTES */}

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