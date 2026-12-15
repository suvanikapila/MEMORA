
import { useState } from 'react'

import { Link } from 'react-router-dom'

import {
    CalendarDays,
    ListTodo,
    Bell,
    Clock,
    CheckCircle2,
    ArrowUpRight,
} from 'lucide-react'

import type {
    DailyBriefing,
} from '../../types/briefing'

type Tab = 'events' | 'tasks' | 'reminders'

const tabs: {
    value: Tab
    label: string
}[] = [
        { value: 'events', label: 'Events' },
        { value: 'tasks', label: 'Tasks' },
        { value: 'reminders', label: 'Reminders' },
    ]

function formatDateTime(value: string) {
    return new Date(value).toLocaleString(
        'en-IN',
        {
            day: 'numeric',
            month: 'short',
            hour: 'numeric',
            minute: '2-digit',
            timeZone: 'Asia/Kolkata',
        }
    )
}

function formatDate(value: string) {
    return new Date(
        `${value}T00:00:00+05:30`
    ).toLocaleDateString('en-IN', {
        day: 'numeric',
        month: 'short',
        timeZone: 'Asia/Kolkata',
    })
}

export default function UpcomingCommitments({
    briefing,
    loading,
}: {
    briefing?: DailyBriefing
    loading: boolean
}) {
    const [tab, setTab] =
        useState<Tab>('events')

    const events = [
        ...(briefing?.today_meetings || []),
        ...(briefing?.upcoming_meetings || []),
    ]

    const tasks = [
        ...(briefing?.overdue_tasks || []).map(
            (task) => ({
                ...task,
                overdue: true,
            })
        ),

        ...(briefing?.open_tasks || []).map(
            (task) => ({
                ...task,
                overdue: false,
            })
        ),
    ]

    const reminders = [
        ...(briefing?.pending_reminders || []),
        ...(briefing?.active_reminders || []),
    ]

    const items = tab === 'events'
        ? events.map((event) => ({
            id: String(event.note_id),
            title: event.title,
            detail: formatDateTime(event.start),
            secondary: event.location,
            icon: CalendarDays,
            urgent: false,
            to: '/calendar',
        }))

        : tab === 'tasks'
            ? tasks.map((task) => ({
                id: String(task.note_id),
                title: task.title,
                detail: task.due_date
                    ? `Due ${formatDate(task.due_date)}`
                    : 'No deadline',
                secondary: task.overdue
                    ? 'Overdue'
                    : null,
                icon: ListTodo,
                urgent: task.overdue,
                to: '/reminders',
            }))

            : reminders.map((reminder) => ({
                id: reminder.reminder_id,
                title: reminder.title,
                detail: formatDateTime(
                    reminder.remind_at
                ),
                secondary:
                    reminder.status === 'pending'
                        ? 'Awaiting confirmation'
                        : reminder.status,
                icon: Bell,
                urgent:
                    reminder.priority === 'high' ||
                    reminder.status === 'triggered',
                to: '/reminders',
            }))

    return (
        <section
            id="commitments"
            className="memora-card scroll-mt-28 p-5 md:p-6"
        >
            <div className="flex items-center justify-between gap-3">

                <div>
                    <h2 className="text-xl">
                        Your commitments
                    </h2>

                    <p className="mt-1 text-xs text-[var(--text-muted)]">
                        Today and the next seven days
                    </p>
                </div>

                <Clock
                    size={22}
                    className="text-[var(--primary)]"
                />
            </div>

            <div
                role="group"
                aria-label="Commitment type"
                className="my-6 flex flex-wrap gap-1 rounded-xl bg-[var(--surface-secondary)] p-1"
            >
                {tabs.map((item) => (
                    <button
                        key={item.value}
                        onClick={() => setTab(item.value)}
                        aria-pressed={tab === item.value}
                        className={[
                            'flex-1 rounded-lg px-3 py-2.5',
                            'text-xs font-extrabold transition-colors',
                            tab === item.value
                                ? 'bg-[var(--primary)] text-[var(--primary-text)]'
                                : 'text-[var(--text-secondary)] hover:bg-[var(--surface-hover)]',
                        ].join(' ')}
                    >
                        {item.label}
                    </button>
                ))}
            </div>

            {loading ? (
                <div
                    aria-busy="true"
                    aria-label="Loading commitments"
                    className="space-y-3"
                >
                    {[1, 2, 3].map((item) => (
                        <div
                            key={item}
                            className="h-16 animate-pulse rounded-xl bg-[var(--surface-secondary)]"
                        />
                    ))}
                </div>
            ) : items.length === 0 ? (
                <div className="py-9 text-center">

                    <CheckCircle2
                        size={34}
                        className="mx-auto text-[var(--success)]"
                    />

                    <h3 className="mt-4 text-base">
                        All clear here.
                    </h3>

                    <p className="mt-2 text-sm text-[var(--text-secondary)]">
                        No {tab} in your current briefing.
                    </p>
                </div>
            ) : (
                <div className="space-y-2">

                    {items.slice(0, 5).map((item) => {
                        const Icon = item.icon

                        return (
                            <Link
                                key={item.id}
                                to={item.to}
                                className="flex items-center gap-3 rounded-xl border border-[var(--border)] p-3 transition-colors hover:bg-[var(--surface-hover)]"
                            >
                                <div
                                    className={[
                                        'flex h-10 w-10 shrink-0 items-center justify-center rounded-xl',
                                        item.urgent
                                            ? 'bg-[#F8DED4] text-[#8A3C26]'
                                            : 'bg-[var(--surface-secondary)] text-[var(--primary)]',
                                    ].join(' ')}
                                >
                                    <Icon size={19} />
                                </div>

                                <div className="min-w-0 flex-1">

                                    <p className="truncate text-sm font-bold">
                                        {item.title}
                                    </p>

                                    <p className="mt-1 text-xs text-[var(--text-muted)]">
                                        {item.detail}
                                    </p>

                                    {item.secondary && (
                                        <p
                                            className={[
                                                'mt-1 text-[11px] font-semibold capitalize',
                                                item.urgent
                                                    ? 'text-[var(--danger)]'
                                                    : 'text-[var(--text-secondary)]',
                                            ].join(' ')}
                                        >
                                            {item.secondary}
                                        </p>
                                    )}
                                </div>

                                <ArrowUpRight
                                    size={16}
                                    className="shrink-0 text-[var(--text-muted)]"
                                />
                            </Link>
                        )
                    })}
                </div>
            )}

            {items.length > 5 && (
                <Link
                    to={
                        tab === 'events'
                            ? '/calendar'
                            : '/reminders'
                    }
                    className="mt-5 block text-center text-xs font-bold text-[var(--primary)] hover:underline"
                >
                    View more {tab}
                </Link>
            )}
        </section>
    )
}
