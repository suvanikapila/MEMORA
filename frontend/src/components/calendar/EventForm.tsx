import { useState } from 'react'
import type { FormEvent } from 'react'

import {
    Save,
    X,
    Loader2,
} from 'lucide-react'

import type {
    CalendarEvent,
    CalendarEventCreate,
} from '../../types/calendar'

import {
    toISTInput,
    fromISTInput,
} from '../../lib/calendarUtils'


interface EventFormProps {

    event?: CalendarEvent

    selectedDate: string

    disabled: boolean

    onSave: (data: CalendarEventCreate) => void

    onCancel: () => void
}


const inputClass = `
    w-full rounded-xl border
    border-[var(--border)]
    bg-[var(--surface)]
    px-4 py-3 text-sm outline-none
    focus:border-[#8ba879]
    disabled:opacity-50
`


export default function EventForm({
    event,
    selectedDate,
    disabled,
    onSave,
    onCancel,
}: EventFormProps) {

    const [title, setTitle] =
        useState(event?.title || '')

    const [description, setDescription] =
        useState(event?.description || '')

    const [location, setLocation] =
        useState(event?.location || '')

    const [start, setStart] =
        useState(

            event?.start.dateTime

                ? toISTInput(event.start.dateTime)

                : `${selectedDate}T10:00`
        )

    const [end, setEnd] =
        useState(

            event?.end.dateTime

                ? toISTInput(event.end.dateTime)

                : `${selectedDate}T11:00`
        )

    const [error, setError] =
        useState<string | null>(null)


    function handleSubmit(
        e: FormEvent<HTMLFormElement>
    ) {

        e.preventDefault()

        if (disabled) return

        setError(null)

        if (
            !title.trim() ||
            !start ||
            !end
        ) {

            setError(
                'Provide a title, start time and end time.'
            )

            return
        }

        try {

            const startTimestamp =
                fromISTInput(start)

            const endTimestamp =
                fromISTInput(end)

            if (
                Date.parse(endTimestamp) <=
                Date.parse(startTimestamp)
            ) {

                setError(
                    'End time must be after start time.'
                )

                return
            }

            onSave({

                title: title.trim(),

                description: description.trim(),

                location: location.trim(),

                start: startTimestamp,

                end: endTimestamp,
            })

        } catch {

            setError('Enter valid event dates and times.')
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

                    {event ? 'Edit event' : 'Create event'}

                </h2>

                <button
                    type="button"
                    disabled={disabled}
                    onClick={onCancel}
                    aria-label="Close event form"
                    className="rounded-lg p-2"
                >

                    <X size={20} />

                </button>

            </div>


            <div className="space-y-2">

                <label
                    htmlFor="calendar-title"
                    className="text-sm font-medium"
                >
                    Event title
                </label>

                <input
                    id="calendar-title"
                    required
                    autoFocus
                    maxLength={200}
                    value={title}
                    disabled={disabled}
                    onChange={e =>
                        setTitle(e.target.value)
                    }
                    placeholder="What are you planning?"
                    className={inputClass}
                />

            </div>


            <div className="grid gap-4 sm:grid-cols-2">

                <div className="space-y-2">

                    <label
                        htmlFor="calendar-start"
                        className="text-sm font-medium"
                    >
                        Start time (IST)
                    </label>

                    <input
                        id="calendar-start"
                        type="datetime-local"
                        required
                        value={start}
                        disabled={disabled}
                        onChange={e =>
                            setStart(e.target.value)
                        }
                        className={inputClass}
                    />

                </div>


                <div className="space-y-2">

                    <label
                        htmlFor="calendar-end"
                        className="text-sm font-medium"
                    >
                        End time (IST)
                    </label>

                    <input
                        id="calendar-end"
                        type="datetime-local"
                        required
                        value={end}
                        disabled={disabled}
                        onChange={e =>
                            setEnd(e.target.value)
                        }
                        className={inputClass}
                    />

                </div>

            </div>


            <div className="space-y-2">

                <label
                    htmlFor="calendar-location"
                    className="text-sm font-medium"
                >

                    Location

                </label>

                <input
                    id="calendar-location"
                    maxLength={500}
                    value={location}
                    disabled={disabled}
                    onChange={e =>
                        setLocation(e.target.value)
                    }
                    placeholder="Location or meeting venue"
                    className={inputClass}
                />

            </div>


            <div className="space-y-2">

                <label
                    htmlFor="calendar-description"
                    className="text-sm font-medium"
                >

                    Description

                </label>

                <textarea
                    id="calendar-description"
                    rows={4}
                    maxLength={5000}
                    value={description}
                    disabled={disabled}
                    onChange={e =>
                        setDescription(e.target.value)
                    }
                    placeholder="Additional event details..."
                    className={inputClass}
                />

            </div>


            {event?.recurring_event_id && (

                <p className="rounded-lg
                    bg-amber-500/10 p-3
                    text-xs text-amber-600">

                    You are editing this occurrence
                    only, not the entire recurring series.

                </p>
            )}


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
                        gap-2 rounded-xl
                        bg-[#164a41] px-5 py-3
                        text-sm font-semibold text-white
                        disabled:opacity-50"
                >

                    {disabled

                        ? <Loader2 size={17}
                            className="animate-spin" />

                        : <Save size={17} />
                    }

                    {event ? 'Save changes' : 'Create event'}

                </button>

            </div>

        </form>
    )
}