import {
    useCallback,
    useEffect,
    useMemo,
    useRef,
    useState,
} from 'react'

import {
    Bell,
    Plus,
    RefreshCw,
    Search,
    Loader2,
    AlertCircle,
    CheckCircle2,
} from 'lucide-react'

import ReminderForm from
    '../components/productivity/ReminderForm'

import ReminderCard from
    '../components/productivity/ReminderCard'

import { reminderService } from
    '../services/reminderService'

import { getApiError } from '../services/api'

import type {
    ReminderResponse,
    ReminderCreate,
    ReminderFilter,
    ReminderPriority,
    ReminderDecision,
} from '../types/reminder'


const FILTERS: {
    value: ReminderFilter
    label: string
}[] = [

        { value: 'all', label: 'All reminders' },

        { value: 'pending', label: 'Pending review' },

        { value: 'scheduled', label: 'Scheduled' },

        { value: 'triggered', label: 'Due' },

        { value: 'delivered', label: 'Delivered' },

        { value: 'dismissed', label: 'Dismissed' },

        { value: 'cancelled', label: 'Cancelled' },

        { value: 'failed', label: 'Failed' },
    ]


export default function RemindersPage() {

    // ======================================
    // STATE
    // ======================================

    const [reminders, setReminders] =
        useState<ReminderResponse[]>([])

    const [filter, setFilter] =
        useState<ReminderFilter>('all')

    const [priority, setPriority] =
        useState<ReminderPriority | 'all'>('all')

    const [query, setQuery] =
        useState('')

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

    const [editor, setEditor] =
        useState<ReminderResponse | 'new' | null>(null)


    // ======================================
    // REFERENCES
    // ======================================

    const mountedRef = useRef(false)

    const busyRef = useRef(false)

    const requestVersion = useRef(0)

    const editorRef = useRef<HTMLDivElement>(null)


    // ======================================
    // SCROLL TO CREATE / EDIT FORM
    // ======================================

    useEffect(() => {

        if (editor) {

            editorRef.current?.scrollIntoView({

                behavior: 'smooth',

                block: 'start',
            })
        }

    }, [editor])


    // ======================================
    // REMINDER RETRIEVAL
    // ======================================

    const loadReminders = useCallback(async (
        signal?: AbortSignal
    ) => {

        if (!mountedRef.current) return

        const version = ++requestVersion.current

        setLoading(true)

        setReadError(null)

        try {

            const response =
                await reminderService.list(
                    filter,
                    signal
                )

            if (
                !mountedRef.current ||
                version !== requestVersion.current
            ) {

                return
            }

            setReminders(response.reminders)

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

    }, [filter])


    // ======================================
    // INITIAL LOAD AND FILTER CHANGES
    // ======================================

    useEffect(() => {

        mountedRef.current = true

        const controller = new AbortController()

        void loadReminders(controller.signal)

        return () => {

            mountedRef.current = false

            requestVersion.current += 1

            controller.abort()
        }

    }, [loadReminders])


    // ======================================
    // AUTOMATIC NOTIFICATION SYNCHRONIZATION
    // MODULE 7C
    // ======================================

    useEffect(() => {

        function handleReminderChange() {

            if (!busyRef.current) {

                void loadReminders()
            }
        }

        window.addEventListener(

            'memora-reminders-changed',

            handleReminderChange
        )

        return () => {

            window.removeEventListener(

                'memora-reminders-changed',

                handleReminderChange
            )
        }

    }, [loadReminders])


    // ======================================
    // SEARCH AND PRIORITY FILTER
    // ======================================

    const visibleReminders = useMemo(() => {

        const normalized =
            query.trim().toLowerCase()

        return reminders.filter(reminder => {

            if (
                priority !== 'all' &&
                reminder.priority !== priority
            ) {

                return false
            }

            if (normalized) {

                return (

                    `${reminder.title} ${reminder.description || ''}`

                        .toLowerCase()

                        .includes(normalized)
                )
            }

            return true
        })

    }, [
        reminders,
        priority,
        query,
    ])


    const disabled =
        loading || busy || Boolean(readError)


    // ======================================
    // SAFE REMINDER MUTATIONS
    // ======================================

    async function runOperation(

        operation: () => Promise<ReminderResponse>,

        onSuccess?: () => void,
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

            setNotice(

                `Reminder status: ${result.status}.`
            )

            onSuccess?.()

            await loadReminders()

        } catch (error) {

            if (!mountedRef.current) return

            setOperationError(

                `${getApiError(error)} ` +
                'Check the refreshed status before retrying.'
            )

            await loadReminders()

        } finally {

            busyRef.current = false

            if (mountedRef.current) {

                setBusy(false)
            }
        }
    }


    // ======================================
    // CREATE / UPDATE REMINDER
    // ======================================

    function saveReminder(data: ReminderCreate) {

        if (!editor) return

        const current = editor

        void runOperation(

            () => current === 'new'

                ? reminderService.create(data)

                : reminderService.update(

                    current.reminder_id,

                    data
                ),

            () => setEditor(null)
        )
    }


    // ======================================
    // CONFIRM / CANCEL / DISMISS
    // ======================================

    function handleDecision(

        reminder: ReminderResponse,

        decision: ReminderDecision,
    ) {

        if (disabled || busyRef.current) return

        if (decision === 'cancel') {

            const confirmed = window.confirm(

                `Cancel reminder "${reminder.title}"?`
            )

            if (!confirmed) return
        }

        void runOperation(

            () => reminderService.decide(

                reminder.reminder_id,

                decision
            )
        )
    }


    // ======================================
    // PAGE INTERFACE
    // ======================================

    return (

        <main className="mx-auto w-full
            max-w-6xl space-y-6">

            {/* PAGE HEADER */}

            <header className="flex flex-wrap
                items-start justify-between gap-4">

                <div>

                    <p className="memora-label mb-2">

                        PRODUCTIVITY

                    </p>

                    <h1 className="memora-heading
                        text-3xl sm:text-4xl">

                        Reminders

                    </h1>

                    <p className="mt-2
                        text-sm opacity-70">

                        Manage manual, agent-generated
                        and extracted reminders.

                    </p>

                </div>

                <div className="flex gap-2">

                    <button
                        type="button"
                        disabled={loading || busy}
                        onClick={() =>
                            void loadReminders()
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
                            text-white
                            disabled:opacity-50"
                    >

                        <Plus size={18} />

                        New reminder

                    </button>

                </div>

            </header>


            {/* OPERATION SUCCESS */}

            {notice && (

                <div
                    role="status"
                    className="flex items-center gap-2
                        rounded-xl bg-emerald-500/10 p-4
                        text-sm text-emerald-600"
                >

                    <CheckCircle2 size={19} />

                    {notice}

                </div>
            )}


            {/* OPERATION FAILURE */}

            {(readError || operationError) && (

                <div
                    role="alert"
                    className="space-y-2 rounded-xl
                        bg-red-500/10 p-4
                        text-sm text-[var(--danger)]"
                >

                    <div className="flex
                        items-center gap-2 font-semibold">

                        <AlertCircle size={19} />

                        Request incomplete

                    </div>

                    {readError && (

                        <p>{readError}</p>
                    )}

                    {operationError && (

                        <p>{operationError}</p>
                    )}

                </div>
            )}


            {/* REMINDER CREATE / EDIT FORM */}

            {editor && (

                <div
                    ref={editorRef}
                    className="scroll-mt-6"
                >

                    <ReminderForm

                        key={
                            editor === 'new'
                                ? 'new'
                                : editor.reminder_id
                        }

                        reminder={
                            editor === 'new'
                                ? undefined
                                : editor
                        }

                        disabled={disabled}

                        onSave={saveReminder}

                        onCancel={() => setEditor(null)}

                    />

                </div>
            )}


            {/* FILTER CONTROLS */}

            <section className="memora-card
                space-y-4 p-4">

                <div className="flex flex-wrap gap-3">

                    {/* SEARCH */}

                    <div className="flex flex-1
                        items-center gap-2 rounded-xl
                        border border-[var(--border)]
                        px-3 py-2.5">

                        <Search
                            size={17}
                            className="opacity-60 shrink-0"
                        />

                        <input
                            aria-label="Search reminders"
                            value={query}
                            onChange={event =>
                                setQuery(event.target.value)
                            }
                            placeholder="Search reminders..."
                            className="min-w-0 w-full
                                bg-transparent
                                text-sm outline-none"
                        />

                    </div>


                    {/* PRIORITY FILTER */}

                    <select
                        aria-label="Reminder priority"
                        value={priority}
                        onChange={event =>

                            setPriority(

                                event.target.value as
                                ReminderPriority | 'all'
                            )
                        }
                        className="rounded-xl border
                            border-[var(--border)]
                            bg-[var(--surface)]
                            px-4 py-2.5 text-sm"
                    >

                        <option value="all">

                            All priorities

                        </option>

                        <option value="high">

                            High

                        </option>

                        <option value="medium">

                            Medium

                        </option>

                        <option value="low">

                            Low

                        </option>

                    </select>

                </div>


                {/* STATUS FILTERS */}

                <div className="flex flex-wrap gap-2">

                    {FILTERS.map(item => (

                        <button
                            key={item.value}
                            type="button"
                            disabled={busy}
                            aria-pressed={
                                filter === item.value
                            }
                            onClick={() => {

                                setEditor(null)

                                setFilter(item.value)
                            }}
                            className={`rounded-full
                                px-4 py-2 text-xs
                                font-medium
                                disabled:opacity-50
                                ${filter === item.value

                                    ? 'bg-[#164a41] text-white'

                                    : 'bg-[var(--surface-secondary)]'
                                }`}
                        >

                            {item.label}

                        </button>

                    ))}

                </div>

            </section>


            {/* REMINDERS LIST */}

            <section className="space-y-3">

                <div className="flex flex-wrap
                    items-center justify-between
                    gap-2">

                    <h2 className="text-lg font-semibold">

                        Your reminders

                    </h2>

                    <span className="text-xs opacity-65">

                        {visibleReminders.length}

                        {' '}of {reminders.length} loaded

                    </span>

                </div>


                {/* PAGINATION LIMIT NOTICE */}

                {reminders.length >= 100 && (

                    <p className="text-xs opacity-65">

                        Showing up to 100 reminders.
                        Select a status to view
                        a more specific set.

                    </p>
                )}


                {/* LOADING STATE */}

                {loading ? (

                    <div
                        role="status"
                        className="flex items-center
                            justify-center gap-2 py-8
                            text-sm opacity-65"
                    >

                        <Loader2
                            size={20}
                            className="animate-spin"
                        />

                        Loading reminders...

                    </div>

                ) : readError ? null : (

                    <>

                        {/* EMPTY STATE */}

                        {visibleReminders.length === 0 && (

                            <div className="memora-card
                                flex flex-col
                                items-center gap-3 p-10
                                text-center">

                                <Bell
                                    size={40}
                                    className="opacity-40"
                                />

                                <h3 className="font-semibold">

                                    No matching reminders

                                </h3>

                                <p className="text-sm opacity-65">

                                    Create a reminder or
                                    change the filters.

                                </p>

                            </div>
                        )}


                        {/* REMINDER CARDS */}

                        {visibleReminders.map(reminder => (

                            <ReminderCard

                                key={reminder.reminder_id}

                                reminder={reminder}

                                disabled={disabled}

                                onEdit={() =>

                                    setEditor(reminder)
                                }

                                onDecision={decision =>

                                    handleDecision(

                                        reminder,

                                        decision
                                    )
                                }

                            />

                        ))}

                    </>
                )}

            </section>

        </main>
    )
}