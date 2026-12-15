
import { useId, useState } from 'react'

import type {
    InputHTMLAttributes,
    ReactNode,
} from 'react'

import { Eye, EyeOff } from 'lucide-react'

import { cn } from '../../lib/utils'

interface InputProps
    extends InputHTMLAttributes<HTMLInputElement> {
    label?: string
    error?: string
    hint?: string
    icon?: ReactNode
}

export default function Input({
    label,
    error,
    hint,
    icon,
    type = 'text',
    className,
    id,
    ...props
}: InputProps) {
    const generatedId = useId()
    const inputId = id || generatedId

    const [showPassword, setShowPassword] =
        useState(false)

    const isPassword = type === 'password'

    return (
        <div className="space-y-2">
            {label && (
                <label
                    htmlFor={inputId}
                    className="block text-sm font-bold"
                >
                    {label}
                </label>
            )}

            <div
                className={cn(
                    'flex min-h-14 items-center gap-3 rounded-2xl',
                    'border px-4 transition-all duration-200',
                    'focus-within:ring-2 focus-within:ring-[var(--primary)]',
                    'bg-[var(--surface)]',
                    error
                        ? 'border-[var(--danger)]'
                        : 'border-[var(--border)]'
                )}
            >
                {icon && (
                    <span className="shrink-0 text-[var(--text-muted)]">
                        {icon}
                    </span>
                )}

                <input
                    {...props}
                    id={inputId}
                    type={
                        isPassword && showPassword
                            ? 'text'
                            : type
                    }
                    aria-invalid={Boolean(error)}
                    aria-describedby={
                        error
                            ? `${inputId}-error`
                            : hint
                                ? `${inputId}-hint`
                                : undefined
                    }
                    className={cn(
                        'min-w-0 flex-1 bg-transparent py-3',
                        'text-sm font-medium outline-none',
                        'placeholder:text-[var(--text-muted)]',
                        'focus-visible:outline-none',
                        className
                    )}
                />

                {isPassword && (
                    <button
                        type="button"
                        onClick={() =>
                            setShowPassword((previous) => !previous)
                        }
                        aria-label={
                            showPassword
                                ? 'Hide password'
                                : 'Show password'
                        }
                        className="rounded-lg p-2 text-[var(--text-muted)] hover:bg-[var(--surface-hover)]"
                    >
                        {showPassword
                            ? <EyeOff size={18} />
                            : <Eye size={18} />}
                    </button>
                )}
            </div>

            {error && (
                <p
                    id={`${inputId}-error`}
                    role="alert"
                    className="text-xs font-semibold text-[var(--danger)]"
                >
                    {error}
                </p>
            )}

            {!error && hint && (
                <p
                    id={`${inputId}-hint`}
                    className="text-xs text-[var(--text-muted)]"
                >
                    {hint}
                </p>
            )}
        </div>
    )
}
