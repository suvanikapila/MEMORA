import {
    useCallback,
    useEffect,
    useMemo,
    useRef,
    useState,
} from 'react'

import {
    CalendarDays,
    ChevronLeft,
    ChevronRight,
    Plus,
    RefreshCw,
    Loader2,
    AlertCircle,
    CheckCircle2,
} from 'lucide-react'

import EventForm from '../components/calendar/EventForm'

import EventCard from '../components/calendar/EventCard'

import { calendarService } from '../services/calendarService'

import {
    ProductivityOperationError,
} from '../services/productivityService'

import { getApiError } from '../services/api'

import {
    addDays,
    getTodayIST,
    getMonthDays,
    moveMonth,
    formatMonth,
    formatDay,
    eventStart,
    eventEnd,
    occursOn,
    istTimestamp,
    toISTInput,
} from '../lib/calendarUtils'

import type {
    CalendarEvent,
    CalendarEventCreate,
} from '../types/calendar'

import type {
    GoogleActionResponse,
} from '../types/productivity'


const WEEKDAYS = [
    'Sun',
    'Mon',
    'Tue',
    'Wed',
    'Thu',
    'Fri',
    'Sat',
]


export default function CalendarPage() {

    // ======================================
    // STATE
    // ======================================

    const [today, setToday] =
        useState(getTodayIST)

    const [month, setMonth] =
        useState(
            () => `${getTodayIST().slice(0, 7)}-01`
        )

    const [selectedDate, setSelectedDate] =
        useState(getTodayIST)

    const [events, setEvents] =
        useState<CalendarEvent[]>([])

    const [agendaView, setAgendaView] =
        useState<'day' | 'upcoming'>('day')

    const [truncated, setTruncated] =
        useState(false)

    const [editor, setEditor] =
        useState<CalendarEvent | 'new' | null>(null)

    const [loading, setLoading] =
        useState(true)

    const [busy, setBusy] =
        useState(false)

    const [readError, setReadError] =
        useState<string | null>(null)

    const [operationError, setOperationError] =
        useState<string | null>(null)

    const [notice, setNotice] =
        useState<string | null>(null)


    // ======================================
    // REFERENCES
    // ======================================

    const mountedRef = useRef(false)

    const busyRef = useRef(false)

    const requestVersion = useRef(0)

    const editorRef = useRef<HTMLDivElement>(null)


    // ======================================
    // CALENDAR DATE RANGE
    // ======================================

    const days = useMemo(

        () => getMonthDays(month),

        [month]
    )

    const rangeStart = days[0]

    const rangeEnd = addDays(days[41], 1)


    // ======================================
    // LOAD EVENTS
    // ======================================

    const loadEvents = useCallback(async (
        signal?: AbortSignal
    ) => {

        if (!mountedRef.current) return

        const version = ++requestVersion.current

        setLoading(true)

        setReadError(null)

        try {

            const response =
                await calendarService.list(

                    rangeStart,

                    rangeEnd,

                    signal
                )

            if (
                !mountedRef.current ||
                version !== requestVersion.current
            ) {

                return
            }

            setEvents(response.events)

            setTruncated(response.truncated)

        } catch (error) {

            if (
                mountedRef.current &&
                version === requestVersion.current &&
                !signal?.aborted
            ) {

                setReadError(getApiError(error))
            }

        } finally {

            if (
                mountedRef.current &&
                version === requestVersion.current
            ) {

                setLoading(false)
            }
        }

    }, [rangeStart, rangeEnd])


    useEffect(() => {

        mountedRef.current = true

        const controller = new AbortController()

        void loadEvents(controller.signal)

        return () => {

            mountedRef.current = false

            requestVersion.current += 1

            controller.abort()
        }

    }, [loadEvents])


    useEffect(() => {

        const timer = window.setInterval(

            () => setToday(getTodayIST()),

            60_000
        )

        return () => window.clearInterval(timer)

    }, [])


    useEffect(() => {

        if (editor) {

            editorRef.current?.scrollIntoView({

                behavior: 'smooth',

                block: 'start',
            })
        }

    }, [editor])


    // ======================================
    // MONTH NAVIGATION
    // ======================================

    function changeMonth(direction: number) {

        if (busyRef.current) return

        const next = moveMonth(
            month,
            direction
        )

        setEditor(null)

        setMonth(next)

        setSelectedDate(next)

        setAgendaView('day')
    }


    function goToToday() {

        if (busyRef.current) return

        const current = getTodayIST()

        setEditor(null)

        setMonth(`${current.slice(0, 7)}-01`)

        setSelectedDate(current)

        setAgendaView('day')
    }


    function selectDay(day: string) {

        if (busyRef.current) return

        setEditor(null)

        setSelectedDate(day)

        setAgendaView('day')
    }


    // ======================================
    // MAP EVENTS TO CALENDAR DAYS
    // ======================================

    const eventsByDay = useMemo(() => {

        const map =
            new Map<string, CalendarEvent[]>()

        for (const day of days) {

            map.set(

                day,

                events.filter(
                    event => occursOn(event, day)
                )
            )
        }

        return map

    }, [days, events])


    // ======================================
    // SELECTED DAY / UPCOMING AGENDA
    // ======================================

    const agendaEvents = useMemo(() => {

        let results: CalendarEvent[]

        if (agendaView === 'day') {

            results = events.filter(

                event => occursOn(
                    event,
                    selectedDate
                )
            )

        } else {

            const nextMonth = moveMonth(
                month,
                1
            )

            results = events.filter(event =>

                eventEnd(event) > Date.now() &&

                eventStart(event) <
                istTimestamp(nextMonth) &&

                eventEnd(event) >
                istTimestamp(month)
            )
        }

        return results.sort(

            (a, b) => eventStart(a) - eventStart(b)
        )

    }, [
        events,
        agendaView,
        selectedDate,
        month,
        today,
    ])


    const disabled =
        busy || loading || Boolean(readError)


    // ======================================
    // SAFE EVENT MUTATIONS
    // ======================================

    async function runOperation(

        operation: () => Promise<GoogleActionResponse>,

        onSuccess?: () => boolean | void,
    ) {

        if (
            busyRef.current ||
            disabled ||
            !mountedRef.current
        ) {

            return
        }

        busyRef.current = true

        setBusy(true)

        setNotice(null)

        setOperationError(null)

        try {

            const result = await operation()

            if (!mountedRef.current) return

            setNotice(result.message)

            const reloadCurrent =
                onSuccess?.() !== false

            if (reloadCurrent) {

                await loadEvents()
            }

        } catch (error) {

            if (!mountedRef.current) return

            const message =
                error instanceof ProductivityOperationError

                    ? error.message

                    : getApiError(error)

            setOperationError(

                `${message} Check the refreshed calendar ` +
                'before retrying.'
            )

            await loadEvents()

        } finally {

            busyRef.current = false

            if (mountedRef.current) {

                setBusy(false)
            }
        }
    }


    // ======================================
    // CREATE / EDIT EVENT
    // ======================================

    function saveEvent(data: CalendarEventCreate) {

        if (!editor) return

        const current = editor

        if (
            current !== 'new' &&
            !current.can_modify
        ) {

            return
        }

        void runOperation(

            () => current === 'new'

                ? calendarService.create(data)

                : calendarService.update(

                    current.external_id,

                    data
                ),

            () => {

                setEditor(null)

                const day =
                    toISTInput(data.start).slice(0, 10)

                const targetMonth =
                    `${day.slice(0, 7)}-01`

                setSelectedDate(day)

                setAgendaView('day')

                if (targetMonth !== month) {

                    setMonth(targetMonth)

                    // Load the new month through useEffect.
                    return false
                }

                return true
            }
        )
    }


    // ======================================
    // DELETE EVENT
    // ======================================

    function deleteEvent(event: CalendarEvent) {

        if (
            disabled ||
            !event.can_modify ||
            busyRef.current
        ) {

            return
        }

        const message = event.recurring_event_id

            ? `Delete this occurrence of "${event.title}"?`

            : `Delete "${event.title}" from Google Calendar?`

        if (!window.confirm(message)) return

        void runOperation(

            () => calendarService.remove(
                event.external_id
            ),

            () => {

                setEditor(null)
            }
        )
    }


    // ======================================
    // PAGE
    // ======================================

    return (

        <div className="mx-auto w-full
            max-w-7xl space-y-6">

            {/* HEADER */}

            <header className="flex flex-wrap
                items-start justify-between gap-4">

                <div>

                    <p className="memora-label mb-2">

                        PRODUCTIVITY

                    </p>

                    <h1 className="memora-heading
                        text-3xl sm:text-4xl">

                        Calendar

                    </h1>

                    <p className="mt-2
                        text-sm opacity-70">

                        Manage your Google Calendar
                        events and schedule.

                    </p>

                </div>

                <div className="flex flex-wrap gap-2">

                    <button
                        type="button"
                        disabled={loading || busy}
                        onClick={() =>
                            void loadEvents()
                        }
                        className="flex items-center
                            gap-2 rounded-xl border
                            border-[var(--border)]
                            px-4 py-3 text-sm
                            disabled:opacity-50"
                    >

                        <RefreshCw
                            size={17}
                            className={
                                loading
                                    ? 'animate-spin'
                                    : ''
                            }
                        />

                        Refresh

                    </button>

                    <button
                        type="button"
                        disabled={disabled}
                        onClick={() => setEditor('new')}
                        className="flex items-center
                            gap-2 rounded-xl
                            bg-[#164a41] px-4 py-3
                            text-sm font-semibold
                            text-white disabled:opacity-50"
                    >

                        <Plus size={18} />

                        New event

                    </button>

                </div>

            </header>


            {/* FEEDBACK */}

            {notice && (

                <div role="status"
                    className="flex items-center gap-2
                    rounded-xl bg-emerald-500/10 p-4
                    text-sm text-emerald-600">

                    <CheckCircle2 size={18} />

                    {notice}

                </div>
            )}

            {(readError || operationError) && (

                <div role="alert"
                    className="space-y-2 rounded-xl
                    bg-red-500/10 p-4
                    text-sm text-[var(--danger)]">

                    <div className="flex items-center
                        gap-2 font-semibold">

                        <AlertCircle size={18} />

                        Calendar request incomplete

                    </div>

                    {readError && (

                        <p>

                            {readError} Check your
                            Google account connection.

                        </p>
                    )}

                    {operationError && (

                        <p>{operationError}</p>
                    )}

                </div>
            )}


            {/* CREATE / EDIT FORM */}

            {editor && (

                <div
                    ref={editorRef}
                    className="scroll-mt-6"
                >

                    <EventForm

                        key={
                            editor === 'new'
                                ? 'new'
                                : editor.external_id
                        }

                        event={
                            editor === 'new'
                                ? undefined
                                : editor
                        }

                        selectedDate={selectedDate}

                        disabled={disabled}

                        onSave={saveEvent}

                        onCancel={() => setEditor(null)}

                    />

                </div>
            )}


            {/* MONTHLY CALENDAR */}

            <section className="memora-card
                overflow-hidden">

                <div className="flex flex-wrap
                    items-center justify-between
                    gap-3 border-b
                    border-[var(--border)] p-4">

                    <div className="flex items-center gap-2">

                        <CalendarDays size={21} />

                        <h2 className="text-lg font-semibold">

                            {formatMonth(month)}

                        </h2>

                    </div>

                    <div className="flex items-center
                        gap-2">

                        <button
                            type="button"
                            disabled={busy}
                            aria-label="Previous month"
                            onClick={() => changeMonth(-1)}
                            className="rounded-lg border
                                border-[var(--border)] p-2"
                        >

                            <ChevronLeft size={18} />

                        </button>

                        <button
                            type="button"
                            disabled={busy}
                            onClick={goToToday}
                            className="rounded-lg border
                                border-[var(--border)]
                                px-3 py-2 text-sm"
                        >

                            Today

                        </button>

                        <button
                            type="button"
                            disabled={busy}
                            aria-label="Next month"
                            onClick={() => changeMonth(1)}
                            className="rounded-lg border
                                border-[var(--border)] p-2"
                        >

                            <ChevronRight size={18} />

                        </button>

                    </div>

                </div>


                {/* WEEKDAY HEADERS */}

                <div className="grid grid-cols-7
                    border-b border-[var(--border)]">

                    {WEEKDAYS.map(day => (

                        <div
                            key={day}
                            className="py-3 text-center
                                text-xs font-semibold
                                opacity-65"
                        >

                            {day}

                        </div>

                    ))}

                </div>


                {/* CALENDAR CELLS */}

                <div className="grid grid-cols-7">

                    {days.map(day => {

                        const currentMonth =
                            day.slice(0, 7) ===
                            month.slice(0, 7)

                        const dayEvents =
                            loading || readError

                                ? []

                                : eventsByDay.get(day) || []

                        const isToday =
                            day === today

                        const selected =
                            day === selectedDate

                        return (

                            <button
                                key={day}
                                type="button"
                                disabled={busy}
                                aria-pressed={selected}
                                aria-label={
                                    `${formatDay(day)}, ` +
                                    `${dayEvents.length} events`
                                }
                                onClick={() => selectDay(day)}
                                className={`min-h-[72px]
                                    min-w-0 space-y-1
                                    border-b border-r
                                    border-[var(--border)]
                                    p-1 text-left
                                    transition-colors
                                    sm:min-h-[110px] sm:p-2
                                    ${currentMonth
                                        ? ''
                                        : 'opacity-40'
                                    }
                                    ${selected
                                        ? 'bg-[#8ba879]/15'
                                        : 'hover:bg-[var(--surface-secondary)]'
                                    }`}
                            >

                                <span className={`inline-flex
                                    h-7 w-7 items-center
                                    justify-center
                                    rounded-full text-xs
                                    font-semibold
                                    ${isToday
                                        ? 'bg-[#164a41] text-white'
                                        : ''
                                    }`}>

                                    {Number(day.slice(8, 10))}

                                </span>


                                {/* EVENT INDICATORS */}

                                {dayEvents.slice(0, 2).map(

                                    event => (

                                        <span
                                            key={event.external_id}
                                            className="block truncate
                                                rounded-md
                                                bg-[#8ba879]/20
                                                px-1.5 py-1
                                                text-[10px]
                                                font-medium"
                                        >

                                            {event.title}

                                        </span>

                                    )
                                )}

                                {dayEvents.length > 2 && (

                                    <span className="block
                                        text-[10px] opacity-65">

                                        +{dayEvents.length - 2}
                                        {' '}more

                                    </span>
                                )}

                            </button>
                        )
                    })}

                </div>

            </section>


            {truncated && !loading && !readError && (

                <p className="text-xs text-amber-600">

                    The calendar retrieval limit was reached.
                    Additional events may exist in Google Calendar.

                </p>
            )}


            {/* EVENT AGENDA */}

            <section className="space-y-4">

                <div className="flex flex-wrap
                    items-center justify-between gap-3">

                    <h2 className="text-lg font-semibold">

                        {agendaView === 'day'

                            ? formatDay(selectedDate)

                            : `Upcoming in ${formatMonth(month)}`
                        }

                    </h2>

                    <div className="flex gap-2">

                        <button
                            type="button"
                            aria-pressed={agendaView === 'day'}
                            onClick={() => setAgendaView('day')}
                            className={`rounded-full
                                px-4 py-2 text-xs font-medium
                                ${agendaView === 'day'
                                    ? 'bg-[#164a41] text-white'
                                    : 'bg-[var(--surface-secondary)]'
                                }`}
                        >

                            Selected day

                        </button>

                        <button
                            type="button"
                            aria-pressed={
                                agendaView === 'upcoming'
                            }
                            onClick={() =>
                                setAgendaView('upcoming')
                            }
                            className={`rounded-full
                                px-4 py-2 text-xs font-medium
                                ${agendaView === 'upcoming'
                                    ? 'bg-[#164a41] text-white'
                                    : 'bg-[var(--surface-secondary)]'
                                }`}
                        >

                            Upcoming

                        </button>

                    </div>

                </div>


                {loading ? (

                    <div role="status"
                        className="flex items-center
                        justify-center gap-2 py-8
                        text-sm opacity-65">

                        <Loader2
                            size={20}
                            className="animate-spin"
                        />

                        Loading calendar events...

                    </div>

                ) : readError ? null : (

                    <>

                        {agendaEvents.length === 0 && (

                            <div className="memora-card
                                flex flex-col items-center
                                gap-3 p-10 text-center">

                                <CalendarDays
                                    size={40}
                                    className="opacity-40"
                                />

                                <h3 className="font-semibold">

                                    No scheduled events

                                </h3>

                                <p className="text-sm opacity-65">

                                    Select another date
                                    or create an event.

                                </p>

                            </div>
                        )}

                        {agendaEvents.map(event => (

                            <EventCard

                                key={event.external_id}

                                event={event}

                                disabled={disabled}

                                onEdit={() => setEditor(event)}

                                onDelete={() =>
                                    deleteEvent(event)
                                }

                            />

                        ))}

                    </>
                )}

            </section>

        </div>
    )
}