
import {
    createContext,
    useContext,
    useEffect,
    useState,
} from 'react'

import type { ReactNode } from 'react'

export type Theme = 'light' | 'dark' | 'system'

interface ThemeContextType {
    theme: Theme
    resolvedTheme: 'light' | 'dark'
    setTheme: (theme: Theme) => void
    toggleTheme: () => void
}

const ThemeContext = createContext<
    ThemeContextType | undefined
>(undefined)

function getSystemTheme(): 'light' | 'dark' {
    return window.matchMedia(
        '(prefers-color-scheme: dark)'
    ).matches
        ? 'dark'
        : 'light'
}

function getSavedTheme(): Theme {
    const saved = localStorage.getItem('memora-theme')

    if (
        saved === 'light' ||
        saved === 'dark' ||
        saved === 'system'
    ) {
        return saved
    }

    return 'system'
}

export function ThemeProvider({
    children,
}: {
    children: ReactNode
}) {
    const [theme, setTheme] = useState<Theme>(
        getSavedTheme
    )

    const [systemTheme, setSystemTheme] =
        useState(getSystemTheme)

    const resolvedTheme =
        theme === 'system' ? systemTheme : theme

    useEffect(() => {
        const media = window.matchMedia(
            '(prefers-color-scheme: dark)'
        )

        const handleChange = () => {
            setSystemTheme(
                media.matches ? 'dark' : 'light'
            )
        }

        media.addEventListener('change', handleChange)

        return () => {
            media.removeEventListener(
                'change',
                handleChange
            )
        }
    }, [])

    useEffect(() => {
        document.documentElement.classList.toggle(
            'dark',
            resolvedTheme === 'dark'
        )

        document.documentElement.style.colorScheme =
            resolvedTheme

        localStorage.setItem('memora-theme', theme)
    }, [theme, resolvedTheme])

    const toggleTheme = () => {
        setTheme(
            resolvedTheme === 'light' ? 'dark' : 'light'
        )
    }

    return (
        <ThemeContext.Provider
            value={{
                theme,
                resolvedTheme,
                setTheme,
                toggleTheme,
            }}
        >
            {children}
        </ThemeContext.Provider>
    )
}

export function useTheme() {
    const context = useContext(ThemeContext)

    if (!context) {
        throw new Error(
            'useTheme must be used within ThemeProvider'
        )
    }

    return context
}
