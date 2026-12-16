import axios from 'axios'

import {
    StreamRequestError,
} from '../lib/streamUtils'


const TOKEN_KEY = 'memora-access-token'


// AUTHENTICATION TOKEN

export function getAccessToken(): string | null {

    return sessionStorage.getItem(TOKEN_KEY)
}


export function saveAccessToken(token: string) {

    sessionStorage.setItem(TOKEN_KEY, token)
}


export function removeAccessToken() {

    sessionStorage.removeItem(TOKEN_KEY)
}


// SESSION EXPIRATION

export function expireSession(
    expectedToken?: string | null,
) {

    if (
        expectedToken !== undefined &&
        getAccessToken() !== expectedToken
    ) {

        return
    }

    removeAccessToken()

    window.dispatchEvent(
        new Event('memora-session-expired')
    )
}


// AXIOS CLIENT

export const api = axios.create({

    baseURL:
        import.meta.env.VITE_API_URL || '/api',

    timeout: 120_000,

    headers: {
        Accept: 'application/json',
    },
})


// AUTHENTICATION INTERCEPTOR

api.interceptors.request.use((config) => {

    const token = getAccessToken()

    if (token) {

        config.headers.Authorization =
            `Bearer ${token}`
    }

    return config
})


// RESPONSE INTERCEPTOR

api.interceptors.response.use(

    response => response,

    error => {

        if (error.response?.status === 401) {

            const url =
                error.config?.url || ''

            const isAuthenticationRequest =
                url === '/auth/login' ||
                url === '/auth/register'

            if (!isAuthenticationRequest) {

                const authorization =
                    error.config?.headers?.Authorization

                const requestToken =
                    typeof authorization === 'string' &&
                        authorization.startsWith('Bearer ')
                        ? authorization.slice(7)
                        : null

                expireSession(requestToken)
            }
        }

        return Promise.reject(error)
    }
)


// UNIFIED ERROR NORMALIZATION

export function getApiError(
    error: unknown,
): string {

    // STREAMING ERRORS

    if (error instanceof StreamRequestError) {

        if (
            error.code === 'http_error' &&
            error.statusCode >= 500
        ) {

            return 'Something went wrong on our side. Please try again.'
        }

        return error.message
    }


    // STANDARD AXIOS ERRORS

    if (axios.isAxiosError(error)) {

        const detail =
            error.response?.data?.detail

        if (typeof detail === 'string') {

            return detail
        }

        if (Array.isArray(detail)) {

            return detail
                .map(
                    item =>
                        item.msg || 'Invalid input'
                )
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


    // NATIVE FETCH ABORT

    if (
        error instanceof Error &&
        error.name === 'AbortError'
    ) {

        return 'Stopped waiting for the response.'
    }

    return 'Something went wrong. Please try again.'
}


export default api