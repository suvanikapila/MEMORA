
export interface User {
    user_id: number
    full_name: string | null
    email: string
    is_active: boolean
    created_at: string
}

export interface LoginCredentials {
    email: string
    password: string
}

export interface RegisterCredentials {
    full_name: string
    email: string
    password: string
}

export interface ProfileUpdate {
    full_name: string
}

export interface TokenResponse {
    access_token: string
    token_type: string
}
