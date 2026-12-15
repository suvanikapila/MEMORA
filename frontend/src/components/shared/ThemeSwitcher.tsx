
import { Sun, Moon, Monitor } from 'lucide-react'
import { motion } from 'motion/react'

import {
    useTheme,
    type Theme,
} from '../../context/ThemeContext'

const options = [
    { value: 'light', icon: Sun, label: 'Light' },
    { value: 'dark', icon: Moon, label: 'Dark' },
    { value: 'system', icon: Monitor, label: 'System' },
] as const

export default function ThemeSwitcher() {
    const { theme, setTheme } = useTheme()

    return (
        <div
            className="inline-flex items-center gap-1 rounded-full p-1"
            style={{
                background: 'var(--surface-secondary)',
                border: '1px solid var(--border)',
            }}
            role="group"
            aria-label="Appearance theme"
        >
            {options.map(({ value, icon: Icon, label }) => (
                <button
                    key={value}
                    type="button"
                    title={`${label} theme`}
                    aria-label={`${label} theme`}
                    aria-pressed={theme === value}
                    onClick={() => setTheme(value as Theme)}
                    className="relative flex h-10 w-10 items-center justify-center rounded-full"
                >
                    {theme === value && (
                        <motion.span
                            layoutId="theme-indicator"
                            className="absolute inset-0 rounded-full"
                            style={{
                                background: 'var(--primary)',
                            }}
                            transition={{
                                type: 'spring',
                                stiffness: 400,
                                damping: 30,
                            }}
                        />
                    )}

                    <Icon
                        size={17}
                        className="relative z-10"
                        style={{
                            color:
                                theme === value
                                    ? 'var(--primary-text)'
                                    : 'var(--text-secondary)',
                        }}
                    />
                </button>
            ))}
        </div>
    )
}
