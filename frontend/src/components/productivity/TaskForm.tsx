import { useState } from 'react'
import type { FormEvent } from 'react'

import {
    Save,
    X,
    CalendarDays,
    Loader2,
} from 'lucide-react'

import type {
    GoogleTask,
    TaskFormData,
} from '../../types/productivity'


interface TaskFormProps {

    task?: GoogleTask

    disabled: boolean

    onSave: (data: TaskFormData) => void

    onCancel: () => void
}


const inputClass = `
    w-full rounded-xl border
    border-[var(--border)]
    bg-[var(--surface)]
    px-4 py-3 text-sm
    outline-none
    focus:border-[#8ba879]
    disabled:opacity-50
`


export default function TaskForm({
    task,
    disabled,
    onSave,
    onCancel,
}: TaskFormProps) {

    const [title, setTitle] = useState(
        task?.title ?? ''
    )

    const [notes, setNotes] = useState(
        task?.content ?? ''
    )

    const [dueDate, setDueDate] = useState(
        task?.due?.slice(0, 10) ?? ''
    )


    function handleSubmit(
        event: FormEvent<HTMLFormElement>
    ) {

        event.preventDefault()

        if (!title.trim() || disabled) return

        onSave({

            title: title.trim(),

            notes: notes.trim(),

            due_date: dueDate || null,
        })
    }


    return (

        <form
            onSubmit={handleSubmit}
            className="memora-card space-y-5 p-5"
        >

            <div className="flex items-center
                justify-between gap-3">

                <h2 className="text-lg font-semibold">

                    {task ? 'Edit task' : 'Create task'}

                </h2>

                <button
                    type="button"
                    disabled={disabled}
                    onClick={onCancel}
                    aria-label="Close task form"
                    className="rounded-lg p-2
                        hover:bg-[var(--surface-secondary)]"
                >
                    <X size={20} />
                </button>

            </div>


            <div className="space-y-2">

                <label
                    htmlFor="task-title"
                    className="text-sm font-medium"
                >
                    Task title
                </label>

                <input
                    id="task-title"
                    autoFocus
                    required
                    maxLength={200}
                    value={title}
                    disabled={disabled}
                    onChange={event =>
                        setTitle(event.target.value)
                    }
                    placeholder="What do you need to do?"
                    className={inputClass}
                />

                <p className="text-right
                    text-xs opacity-60">

                    {title.length}/200

                </p>

            </div>


            <div className="space-y-2">

                <label
                    htmlFor="task-notes"
                    className="text-sm font-medium"
                >
                    Notes
                </label>

                <textarea
                    id="task-notes"
                    rows={4}
                    maxLength={5000}
                    value={notes}
                    disabled={disabled}
                    onChange={event =>
                        setNotes(event.target.value)
                    }
                    placeholder="Add supporting details..."
                    className={inputClass}
                />

            </div>


            <div className="space-y-2">

                <label
                    htmlFor="task-due"
                    className="flex items-center
                        gap-2 text-sm font-medium"
                >
                    <CalendarDays size={16} />
                    Due date
                </label>

                <input
                    id="task-due"
                    type="date"
                    value={dueDate}
                    disabled={disabled}
                    onChange={event =>
                        setDueDate(event.target.value)
                    }
                    className={inputClass}
                />

                <p className="text-xs opacity-60">

                    Optional. Google Tasks stores a
                    calendar date rather than a
                    reminder time.

                </p>

            </div>


            <p className="text-xs opacity-70">

                {task
                    ? `Task list: ${task.task_list || 'Google Tasks'}`
                    : 'New tasks are saved to your default Google task list.'}

            </p>


            <div className="flex flex-wrap
                justify-end gap-2">

                <button
                    type="button"
                    disabled={disabled}
                    onClick={onCancel}
                    className="rounded-xl border
                        border-[var(--border)]
                        px-4 py-3 text-sm"
                >
                    Cancel
                </button>

                <button
                    type="submit"
                    disabled={
                        disabled || !title.trim()
                    }
                    className="flex items-center
                        justify-center gap-2 rounded-xl
                        bg-[#164a41] px-5 py-3
                        text-sm font-semibold text-white
                        disabled:opacity-50"
                >

                    {disabled
                        ? <Loader2
                            size={17}
                            className="animate-spin"
                        />
                        : <Save size={17} />
                    }

                    {task ? 'Save changes' : 'Create task'}

                </button>

            </div>

        </form>
    )
}