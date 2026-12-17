import {
    Target,
    AlertCircle,
    CalendarClock,
} from 'lucide-react'

import type {
    GoogleTask,
} from '../../types/productivity'

import {
    getTaskPriority,
    getPriorityTasks,
    PRIORITY_STYLES,
} from '../../lib/taskPriority'


interface TaskPrioritiesProps {

    tasks: GoogleTask[]

    today: string
}


export default function TaskPriorities({
    tasks,
    today,
}: TaskPrioritiesProps) {

    const priorities = getPriorityTasks(
        tasks,
        today,
        3,
    )

    const urgentCount = tasks.filter(task =>

        getTaskPriority(task, today).score >= 65

    ).length

    if (priorities.length === 0) {
        return null
    }

    return (

        <section className="memora-card
            space-y-5 p-5">

            <div className="flex flex-wrap
                items-center justify-between gap-3">

                <div className="flex items-center
                    gap-3">

                    <div className="flex h-11 w-11
                        items-center justify-center
                        rounded-xl bg-[#164a41]
                        text-[#d5e88b]">

                        <Target size={21} />

                    </div>

                    <div>

                        <h2 className="text-lg
                            font-semibold">

                            Your top priorities

                        </h2>

                        <p className="text-xs opacity-65">

                            Ranked by deadline urgency

                        </p>

                    </div>

                </div>

                {urgentCount > 0 && (

                    <span className="flex items-center
                        gap-2 rounded-full bg-orange-500/10
                        px-3 py-1.5 text-xs
                        font-medium text-orange-600">

                        <AlertCircle size={15} />

                        {urgentCount} urgent

                    </span>

                )}

            </div>

            <div className="space-y-3">

                {priorities.map(task => {

                    const priority = getTaskPriority(
                        task,
                        today,
                    )

                    return (

                        <div
                            key={`${task.task_list_id}:${task.external_id}`}
                            className="rounded-xl
                                border border-[var(--border)]
                                bg-[var(--surface-secondary)]
                                p-4"
                        >

                            <div className="flex
                                items-start justify-between
                                gap-3">

                                <h3 className="min-w-0
                                    break-words
                                    font-semibold">

                                    {task.title}

                                </h3>

                                <span className={`shrink-0
                                    rounded-full px-3 py-1
                                    text-xs font-semibold
                                    capitalize
                                    ${PRIORITY_STYLES[priority.level]}`}>

                                    {priority.level}

                                </span>

                            </div>

                            <div className="mt-2 flex
                                items-center gap-2
                                text-xs opacity-70">

                                <CalendarClock size={15} />

                                {priority.reason}

                            </div>

                            <div className="mt-4 space-y-2">

                                <div className="flex
                                    justify-between text-xs">

                                    <span>
                                        Urgency score
                                    </span>

                                    <span className="font-semibold">

                                        {priority.score}/100

                                    </span>

                                </div>

                                <div
                                    role="progressbar"
                                    aria-label="Task urgency score"
                                    aria-valuenow={priority.score}
                                    aria-valuemin={0}
                                    aria-valuemax={100}
                                    className="h-2 overflow-hidden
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

        </section>
    )
}