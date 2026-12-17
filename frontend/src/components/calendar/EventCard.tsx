import {
    CalendarDays,
    Clock,
    MapPin,
    Pencil,
    Trash2,
    Repeat,
} from 'lucide-react'

import type {
    CalendarEvent,
} from '../../types/calendar'

import {
    addDays,
    formatDay,
    formatEventTime,
} from '../../lib/calendarUtils'


interface EventCardProps {

    event: CalendarEvent

    disabled: boolean

    onEdit: () => void

    onDelete: () => void
}


export default function EventCard({
    event,
    disabled,
    onEdit,
    onDelete,
}: EventCardProps) {

    const allDay =
        Boolean(event.start.date)

    const editable =

        event.can_modify &&

        Boolean(
            event.start.dateTime &&
            event.end.dateTime
        )


    return (

        <article className="memora-card
            space-y-4 p-5">

            <div className="flex items-start
                gap-3">

                <div className="flex h-11 w-11
                    shrink-0 items-center
                    justify-center rounded-xl
                    bg-[#164a41] text-[#d5e88b]">

                    <CalendarDays size={21} />

                </div>

                <div className="min-w-0 flex-1">

                    <h3 className="break-words
                        font-semibold">

                        {event.title}

                    </h3>

                    <div className="mt-2 flex
                        flex-wrap items-center
                        gap-2 text-xs opacity-70">

                        {allDay && (

                            <span className="rounded-full
                                bg-[var(--surface-secondary)]
                                px-2.5 py-1">

                                All day

                            </span>
                        )}

                        {event.recurring_event_id && (

                            <span className="flex
                                items-center gap-1">

                                <Repeat size={13} />

                                Recurring event

                            </span>
                        )}

                        {!event.can_modify && (

                            <span>

                                Read-only

                            </span>
                        )}

                    </div>

                </div>

            </div>


            {/* TIME */}

            <div className="flex items-start
                gap-2 text-sm">

                <Clock size={17}
                    className="mt-0.5 shrink-0" />

                <div>

                    {allDay && event.start.date ? (

                        <>

                            <p>

                                {formatDay(event.start.date)}

                            </p>

                            {event.end.date &&
                                addDays(event.start.date, 1)
                                < event.end.date && (

                                    <p className="opacity-65">

                                        Until{' '}

                                        {formatDay(
                                            addDays(
                                                event.end.date,
                                                -1
                                            )
                                        )}

                                    </p>
                                )}

                        </>

                    ) : (

                        <>

                            {event.start.dateTime && (

                                <p>

                                    Starts:{' '}

                                    {formatEventTime(
                                        event.start.dateTime
                                    )}

                                    {' '}IST

                                </p>
                            )}

                            {event.end.dateTime && (

                                <p className="opacity-65">

                                    Ends:{' '}

                                    {formatEventTime(
                                        event.end.dateTime
                                    )}

                                    {' '}IST

                                </p>
                            )}

                        </>
                    )}

                </div>

            </div>


            {/* LOCATION */}

            {event.location && (

                <div className="flex items-center
                    gap-2 text-sm opacity-75">

                    <MapPin size={17}
                        className="shrink-0" />

                    <span className="break-words">

                        {event.location}

                    </span>

                </div>
            )}


            {/* DESCRIPTION */}

            {event.description && (

                <details className="rounded-lg
                    border border-[var(--border)]
                    p-3">

                    <summary className="cursor-pointer
                        text-xs font-semibold">

                        Event description

                    </summary>

                    <p className="mt-3 whitespace-pre-wrap
                        break-words text-sm opacity-75">

                        {event.description}

                    </p>

                </details>
            )}


            {/* ACTIONS */}

            {event.can_modify && (

                <div className="flex flex-wrap
                    gap-2 border-t
                    border-[var(--border)] pt-3">

                    {editable && (

                        <button
                            type="button"
                            disabled={disabled}
                            onClick={onEdit}
                            className="flex items-center
                                gap-2 rounded-xl border
                                border-[var(--border)]
                                px-4 py-2.5 text-xs
                                disabled:opacity-50"
                        >

                            <Pencil size={15} />

                            Edit

                        </button>
                    )}

                    <button
                        type="button"
                        disabled={disabled}
                        onClick={onDelete}
                        className="flex items-center
                            gap-2 rounded-xl px-4 py-2.5
                            text-xs text-red-600
                            disabled:opacity-50"
                    >

                        <Trash2 size={15} />

                        Delete

                    </button>

                </div>
            )}


            {allDay && event.can_modify && (

                <p className="text-xs opacity-60">

                    All-day event editing is not supported
                    in this version.

                </p>
            )}

        </article>
    )
}