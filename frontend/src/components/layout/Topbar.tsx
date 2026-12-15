
import { useState } from 'react'

import type { FormEvent } from 'react'

import {
    useLocation,
    useNavigate,
} from 'react-router-dom'

import {
    Search,
    Menu,
    Bell,
} from 'lucide-react'

import ThemeSwitcher from '../shared/ThemeSwitcher'

import { useAuth } from '../../context/AuthContext'
import { getInitials } from '../../lib/utils'
import { useBriefing } from '../../hooks/useBriefing'

const pageTitles: Record<string, string> = {
    '/dashboard': 'Overview',
    '/memories': 'My memories',
    '/ask': 'Ask MEMORA',
    '/calendar': 'Calendar',
    '/reminders': 'Tasks & reminders',
    '/actions': 'Agent actions',
    '/integrations': 'Integrations',
    '/settings': 'Settings',
}

export default function Topbar({
    onMenuClick,
}: {
    onMenuClick: () => void
}) {
    const navigate = useNavigate()
    const location = useLocation()

    const { user } = useAuth()
    const { data } = useBriefing()

    const [search, setSearch] = useState('')

    const reminderCount =
        data?.counts.pending_reminders ?? 0

    function handleSearch(
        event: FormEvent<HTMLFormElement>
    ) {
        event.preventDefault()

        const query = search.trim()

        if (!query) return

        navigate(
            `/memories?q=${encodeURIComponent(query)}`
        )

        setSearch('')
    }

    return (
        <header className="sticky top-0 z-30 border-b border-[var(--border)] bg-[var(--background)]/95 backdrop-blur-xl">

            <div className="flex min-h-20 items-center justify-between gap-4 px-4 md:px-8">

                <div className="flex items-center gap-3">

                    <button
                        onClick={onMenuClick}
                        aria-label="Open navigation"
                        className="rounded-xl p-2 hover:bg-[var(--surface-hover)] lg:hidden"
                    >
                        <Menu size={24} />
                    </button>

                    <h2 className="hidden text-base font-bold sm:block">
                        {pageTitles[location.pathname] || 'Workspace'}
                    </h2>
                </div>

                <div className="flex min-w-0 items-center gap-3 md:gap-4">

                    <form
                        onSubmit={handleSearch}
                        className="hidden items-center gap-3 rounded-xl border border-[var(--border)] bg-[var(--surface)] px-4 py-2.5 xl:flex"
                    >
                        <Search
                            size={18}
                            className="text-[var(--text-muted)]"
                        />

                        <input
                            value={search}
                            onChange={(event) =>
                                setSearch(event.target.value)
                            }
                            aria-label="Search your memories"
                            placeholder="Search your memories..."
                            className="w-44 bg-transparent text-sm outline-none placeholder:text-[var(--text-muted)]"
                        />
                    </form>

                    <button
                        onClick={() => navigate('/memories')}
                        aria-label="Open memory search"
                        className="rounded-xl p-2.5 hover:bg-[var(--surface-hover)] xl:hidden"
                    >
                        <Search size={21} />
                    </button>

                    <ThemeSwitcher />

                    <button
                        onClick={() => navigate('/reminders')}
                        aria-label={`Reminders: ${reminderCount} awaiting confirmation`}
                        title="Reminders"
                        className="relative rounded-xl border border-[var(--border)] bg-[var(--surface)] p-2.5 hover:bg-[var(--surface-hover)]"
                    >
                        <Bell size={20} />

                        {reminderCount > 0 && (
                            <span className="absolute -right-1 -top-1 flex min-h-5 min-w-5 items-center justify-center rounded-full bg-[#E87858] px-1 text-[10px] font-extrabold text-[#202824]">
                                {reminderCount > 99
                                    ? '99+'
                                    : reminderCount}
                            </span>
                        )}
                    </button>

                    <button
                        onClick={() => navigate('/settings')}
                        aria-label="Account settings"
                        title="Account settings"
                        className="hidden h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-[#D5E88B] text-sm font-extrabold text-[#164A41] sm:flex"
                    >
                        {getInitials(
                            user?.full_name || 'MEMORA user'
                        )}
                    </button>
                </div>
            </div>
        </header>
    )
}
