import {
    Circle,
    CheckCircle2,
    CalendarDays,
    Pencil,
    Trash2,
    ListTodo,
} from 'lucide-react'

import type {
    GoogleTask,
} from '../../types/productivity'


interface TaskCardProps {

    task: GoogleTask

    today: string

    disabled: boolean

    onToggle: () => void

    onEdit: () => void

    onDelete: () => void
}


function formatDueDate(value: string): string {

    const date = new Date(
        `${value.slice(0, 10)}T00:00:00Z`
    )

    if (Number.isNaN(date.getTime())) {

        return value.slice(0, 10)
    }

    return date.toLocaleDateString('en-IN', {

        day: 'numeric',

        month: 'short',

        year: 'numeric',

        timeZone: 'UTC',
    })
}


export default function TaskCard({
    task,
    today,
    disabled,
    onToggle,
    onEdit,
    onDelete,
}: TaskCardProps) {

    const completed =
        task.status === 'completed'

    const dueDate =
        task.due?.slice(0, 10)

    const overdue =
        !completed &&
        Boolean(dueDate && dueDate < today)

    const dueToday =
        !completed && dueDate === today


    return (

        <article className="memora-card flex
            items-start gap-4 p-4 sm:p-5">

            <button
                type="button"
                disabled={disabled}
                onClick={onToggle}
                aria-label={
                    completed
                        ? `Reopen ${task.title}`
                        : `Complete ${task.title}`
                }
                className="mt-1 shrink-0
                    rounded-full disabled:opacity-50"
            >

                {completed ? (

                    <CheckCircle2
                        size={24}
                        className="text-emerald-600"
                    />

                ) : (

                    <Circle
                        size={24}
                        className="opacity-60
                            hover:text-[#8ba879]"
                    />

                )}

            </button>


            <div className="min-w-0 flex-1
                space-y-2">

                <div className="flex flex-wrap
                    items-center gap-2">

                    <h3
                        className={`break-words
                            font-semibold
                            ${completed
                                ? 'line-through opacity-60'
                                : ''
                            }`}
                    >

                        {task.title || 'Untitled task'}

                    </h3>

                    {completed && (

                        <span className="rounded-full
                            bg-emerald-500/10
                            px-2.5 py-1 text-xs
                            text-emerald-600">

                            Completed

                        </span>
                    )}

                    {overdue && (

                        <span className="rounded-full
                            bg-red-500/10
                            px-2.5 py-1 text-xs
                            text-red-600">

                            Overdue

                        </span>
                    )}

                    {dueToday && (

                        <span className="rounded-full
                            bg-amber-500/10
                            px-2.5 py-1 text-xs
                            text-amber-600">

                            Due today

                        </span>
                    )}

                </div>


                {task.content && (

                    <p className="whitespace-pre-wrap
                        break-words text-sm opacity-70">

                        {task.content}

                    </p>
                )}


                <div className="flex flex-wrap
                    items-center gap-x-4 gap-y-2
                    text-xs opacity-70">

                    <span className="flex
                        items-center gap-1.5">

                        <ListTodo size={14} />

                        {task.task_list || 'Google Tasks'}

                    </span>

                    {task.due && (

                        <span className={`flex
                            items-center gap-1.5
                            ${overdue
                                ? 'text-red-600'
                                : ''
                            }`}>

                            <CalendarDays size={14} />

                            {formatDueDate(task.due)}

                        </span>
                    )}

                </div>

            </div>


            <div className="flex shrink-0 gap-1">

                <button
                    type="button"
                    disabled={disabled}
                    onClick={onEdit}
                    aria-label={`Edit ${task.title}`}
                    className="rounded-lg p-2
                        opacity-65 hover:opacity-100
                        hover:bg-[var(--surface-secondary)]
                        disabled:opacity-30"
                >

                    <Pencil size={17} />

                </button>

                <button
                    type="button"
                    disabled={disabled}
                    onClick={onDelete}
                    aria-label={`Delete ${task.title}`}
                    className="rounded-lg p-2
                        opacity-65 hover:opacity-100
                        hover:text-red-600
                        hover:bg-red-500/10
                        disabled:opacity-30"
                >

                    <Trash2 size={17} />

                </button>

            </div>

        </article>
    )
}