
import { Link } from 'react-router-dom'

import {
    ArrowUpRight,
} from 'lucide-react'

import type {
    LucideIcon,
} from 'lucide-react'

interface StatCardProps {
    label: string
    value?: number
    description: string
    icon: LucideIcon
    to: string
    tone?: 'default' | 'lime' | 'champagne' | 'coral'
}

const tones = {
    default: {
        background: 'var(--surface)',
        color: 'var(--text-primary)',
        muted: 'var(--text-secondary)',
        iconBackground: 'var(--surface-secondary)',
        iconColor: 'var(--primary)',
    },

    lime: {
        background: '#D5E88B',
        color: '#164A41',
        muted: '#40583C',
        iconBackground: '#164A41',
        iconColor: '#D5E88B',
    },

    champagne: {
        background: '#E9CBA7',
        color: '#202824',
        muted: '#624C36',
        iconBackground: '#F8F5EE',
        iconColor: '#164A41',
    },

    coral: {
        background: '#E87858',
        color: '#202824',
        muted: '#482D25',
        iconBackground: '#F8F5EE',
        iconColor: '#202824',
    },
}

export default function StatCard({
    label,
    value,
    description,
    icon: Icon,
    to,
    tone = 'default',
}: StatCardProps) {
    const palette = tones[tone]

    return (
        <Link
            to={to}
            className="group memora-interactive flex min-h-[180px] flex-col rounded-[24px] border border-[var(--border)] p-5"
            style={{
                background: palette.background,
                color: palette.color,
            }}
        >
            <div className="flex items-center justify-between">

                <div
                    className="flex h-11 w-11 items-center justify-center rounded-2xl"
                    style={{
                        background: palette.iconBackground,
                        color: palette.iconColor,
                    }}
                >
                    <Icon size={21} />
                </div>

                <ArrowUpRight
                    size={19}
                    className="transition-transform group-hover:-translate-y-1 group-hover:translate-x-1"
                />
            </div>

            <p className="mt-5 font-display text-4xl font-extrabold tracking-tight">
                {value ?? '—'}
            </p>

            <p className="mt-1 text-sm font-extrabold">
                {label}
            </p>

            <p
                className="mt-2 text-xs leading-relaxed"
                style={{
                    color: palette.muted,
                }}
            >
                {description}
            </p>
        </Link>
    )
}
