import { useState } from 'react'
import type { FormEvent } from 'react'

import {
    X,
    Save,
    Loader2,
} from 'lucide-react'

import type {
    ReminderCreate,
    ReminderPriority,
    ReminderResponse,
} from '../../types/reminder'


interface ReminderFormProps {

    reminder?: ReminderResponse

    disabled: boolean

    onSave: (data: ReminderCreate) => void

    onCancel: () => void
}


function toLocalInput(
    value?: string | null,
): string {

    if (!value) return ''

    const date = new Date(value)

    if (Number.isNaN(date.getTime())) return ''

    const parts = new Intl.DateTimeFormat(
        'en-IN',
        {
            timeZone: 'Asia/Kolkata',
            year: 'numeric',
            month: '2-digit',
            day: '2-digit',
            hour: '2-digit',
            minute: '2-digit',
            hourCycle: 'h23',
        }
    ).formatToParts(date)

    const get = (name: string) =>
        parts.find(part => part.type === name)?.value

    return (
        `${get('year')}-${get('month')}-${get('day')}` +
        `T${get('hour')}:${get('minute')}`
    )
}


function toTimestamp(value: string): string {

    return new Date(
        `${value}+05:30`
    ).toISOString()
}


const inputClass = `
    w-full rounded-xl border
    border-[var(--border)]
    bg-[var(--surface)]
    px-4 py-3 text-sm outline-none
    focus:border-[#8ba879]
    disabled:opacity-50
`


export default function ReminderForm({
    reminder,
    disabled,
    onSave,
    onCancel,
}: ReminderFormProps) {

    const [title, setTitle] =
        useState(reminder?.title || '')

    const [description, setDescription] =
        useState(reminder?.description || '')

    const [remindAt, setRemindAt] =
        useState(() =>
            toLocalInput(reminder?.remind_at) ||
            toLocalInput(
                new Date(
                    Date.now() + 60 * 60 * 1000
                ).toISOString()
            )
        )

    const [deadline, setDeadline] =
        useState(
            toLocalInput(reminder?.deadline_at)
        )

    const [priority, setPriority] =
        useState<ReminderPriority>(
            reminder?.priority || 'medium'
        )

    const [error, setError] =
        useState<string | null>(null)


    function handleSubmit(
        event: FormEvent<HTMLFormElement>
    ) {

        event.preventDefault()

        if (disabled) return

        setError(null)

        if (!title.trim() || !remindAt) {

            setError(
                'Provide a title and reminder time.'
            )

            return
        }

        try {

            const remindTimestamp =
                toTimestamp(remindAt)

            const deadlineTimestamp =
                deadline
                    ? toTimestamp(deadline)
                    : null

            if (
                Date.parse(remindTimestamp) <=
                Date.now()
            ) {

                setError(
                    'Reminder time must be in the future.'
                )

                return
            }

            if (
                deadlineTimestamp &&
                Date.parse(remindTimestamp) >
                Date.parse(deadlineTimestamp)
            ) {

                setError(
                    'Reminder cannot be after its deadline.'
                )

                return
            }

            onSave({

                title: title.trim(),

                description:
                    description.trim() || null,

                remind_at: remindTimestamp,

                deadline_at: deadlineTimestamp,

                priority,

                timezone: 'Asia/Kolkata',
            })

        } catch {

            setError('Enter a valid date and time.')
        }
    }


    return (

        <form
            onSubmit={handleSubmit}
            className="memora-card space-y-5 p-5"
        >

            <div className="flex items-center
                justify-between">

                <h2 className="text-lg font-semibold">

                    {reminder
                        ? 'Edit reminder'
                        : 'New reminder'}

                </h2>

                <button
                    type="button"
                    disabled={disabled}
                    onClick={onCancel}
                    aria-label="Close reminder form"
                    className="rounded-lg p-2"
                >

                    <X size={20} />

                </button>

            </div>


            <div className="space-y-2">

                <label htmlFor="reminder-title"
                    className="text-sm font-medium">

                    Title

                </label>

                <input
                    id="reminder-title"
                    required
                    maxLength={200}
                    disabled={disabled}
                    value={title}
                    onChange={e =>
                        setTitle(e.target.value)
                    }
                    placeholder="What should I remind you about?"
                    className={inputClass}
                />

            </div>


            <div className="space-y-2">

                <label htmlFor="reminder-description"
                    className="text-sm font-medium">

                    Description

                </label>

                <textarea
                    id="reminder-description"
                    rows={3}
                    maxLength={5000}
                    disabled={disabled}
                    value={description}
                    onChange={e =>
                        setDescription(e.target.value)
                    }
                    className={inputClass}
                />

            </div>


            <div className="grid gap-4 sm:grid-cols-2">

                <div className="space-y-2">

                    <label htmlFor="reminder-time"
                        className="text-sm font-medium">

                        Reminder time (IST)

                    </label>

                    <input
                        id="reminder-time"
                        type="datetime-local"
                        required
                        disabled={disabled}
                        value={remindAt}
                        onChange={e =>
                            setRemindAt(e.target.value)
                        }
                        className={inputClass}
                    />

                </div>


                <div className="space-y-2">

                    <label htmlFor="reminder-deadline"
                        className="text-sm font-medium">

                        Deadline (optional, IST)

                    </label>

                    <input
                        id="reminder-deadline"
                        type="datetime-local"
                        disabled={disabled}
                        value={deadline}
                        onChange={e =>
                            setDeadline(e.target.value)
                        }
                        className={inputClass}
                    />

                </div>

            </div>


            <div className="space-y-2">

                <label htmlFor="reminder-priority"
                    className="text-sm font-medium">

                    Priority

                </label>

                <select
                    id="reminder-priority"
                    disabled={disabled}
                    value={priority}
                    onChange={e =>
                        setPriority(
                            e.target.value as ReminderPriority
                        )
                    }
                    className={inputClass}
                >

                    <option value="low">Low</option>

                    <option value="medium">Medium</option>

                    <option value="high">High</option>

                </select>

            </div>


            {error && (

                <p role="alert"
                    className="text-sm
                    text-[var(--danger)]">

                    {error}

                </p>
            )}


            <div className="flex justify-end gap-2">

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
                    disabled={disabled}
                    className="flex items-center
                        gap-2 rounded-xl bg-[#164a41]
                        px-5 py-3 text-sm
                        font-semibold text-white
                        disabled:opacity-50"
                >

                    {disabled
                        ? <Loader2 size={17}
                            className="animate-spin" />
                        : <Save size={17} />
                    }

                    {reminder
                        ? 'Save changes'
                        : 'Schedule reminder'}

                </button>

            </div>

        </form>
    )
}