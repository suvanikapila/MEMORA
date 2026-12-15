
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'

import {
  QueryClient,
  QueryClientProvider,
} from '@tanstack/react-query'

import { Toaster } from 'sonner'

import '@fontsource-variable/manrope'
import '@fontsource-variable/plus-jakarta-sans'

import './index.css'

import App from './App.tsx'

import {
  ThemeProvider,
  useTheme,
} from './context/ThemeContext'

import { AuthProvider } from './context/AuthContext'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 30_000,
      retry: 1,
      refetchOnWindowFocus: false,
    },

    mutations: {
      retry: false,
    },
  },
})

function Application() {
  const { resolvedTheme } = useTheme()

  return (
    <>
      <App />

      <Toaster
        theme={resolvedTheme}
        position="bottom-right"
        richColors
        closeButton
      />
    </>
  )
}

createRoot(
  document.getElementById('root')!
).render(
  <StrictMode>
    <ThemeProvider>
      <QueryClientProvider client={queryClient}>
        <BrowserRouter>
          <AuthProvider>
            <Application />
          </AuthProvider>
        </BrowserRouter>
      </QueryClientProvider>
    </ThemeProvider>
  </StrictMode>
)
