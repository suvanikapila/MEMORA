
import { Link } from 'react-router-dom'

import {
    Brain,
    Mail,
    FileText,
    CalendarDays,
    ListTodo,
    NotebookPen,
    ArrowUpRight,
    Plus,
} from 'lucide-react'

import type {
    RecentMemory,
    MemorySource,
} from '../../types/briefing'

const sourceStyles = {
    note: {
        icon: NotebookPen,
        background: '#D5E88B',
        color: '#164A41',
    },

    email: {
        icon: Mail,
        background: '#E9CBA7',
        color: '#624C36',
    },

    document: {
        icon: FileText,
        background: '#DCE9DE',
        color: '#164A41',
    },

    calendar: {
        icon: CalendarDays,
        background: '#F8DED4',
        color: '#8A3C26',
    },

    task: {
        icon: ListTodo,
        background: '#EAE6D9',
        color: '#53635A',
    },
} satisfies Record<
    MemorySource,
    {
        icon: typeof Brain
        background: string
        color: string
    }
>

export default function RecentMemories({
    memories,
    loading,
}: {
    memories: RecentMemory[]
    loading: boolean
}) {
    return (
        <section className="memora-card min-w-0 p-5 md:p-6">

            <div className="mb-6 flex items-center justify-between gap-3">

                <div>
                    <h2 className="text-xl">
                        Recent memories
                    </h2>

                    <p className="mt-1 text-xs text-[var(--text-muted)]">
                        Recently updated information
                    </p>
                </div>

                <Link
                    to="/memories"
                    className="flex shrink-0 items-center gap-1 text-xs font-extrabold text-[var(--primary)] hover:underline"
                >
                    View all

                    <ArrowUpRight size={16} />
                </Link>
            </div>

            {loading ? (
                <div
                    aria-busy="true"
                    aria-label="Loading recent memories"
                    className="space-y-4"
                >
                    {[1, 2, 3, 4].map((item) => (
                        <div
                            key={item}
                            className="h-16 animate-pulse rounded-2xl bg-[var(--surface-secondary)]"
                        />
                    ))}
                </div>
            ) : memories.length === 0 ? (
                <div className="flex flex-col items-center py-10 text-center">

                    <div className="flex h-16 w-16 items-center justify-center rounded-[24px] bg-[var(--surface-secondary)] text-[var(--primary)]">
                        <Brain size={30} />
                    </div>

                    <h3 className="mt-5 text-base">
                        Your memory starts here.
                    </h3>

                    <p className="mt-2 max-w-xs text-sm text-[var(--text-secondary)]">
                        Capture a note or connect an integration to start building your personal memory.
                    </p>

                    <Link
                        to="/memories?new=1"
                        className="mt-5 inline-flex items-center gap-2 rounded-xl bg-[var(--primary)] px-5 py-3 text-sm font-bold text-[var(--primary-text)]"
                    >
                        <Plus size={17} />

                        Add a memory
                    </Link>
                </div>
            ) : (
                <div className="space-y-1">

                    {memories.slice(0, 5).map((memory) => {
                        const style =
                            sourceStyles[memory.source] ||
                            sourceStyles.note

                        const Icon = style.icon

                        return (
                            <Link
                                key={memory.note_id}
                                to={`/memories?note=${memory.note_id}`}
                                className="group flex items-center gap-3 rounded-2xl p-3 transition-colors hover:bg-[var(--surface-hover)]"
                            >
                                <div
                                    className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl"
                                    style={{
                                        background: style.background,
                                        color: style.color,
                                    }}
                                >
                                    <Icon size={21} />
                                </div>

                                <div className="min-w-0 flex-1">

                                    <p className="truncate text-sm font-bold">
                                        {memory.title}
                                    </p>

                                    <div className="mt-1 flex flex-wrap items-center gap-2 text-[11px] text-[var(--text-muted)]">

                                        <span className="capitalize">
                                            {memory.source}
                                        </span>

                                        <span>·</span>

                                        <span className="capitalize">
                                            {memory.category === 'unknown'
                                                ? 'Uncategorized'
                                                : memory.category}
                                        </span>

                                        <span>·</span>

                                        <span>
                                            {new Date(
                                                memory.created_at
                                            ).toLocaleDateString('en-IN', {
                                                day: 'numeric',
                                                month: 'short',
                                                timeZone: 'Asia/Kolkata',
                                            })}
                                        </span>
                                    </div>
                                </div>

                                <ArrowUpRight
                                    size={16}
                                    className="shrink-0 text-[var(--text-muted)] group-hover:text-[var(--primary)]"
                                />
                            </Link>
                        )
                    })}
                </div>
            )}
        </section>
    )
}
