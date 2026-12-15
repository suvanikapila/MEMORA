
import { clsx } from 'clsx'
import type { ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'

export function cn(...inputs: ClassValue[]) {
    return twMerge(clsx(inputs))
}

export function getDisplayName(email: string): string {
    const name = email.split('@')[0]

    return name
        .replace(/[._-]+/g, ' ')
        .replace(/\d+/g, '')
        .trim()
        .replace(/\b\w/g, (char) => char.toUpperCase())
        || 'there'
}

export function getInitials(name: string): string {
    return name
        .trim()
        .split(/\s+/)
        .slice(0, 2)
        .map((part) => part[0]?.toUpperCase() || '')
        .join('')
}
