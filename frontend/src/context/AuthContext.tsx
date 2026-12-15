
import {
    createContext,
    useContext,
    useEffect,
    useState,
} from 'react'

import type { ReactNode } from 'react'

import { useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'

import { authService } from '../services/authService'

import {
    getAccessToken,
    saveAccessToken,
    removeAccessToken,
} from '../services/api'

import type {
    User,
    LoginCredentials,
    RegisterCredentials,
} from '../types/auth'

interface AuthContextType {
    user: User | null
    isAuthenticated: boolean
    isLoading: boolean

    login: (
        credentials: LoginCredentials
    ) => Promise<void>

    register: (
        credentials: RegisterCredentials
    ) => Promise<void>

    updateProfile: (
        fullName: string
    ) => Promise<void>

    logout: () => void
}

const AuthContext = createContext<
    AuthContextType | undefined
>(undefined)

export function AuthProvider({
    children,
}: {
    children: ReactNode
}) {
    const [user, setUser] = useState<User | null>(null)

    const [isLoading, setIsLoading] = useState(true)

    const queryClient = useQueryClient()

    useEffect(() => {
        let active = true

        async function restoreSession() {
            if (!getAccessToken()) {
                if (active) setIsLoading(false)
                return
            }

            try {
                const profile =
                    await authService.getProfile()

                if (active) setUser(profile)
            } catch {
                if (active) {
                    removeAccessToken()
                    setUser(null)
                }
            } finally {
                if (active) setIsLoading(false)
            }
        }

        function handleSessionExpired() {
            removeAccessToken()
            setUser(null)
            queryClient.clear()

            toast.error('Your session has expired.', {
                description:
                    'Please sign in again to continue.',
            })
        }

        window.addEventListener(
            'memora-session-expired',
            handleSessionExpired
        )

        void restoreSession()

        return () => {
            active = false

            window.removeEventListener(
                'memora-session-expired',
                handleSessionExpired
            )
        }
    }, [queryClient])

    async function login(
        credentials: LoginCredentials
    ) {
        const response =
            await authService.login(credentials)

        queryClient.clear()

        saveAccessToken(response.access_token)

        try {
            const profile =
                await authService.getProfile()

            setUser(profile)
        } catch (error) {
            removeAccessToken()
            setUser(null)

            throw error
        }
    }

    async function register(
        credentials: RegisterCredentials
    ) {
        await authService.register(credentials)

        await login({
            email: credentials.email,
            password: credentials.password,
        })
    }

    async function updateProfile(
        fullName: string
    ) {
        const token = getAccessToken()

        const profile = await authService.updateProfile({
            full_name: fullName,
        })

        if (token && getAccessToken() === token) {
            setUser(profile)
        }
    }

    function logout() {
        removeAccessToken()

        setUser(null)

        queryClient.clear()

        toast.success('Signed out successfully.')
    }

    return (
        <AuthContext.Provider
            value={{
                user,
                isAuthenticated: Boolean(user),
                isLoading,
                login,
                register,
                updateProfile,
                logout,
            }}
        >
            {children}
        </AuthContext.Provider>
    )
}

export function useAuth() {
    const context = useContext(AuthContext)

    if (!context) {
        throw new Error(
            'useAuth must be used within AuthProvider'
        )
    }

    return context
}
