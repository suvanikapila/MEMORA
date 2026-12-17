import {
    useEffect,
    useRef,
    useState,
} from 'react'

import {
    Bell,
    BellRing,
    X,
    Clock,
    CheckCircle2,
    Loader2,
    AlertCircle,
    BellOff,
} from 'lucide-react'

import { Link } from 'react-router-dom'

import { useAuth } from '../../context/AuthContext'

import { reminderService } from '../../services/reminderService'

import {
    getAccessToken,
    getApiError,
} from '../../services/api'

import type {
    ReminderResponse,
} from '../../types/reminder'


const POLLING_INTERVAL = 10_000


function formatTime(value: string): string {

    return new Date(value).toLocaleString('en-IN', {

        dateStyle: 'medium',

        timeStyle: 'short',

        timeZone: 'Asia/Kolkata',
    })
}


function NotificationCenter() {

    const [reminders, setReminders] =
        useState<ReminderResponse[]>([])

    const [open, setOpen] =
        useState(false)

    const [busyId, setBusyId] =
        useState<string | null>(null)

    const [pollError, setPollError] =
        useState<string | null>(null)

    const [actionError, setActionError] =
        useState<string | null>(null)

    const [desktopEnabled, setDesktopEnabled] =
        useState(false)

    const [desktopMessage, setDesktopMessage] =
        useState<string | null>(null)


    const seenRef =
        useRef<Set<string>>(new Set())

    const acknowledgedRef =
        useRef<Set<string>>(new Set())

    const busyRef =
        useRef(false)

    const tokenRef =
        useRef<string | null>(null)

    const desktopRef =
        useRef(false)

    const notificationsRef =
        useRef<Map<string, Notification>>(new Map())


    // ==========================================
    // GLOBAL REMINDER POLLING
    // ==========================================

    useEffect(() => {

        let active = true

        let running = false

        const token = getAccessToken()

        tokenRef.current = token

        const controller = new AbortController()


        function sessionValid(): boolean {

            return (
                active &&
                Boolean(token) &&
                getAccessToken() === token
            )
        }


        async function poll() {

            if (!sessionValid() || running) {
                return
            }

            running = true

            try {

                const response =
                    await reminderService.getDue(
                        controller.signal
                    )

                if (!sessionValid()) return

                setPollError(null)

                const due = response.reminders.filter(

                    reminder =>

                        reminder.status === 'triggered' &&

                        !acknowledgedRef.current.has(
                            reminder.reminder_id
                        )
                )

                setReminders(due)

                let hasNewReminder = false

                for (const reminder of due) {

                    const id = reminder.reminder_id

                    if (seenRef.current.has(id)) {

                        continue
                    }

                    seenRef.current.add(id)

                    hasNewReminder = true

                    // Optional desktop notification.

                    if (
                        desktopRef.current &&
                        'Notification' in window &&
                        Notification.permission === 'granted'
                    ) {

                        try {

                            const notification =
                                new Notification(
                                    'MEMORA Reminder',
                                    {
                                        body:
                                            'A reminder is due. Open MEMORA to review it.',

                                        tag: `memora-${id}`,
                                    }
                                )

                            notificationsRef.current.set(
                                id,
                                notification
                            )

                            notification.onclick = () => {

                                if (!sessionValid()) {
                                    notification.close()
                                    return
                                }

                                window.focus()

                                setOpen(true)

                                notification.close()
                            }

                            notification.onclose = () => {

                                notificationsRef.current.delete(
                                    id
                                )
                            }

                        } catch {

                            // In-app notification still works.

                            setDesktopMessage(
                                'Desktop notification unavailable. ' +
                                'In-app reminders remain active.'
                            )
                        }
                    }
                }

                if (hasNewReminder) {

                    setOpen(true)

                    window.dispatchEvent(

                        new Event(
                            'memora-reminders-changed'
                        )
                    )
                }

            } catch (error) {

                if (
                    sessionValid() &&
                    !controller.signal.aborted
                ) {

                    setPollError(
                        getApiError(error)
                    )
                }

            } finally {

                running = false
            }
        }


        function handleVisibilityChange() {

            if (
                document.visibilityState === 'visible'
            ) {

                void poll()
            }
        }


        void poll()

        const timer = window.setInterval(

            () => void poll(),

            POLLING_INTERVAL
        )

        document.addEventListener(

            'visibilitychange',

            handleVisibilityChange
        )


        return () => {

            active = false

            tokenRef.current = null

            controller.abort()

            window.clearInterval(timer)

            document.removeEventListener(

                'visibilitychange',

                handleVisibilityChange
            )

            for (
                const notification
                of notificationsRef.current.values()
            ) {

                notification.close()
            }

            notificationsRef.current.clear()
        }

    }, [])


    // ==========================================
    // ACKNOWLEDGE NOTIFICATION
    // ==========================================

    async function acknowledge(
        id: string
    ) {

        if (busyRef.current) return

        const token = tokenRef.current

        if (
            !token ||
            getAccessToken() !== token
        ) {

            return
        }

        busyRef.current = true

        setBusyId(id)

        setActionError(null)

        try {

            const result =
                await reminderService.markDelivered(id)

            if (
                tokenRef.current !== token ||
                getAccessToken() !== token
            ) {

                return
            }

            if (result.status === 'delivered') {

                acknowledgedRef.current.add(id)

                setReminders(current =>

                    current.filter(
                        reminder =>
                            reminder.reminder_id !== id
                    )
                )

                notificationsRef.current
                    .get(id)
                    ?.close()

                window.dispatchEvent(

                    new Event(
                        'memora-reminders-changed'
                    )
                )
            }

        } catch (error) {

            if (
                tokenRef.current === token &&
                getAccessToken() === token
            ) {

                setActionError(

                    `${getApiError(error)} ` +
                    'The reminder status will be checked again.'
                )
            }

        } finally {

            busyRef.current = false

            if (
                tokenRef.current === token
            ) {

                setBusyId(null)
            }
        }
    }


    // ==========================================
    // OPTIONAL DESKTOP NOTIFICATIONS
    // ==========================================

    async function toggleDesktopNotifications() {

        if (desktopEnabled) {

            desktopRef.current = false

            setDesktopEnabled(false)

            setDesktopMessage(
                'Desktop notifications disabled.'
            )

            return
        }

        if (
            !window.isSecureContext ||
            !('Notification' in window)
        ) {

            setDesktopMessage(
                'Desktop notifications are not ' +
                'supported by this browser or connection.'
            )

            return
        }

        try {

            const permission =
                Notification.permission === 'granted'

                    ? 'granted'

                    : await Notification.requestPermission()

            if (
                !tokenRef.current ||
                getAccessToken() !== tokenRef.current
            ) {

                return
            }

            if (permission === 'granted') {

                desktopRef.current = true

                setDesktopEnabled(true)

                setDesktopMessage(
                    'Desktop notifications enabled ' +
                    'for this session.'
                )

            } else {

                setDesktopMessage(
                    'Notification permission not granted. ' +
                    'In-app reminders remain available.'
                )
            }

        } catch {

            setDesktopMessage(
                'Unable to enable desktop notifications.'
            )
        }
    }


    // ==========================================
    // NOTIFICATION INTERFACE
    // ==========================================

    return (

        <aside className="fixed bottom-5 right-5
            z-50 sm:bottom-6 sm:right-6">

            {open && (

                <section
                    aria-label="Reminder notifications"
                    className="memora-card mb-3
                        w-[min(390px,calc(100vw-40px))]
                        overflow-hidden shadow-2xl"
                >

                    {/* HEADER */}

                    <div className="flex items-center
                        justify-between gap-3
                        border-b border-[var(--border)]
                        p-4">

                        <div className="flex items-center
                            gap-3">

                            <div className="flex h-10 w-10
                                items-center justify-center
                                rounded-xl bg-[#164a41]
                                text-[#d5e88b]">

                                <BellRing size={20} />

                            </div>

                            <div>

                                <h2 className="font-semibold">

                                    Reminders

                                </h2>

                                <p className="text-xs
                                    opacity-65">

                                    {reminders.length}
                                    {' '}due notifications

                                </p>

                            </div>

                        </div>

                        <button
                            type="button"
                            aria-label="Close notifications"
                            onClick={() => setOpen(false)}
                            className="rounded-lg p-2
                                opacity-65 hover:opacity-100"
                        >

                            <X size={20} />

                        </button>

                    </div>


                    {/* NOTIFICATION LIST */}

                    <div className="max-h-[50vh]
                        space-y-3 overflow-y-auto p-4"
                        aria-live="polite">

                        {pollError && (

                            <div role="alert"
                                className="flex items-start
                                gap-2 rounded-lg
                                bg-red-500/10 p-3
                                text-xs text-[var(--danger)]">

                                <AlertCircle
                                    size={16}
                                    className="shrink-0"
                                />

                                {pollError}

                            </div>
                        )}

                        {actionError && (

                            <p role="alert"
                                className="text-xs
                                text-[var(--danger)]">

                                {actionError}

                            </p>
                        )}

                        {reminders.length === 0 &&
                            !pollError && (

                                <div className="flex flex-col
                                items-center gap-3
                                py-6 text-center">

                                    <CheckCircle2
                                        size={34}
                                        className="text-emerald-600"
                                    />

                                    <p className="text-sm
                                    font-medium">

                                        You're all caught up!

                                    </p>

                                    <p className="text-xs
                                    opacity-65">

                                        No due reminders.

                                    </p>

                                </div>
                            )}

                        {reminders.map(reminder => (

                            <article
                                key={reminder.reminder_id}
                                className="space-y-3 rounded-xl
                                    border border-[var(--border)]
                                    bg-[var(--surface-secondary)]
                                    p-4"
                            >

                                <div className="flex
                                    items-start gap-2">

                                    <BellRing
                                        size={18}
                                        className="mt-0.5
                                            shrink-0
                                            text-amber-600"
                                    />

                                    <div className="min-w-0
                                        flex-1">

                                        <h3 className="break-words
                                            text-sm font-semibold">

                                            {reminder.title}

                                        </h3>

                                        <p className="mt-1
                                            text-xs capitalize
                                            opacity-65">

                                            {reminder.priority}
                                            {' '}priority

                                        </p>

                                    </div>

                                </div>

                                {reminder.description && (

                                    <p className="whitespace-pre-wrap
                                        break-words text-xs
                                        opacity-75">

                                        {reminder.description}

                                    </p>
                                )}

                                <div className="flex
                                    items-center gap-2
                                    text-xs opacity-65">

                                    <Clock size={14} />

                                    {formatTime(
                                        reminder.remind_at
                                    )}

                                    {' '}IST

                                </div>

                                <button
                                    type="button"
                                    disabled={Boolean(busyId)}
                                    onClick={() =>

                                        void acknowledge(
                                            reminder.reminder_id
                                        )
                                    }
                                    className="flex w-full
                                        items-center
                                        justify-center gap-2
                                        rounded-lg
                                        bg-[#164a41]
                                        px-4 py-2.5 text-xs
                                        font-semibold text-white
                                        disabled:opacity-50"
                                >

                                    {busyId ===
                                        reminder.reminder_id

                                        ? <Loader2
                                            size={16}
                                            className="animate-spin"
                                        />

                                        : <CheckCircle2
                                            size={16}
                                        />
                                    }

                                    Got it

                                </button>

                            </article>

                        ))}

                    </div>


                    {/* FOOTER */}

                    <div className="space-y-3
                        border-t border-[var(--border)]
                        p-4">

                        <button
                            type="button"
                            onClick={() =>
                                void toggleDesktopNotifications()
                            }
                            className="flex items-center
                                gap-2 text-xs font-medium"
                        >

                            {desktopEnabled

                                ? <BellOff size={16} />

                                : <Bell size={16} />
                            }

                            {desktopEnabled

                                ? 'Disable desktop notifications'

                                : 'Enable desktop notifications'
                            }

                        </button>

                        {desktopMessage && (

                            <p className="text-xs opacity-65">

                                {desktopMessage}

                            </p>
                        )}

                        <Link
                            to="/reminders?view=reminders"
                            onClick={() => setOpen(false)}
                            className="block text-center
                                text-xs font-semibold
                                text-[#8ba879]"
                        >

                            View all reminders

                        </Link>

                    </div>

                </section>
            )}


            {/* GLOBAL NOTIFICATION BUTTON */}

            <button
                type="button"
                aria-label={
                    `Reminder notifications: ${reminders.length} due`
                }
                aria-expanded={open}
                onClick={() => setOpen(current => !current)}
                className="relative ml-auto flex
                    h-14 w-14 items-center
                    justify-center rounded-full
                    bg-[#164a41] text-[#d5e88b]
                    shadow-lg transition-transform
                    hover:scale-105"
            >

                {reminders.length > 0

                    ? <BellRing size={25} />

                    : <Bell size={25} />
                }

                {reminders.length > 0 && (

                    <span className="absolute -right-1
                        -top-1 flex h-6 min-w-6
                        items-center justify-center
                        rounded-full bg-red-500
                        px-1 text-xs font-bold
                        text-white">

                        {reminders.length}

                    </span>
                )}

            </button>

        </aside>
    )
}


export default function ReminderNotifications() {

    const { user } = useAuth()

    if (!user) return null

    return (

        <NotificationCenter
            key={user.user_id}
        />

    )
}