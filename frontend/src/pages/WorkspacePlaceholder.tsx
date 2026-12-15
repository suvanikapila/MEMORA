
import {
    useLocation,
    Link,
    useSearchParams,
} from 'react-router-dom'

import {
    Brain,
    MessageCircle,
    CalendarDays,
    ListTodo,
    Zap,
    Plug,
    Settings,
    ArrowLeft,
} from 'lucide-react'

const pages = {
    '/memories': {
        title: 'My memories',
        description:
            'Capture, organize, search and manage your personal information.',
        icon: Brain,
        module: 5,
    },

    '/ask': {
        title: 'Ask MEMORA',
        description:
            'Interact with your intelligent memory through natural language.',
        icon: MessageCircle,
        module: 6,
    },

    '/calendar': {
        title: 'Calendar',
        description:
            'Explore upcoming meetings and calendar commitments.',
        icon: CalendarDays,
        module: 7,
    },

    '/reminders': {
        title: 'Tasks & reminders',
        description:
            'Manage deadlines, reminders and daily priorities.',
        icon: ListTodo,
        module: 7,
    },

    '/actions': {
        title: 'Agent actions',
        description:
            'Review and approve actions proposed by MEMORA.',
        icon: Zap,
        module: 8,
    },

    '/integrations': {
        title: 'Integrations',
        description:
            'Connect and manage external information sources.',
        icon: Plug,
        module: 8,
    },

    '/settings': {
        title: 'Settings',
        description:
            'Manage your account, preferences and privacy controls.',
        icon: Settings,
        module: 9,
    },
}

export default function WorkspacePlaceholder() {
    const location = useLocation()

    const [searchParams] = useSearchParams()

    const page =
        pages[
        location.pathname as keyof typeof pages
        ] || pages['/memories']

    const Icon = page.icon

    const initialQuestion =
        location.state?.initialQuestion

    const searchQuery =
        searchParams.get('q')

    return (
        <div className="animate-enter space-y-6">

            <div>
                <h1 className="memora-heading text-4xl">
                    {page.title}
                </h1>

                <p className="mt-3 text-[var(--text-secondary)]">
                    {page.description}
                </p>
            </div>

            <section className="memora-card flex min-h-[420px] flex-col items-center justify-center p-8 text-center">

                <div className="flex h-20 w-20 items-center justify-center rounded-[28px] bg-[#D5E88B] text-[#164A41]">
                    <Icon
                        size={36}
                        strokeWidth={1.7}
                    />
                </div>

                <h2 className="mt-6 text-2xl">
                    Taking shape.
                </h2>

                <p className="mt-3 max-w-md text-sm text-[var(--text-secondary)]">
                    This workspace is scheduled for Module {page.module}.
                    Its frontend functionality is not implemented yet.
                </p>

                {typeof initialQuestion === 'string' && (
                    <div className="mt-5 max-w-lg break-words rounded-2xl bg-[var(--surface-secondary)] p-4 text-sm">
                        Your question: {initialQuestion}
                    </div>
                )}

                {searchQuery && (
                    <div className="mt-5 max-w-lg break-words rounded-2xl bg-[var(--surface-secondary)] p-4 text-sm">
                        Search query: {searchQuery}
                    </div>
                )}

                <Link
                    to="/dashboard"
                    className="mt-7 inline-flex items-center gap-2 rounded-xl bg-[var(--primary)] px-5 py-3 text-sm font-bold text-[var(--primary-text)]"
                >
                    <ArrowLeft size={17} />

                    Back to overview
                </Link>
            </section>
        </div>
    )
}
