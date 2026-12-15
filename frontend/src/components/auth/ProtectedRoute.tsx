
import {
    Navigate,
    Outlet,
} from 'react-router-dom'

import { LoaderCircle } from 'lucide-react'

import { useAuth } from '../../context/AuthContext'

import Logo from '../shared/Logo'

function LoadingScreen() {
    return (
        <div className="flex min-h-screen flex-col items-center justify-center gap-6">
            <Logo size={64} />

            <LoaderCircle
                size={28}
                className="animate-spin text-[var(--primary)]"
            />

            <p className="text-sm text-[var(--text-secondary)]">
                Preparing your memories...
            </p>
        </div>
    )
}

export function ProtectedRoute() {
    const {
        isAuthenticated,
        isLoading,
    } = useAuth()

    if (isLoading) {
        return <LoadingScreen />
    }

    return isAuthenticated
        ? <Outlet />
        : <Navigate to="/login" replace />
}

export function GuestRoute() {
    const {
        isAuthenticated,
        isLoading,
    } = useAuth()

    if (isLoading) {
        return <LoadingScreen />
    }

    return isAuthenticated
        ? <Navigate to="/dashboard" replace />
        : <Outlet />
}
