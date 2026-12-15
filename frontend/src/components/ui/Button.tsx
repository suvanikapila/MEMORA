
import type { ButtonHTMLAttributes } from 'react'
import { LoaderCircle } from 'lucide-react'

import { cn } from '../../lib/utils'

interface ButtonProps
    extends ButtonHTMLAttributes<HTMLButtonElement> {
    variant?: 'primary' | 'secondary' | 'outline' | 'ghost' | 'danger'
    size?: 'sm' | 'md' | 'lg'
    loading?: boolean
}

const variants = {
    primary:
        'bg-[var(--primary)] text-[var(--primary-text)] hover:bg-[var(--primary-hover)]',

    secondary:
        'bg-[#D5E88B] text-[#164A41] hover:bg-[#E4F2AE]',

    outline:
        'border border-[var(--border)] bg-transparent hover:bg-[var(--surface-hover)]',

    ghost:
        'bg-transparent hover:bg-[var(--surface-hover)]',

    danger:
        'bg-[var(--danger)] text-white',
}

const sizes = {
    sm: 'min-h-9 px-4 text-xs rounded-xl',
    md: 'min-h-11 px-5 text-sm rounded-xl',
    lg: 'min-h-14 px-7 text-base rounded-2xl',
}

export default function Button({
    children,
    className,
    variant = 'primary',
    size = 'md',
    loading = false,
    disabled,
    type = 'button',
    ...props
}: ButtonProps) {
    return (
        <button
            {...props}
            type={type}
            disabled={disabled || loading}
            aria-busy={loading}
            className={cn(
                'inline-flex items-center justify-center gap-2',
                'font-bold transition-all duration-200',
                'hover:-translate-y-0.5 active:scale-[0.98]',
                'disabled:translate-y-0 disabled:opacity-60',
                variants[variant],
                sizes[size],
                className
            )}
        >
            {loading && (
                <LoaderCircle
                    size={18}
                    className="animate-spin"
                    aria-hidden="true"
                />
            )}

            {children}
        </button>
    )
}
