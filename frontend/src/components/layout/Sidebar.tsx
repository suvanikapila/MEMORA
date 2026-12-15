
import { NavLink } from 'react-router-dom'

import {
    LayoutDashboard,
    Brain,
    MessageCircle,
    CalendarDays,
    ListTodo,
    Zap,
    Plug,
    Settings,
    LogOut,
    X,
    Sparkles,
} from 'lucide-react'

import Logo from '../shared/Logo'

import { useAuth } from '../../context/AuthContext'
import { getInitials } from '../../lib/utils'

const workspaceLinks = [
    {
        label: 'Overview',
        path: '/dashboard',
        icon: LayoutDashboard,
    },
    {
        label: 'My memories',
        path: '/memories',
        icon: Brain,
    },
    {
        label: 'Ask MEMORA',
        path: '/ask',
        icon: MessageCircle,
    },
    {
        label: 'Calendar',
        path: '/calendar',
        icon: CalendarDays,
    },
    {
        label: 'Tasks & reminders',
        path: '/reminders',
        icon: ListTodo,
    },
]

const systemLinks = [
    {
        label: 'Agent actions',
        path: '/actions',
        icon: Zap,
    },
    {
        label: 'Integrations',
        path: '/integrations',
        icon: Plug,
    },
    {
        label: 'Settings',
        path: '/settings',
        icon: Settings,
    },
]

interface SidebarProps {
    onClose?: () => void
}

export default function Sidebar({
    onClose,
}: SidebarProps) {
    const { user, logout } = useAuth()

    const fullName =
        user?.full_name || 'MEMORA user'

    const initials = getInitials(fullName)

    function renderLinks(
        links: typeof workspaceLinks
    ) {
        return links.map((item) => {
            const Icon = item.icon

            return (
                <NavLink
                    key={item.path}
                    to={item.path}
                    end
                    onClick={onClose}
                    className={({ isActive }) =>
                        [
                            'group flex min-h-12 items-center gap-3',
                            'rounded-xl px-4 py-3 text-sm font-semibold',
                            'transition-all duration-200',
                            isActive
                                ? 'bg-[#D5E88B] text-[#164A41]'
                                : 'text-[#D1E2D8] hover:bg-white/10 hover:text-white',
                        ].join(' ')
                    }
                >
                    <Icon
                        size={20}
                        strokeWidth={1.8}
                        className="shrink-0"
                    />

                    <span>{item.label}</span>
                </NavLink>
            )
        })
    }

    return (
        <aside className="flex h-full w-full flex-col overflow-y-auto rounded-[28px] bg-[var(--sidebar)] p-5 text-[#F8F5EE]">

            <div className="flex items-center justify-between px-2 pb-9 pt-3">

                <Logo size={42} inverted />

                {onClose && (
                    <button
                        onClick={onClose}
                        aria-label="Close navigation"
                        className="rounded-xl p-2 hover:bg-white/10"
                    >
                        <X size={22} />
                    </button>
                )}
            </div>

            <nav
                aria-label="Main navigation"
                className="flex-1"
            >
                <p className="mb-3 px-4 text-[10px] font-extrabold uppercase tracking-[0.18em] text-[#AAC8B8]">
                    Workspace
                </p>

                <div className="space-y-1.5">
                    {renderLinks(workspaceLinks)}
                </div>

                <p className="mb-3 mt-8 px-4 text-[10px] font-extrabold uppercase tracking-[0.18em] text-[#AAC8B8]">
                    Intelligence & system
                </p>

                <div className="space-y-1.5">
                    {renderLinks(systemLinks)}
                </div>
            </nav>

            <div className="my-6 rounded-2xl border border-white/10 bg-white/5 p-4">

                <Sparkles
                    size={20}
                    color="#D5E88B"
                />

                <p className="mt-3 text-sm font-bold">
                    A little more clarity.
                </p>

                <p className="mt-1 text-xs leading-relaxed text-[#B9D1C3]">
                    Remember more. Worry less.
                </p>
            </div>

            <div className="border-t border-white/15 pt-5">

                <div className="flex items-center gap-3">

                    <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-2xl bg-[#E9CBA7] text-sm font-extrabold text-[#164A41]">
                        {initials}
                    </div>

                    <div className="min-w-0 flex-1">

                        <p className="truncate text-sm font-bold">
                            {fullName}
                        </p>

                        <p className="truncate text-[11px] text-[#B9D1C3]">
                            Personal workspace
                        </p>
                    </div>

                    <button
                        onClick={logout}
                        aria-label="Sign out"
                        title="Sign out"
                        className="rounded-xl p-2 text-[#C9DCD1] transition-colors hover:bg-white/10 hover:text-white"
                    >
                        <LogOut size={19} />
                    </button>
                </div>
            </div>
        </aside>
    )
}
