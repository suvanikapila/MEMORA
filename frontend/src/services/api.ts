
import axios from 'axios'

const TOKEN_KEY = 'memora-access-token'

export function getAccessToken(): string | null {
    return sessionStorage.getItem(TOKEN_KEY)
}

export function saveAccessToken(token: string) {
    sessionStorage.setItem(TOKEN_KEY, token)
}

export function removeAccessToken() {
    sessionStorage.removeItem(TOKEN_KEY)
}

export const api = axios.create({
    baseURL: import.meta.env.VITE_API_URL || '/api',

    timeout: 120_000,

    headers: {
        Accept: 'application/json',
    },
})

api.interceptors.request.use((config) => {
    const token = getAccessToken()

    if (token) {
        config.headers.Authorization = `Bearer ${token}`
    }

    return config
})

api.interceptors.response.use(
    (response) => response,

    (error) => {
        if (error.response?.status === 401) {
            const url = error.config?.url || ''

            const isAuthenticationRequest =
                url === '/auth/login' ||
                url === '/auth/register'

            if (!isAuthenticationRequest) {
                removeAccessToken()

                window.dispatchEvent(
                    new Event('memora-session-expired')
                )
            }
        }

        return Promise.reject(error)
    }
)

export function getApiError(error: unknown): string {
    if (axios.isAxiosError(error)) {
        const detail = error.response?.data?.detail

        if (typeof detail === 'string') {
            return detail
        }

        if (Array.isArray(detail)) {
            return detail
                .map((item) => item.msg || 'Invalid input')
                .join('. ')
        }

        if (error.code === 'ECONNABORTED') {
            return 'The request timed out. Please try again.'
        }

        if (!error.response) {
            return 'Unable to connect to MEMORA. Please check that the backend is running.'
        }

        if (error.response.status >= 500) {
            return 'Something went wrong on our side. Please try again.'
        }
    }

    return 'Something went wrong. Please try again.'
}

export default api
