
import api from './api'

import type {
    User,
    LoginCredentials,
    RegisterCredentials,
    TokenResponse,
    ProfileUpdate,
} from '../types/auth'

export const authService = {
    async login(
        credentials: LoginCredentials
    ): Promise<TokenResponse> {
        const formData = new URLSearchParams()

        formData.append(
            'username',
            credentials.email
        )

        formData.append(
            'password',
            credentials.password
        )

        const response = await api.post<TokenResponse>(
            '/auth/login',
            formData,
            {
                headers: {
                    'Content-Type':
                        'application/x-www-form-urlencoded',
                },
            }
        )

        return response.data
    },

    async register(
        credentials: RegisterCredentials
    ): Promise<User> {
        const response = await api.post<User>(
            '/auth/register',
            credentials
        )

        return response.data
    },

    async getProfile(): Promise<User> {
        const response = await api.get<User>(
            '/auth/me'
        )

        return response.data
    },

    async updateProfile(
        data: ProfileUpdate
    ): Promise<User> {
        const response = await api.patch<User>(
            '/auth/me',
            data
        )

        return response.data
    },
}
