import { Link } from 'react-router-dom'

import {
    Target,
    ArrowRight,
    CheckCircle2,
    Clock,
} from 'lucide-react'

import type {
    DailyBriefing,
} from '../../types/briefing'

import {
    getTaskPriority,
    getPriorityTasks,
    PRIORITY_STYLES,
} from '../../lib/taskPriority'


interface DailyFocusProps {

    briefing: DailyBriefing
}


export default function DailyFocus({
    briefing,
}: DailyFocusProps) {

    const tasks = [

        ...briefing.overdue_tasks,

        ...briefing.open_tasks,

    ].map(task => ({

        ...task,

        due: task.due_date,
    }))

    // Prevent duplicate task entries.

    const uniqueTasks = Array.from(

        new Map(

            tasks.map(task => [
                task.note_id,
                task,
            ])

        ).values()
    )

    const priorities = getPriorityTasks(
        uniqueTasks,
        briefing.date,
        3,
    )


    return (

        <section className="memora-card
            space-y-5 p-5 sm:p-6">

            {/* HEADER */}

            <div className="flex items-center
                justify-between gap-3">

                <div className="flex items-center gap-3">

                    <div className="flex h-11 w-11
                        shrink-0 items-center
                        justify-center rounded-xl
                        bg-[#164a41] text-[#d5e88b]">

                        <Target size={22} />

                    </div>

                    <div>

                        <h2 className="text-lg
                            font-semibold">

                            Today's focus

                        </h2>

                        <p className="text-xs opacity-65">

                            Priorities from your daily briefing

                        </p>

                    </div>

                </div>

                <Link

                    to="/reminders?view=tasks"

                    aria-label="Open task workspace"

                    className="rounded-xl border
                        border-[var(--border)] p-2.5
                        hover:bg-[var(--surface-secondary)]"
                >

                    <ArrowRight size={18} />

                </Link>

            </div>


            {/* EMPTY STATE */}

            {priorities.length === 0 && (

                <div className="flex items-center
                    gap-3 rounded-xl
                    bg-emerald-500/5 p-4">

                    <CheckCircle2
                        size={23}
                        className="shrink-0 text-emerald-600"
                    />

                    <div>

                        <p className="text-sm
                            font-semibold">

                            You're all caught up!

                        </p>

                        <p className="mt-1 text-xs
                            opacity-65">

                            No open tasks in your current
                            briefing window.

                        </p>

                    </div>

                </div>

            )}


            {/* RANKED TASKS */}

            <div className="space-y-3">

                {priorities.map((task, index) => {

                    const priority = getTaskPriority(
                        task,
                        briefing.date,
                    )

                    return (

                        <div

                            key={task.note_id}

                            className="rounded-xl border
                                border-[var(--border)]
                                bg-[var(--surface-secondary)]
                                p-4"
                        >

                            <div className="flex
                                items-start gap-3">

                                <div className="flex h-8 w-8
                                    shrink-0 items-center
                                    justify-center rounded-lg
                                    bg-[var(--surface)]
                                    text-sm font-semibold">

                                    {index + 1}

                                </div>

                                <div className="min-w-0
                                    flex-1">

                                    <h3 className="break-words
                                        text-sm font-semibold">

                                        {task.title}

                                    </h3>

                                    <div className="mt-2 flex
                                        flex-wrap items-center
                                        gap-2 text-xs opacity-70">

                                        <Clock size={14} />

                                        {priority.reason}

                                    </div>

                                </div>

                                <span className={`shrink-0
                                    rounded-full px-2.5 py-1
                                    text-xs font-medium capitalize
                                    ${PRIORITY_STYLES[priority.level]}`}>

                                    {priority.level}

                                </span>

                            </div>


                            {/* SCORE */}

                            <div className="mt-4
                                space-y-2">

                                <div className="flex
                                    justify-between text-xs">

                                    <span className="opacity-65">

                                        Urgency score

                                    </span>

                                    <span className="font-semibold">

                                        {priority.score}/100

                                    </span>

                                </div>

                                <div
                                    role="progressbar"
                                    aria-label={`${task.title} urgency`}
                                    aria-valuemin={0}
                                    aria-valuemax={100}
                                    aria-valuenow={priority.score}
                                    className="h-1.5
                                        overflow-hidden
                                        rounded-full
                                        bg-black/10"
                                >

                                    <div

                                        className={`h-full
                                            rounded-full
                                            ${priority.level === 'critical'
                                                ? 'bg-red-500'
                                                : priority.level === 'high'
                                                    ? 'bg-orange-500'
                                                    : priority.level === 'medium'
                                                        ? 'bg-yellow-500'
                                                        : 'bg-blue-500'
                                            }`}

                                        style={{
                                            width: `${priority.score}%`,
                                        }}

                                    />

                                </div>

                            </div>

                        </div>
                    )
                })}

            </div>


            <p className="text-xs leading-relaxed
                opacity-60">

                Based on stored task deadlines as of
                {' '}{briefing.date}. Scores represent
                urgency, not personal importance.

                {(
                    briefing.counts.open_tasks >
                    briefing.open_tasks.length ||

                    briefing.counts.overdue_tasks >
                    briefing.overdue_tasks.length

                ) && (

                        ' Results are limited to tasks returned by the daily briefing.'

                    )}

            </p>

        </section>

    )
}