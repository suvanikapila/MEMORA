import {
    Bell,
    CalendarDays,
    Clock,
    CheckCircle2,
    Pencil,
    XCircle,
} from 'lucide-react'

import type {
    ReminderResponse,
    ReminderStatus,
    ReminderDecision,
} from '../../types/reminder'


interface ReminderCardProps {

    reminder: ReminderResponse

    disabled: boolean

    onEdit: () => void

    onDecision: (decision: ReminderDecision) => void
}


const STATUS_LABELS: Record<ReminderStatus, string> = {

    pending: 'Awaiting confirmation',

    scheduled: 'Scheduled',

    triggered: 'Ready for notification',

    delivered: 'Delivered',

    dismissed: 'Dismissed',

    cancelled: 'Cancelled',

    failed: 'Failed',
}


const STATUS_COLORS: Record<ReminderStatus, string> = {

    pending: 'bg-amber-500/10 text-amber-600',

    scheduled: 'bg-blue-500/10 text-blue-600',

    triggered: 'bg-amber-500/10 text-amber-600',

    delivered: 'bg-emerald-500/10 text-emerald-600',

    dismissed: 'bg-gray-500/10 text-gray-500',

    cancelled: 'bg-gray-500/10 text-gray-500',

    failed: 'bg-red-500/10 text-red-600',
}


const SOURCE_LABELS = {

    manual: 'Manual reminder',

    agent: 'AI Assistant',

    extraction: 'Extracted from memory',
}


function formatDate(value: string): string {

    return new Date(value).toLocaleString('en-IN', {

        dateStyle: 'medium',

        timeStyle: 'short',

        timeZone: 'Asia/Kolkata',
    })
}


export default function ReminderCard({
    reminder,
    disabled,
    onEdit,
    onDecision,
}: ReminderCardProps) {

    const editable =

        reminder.status === 'pending' ||

        reminder.status === 'scheduled'


    const cancellable =

        editable ||

        reminder.status === 'triggered'


    const dismissible =

        reminder.status === 'triggered' ||

        reminder.status === 'delivered'


    const timePassed =

        Date.parse(reminder.remind_at) <= Date.now()


    return (

        <article className="memora-card
            space-y-4 p-5">

            <div className="flex items-start gap-3">

                <div className="flex h-11 w-11
                    shrink-0 items-center justify-center
                    rounded-xl bg-[#164a41]
                    text-[#d5e88b]">

                    <Bell size={21} />

                </div>

                <div className="min-w-0 flex-1 space-y-2">

                    <h3 className="break-words
                        font-semibold">

                        {reminder.title}

                    </h3>

                    <div className="flex
                        flex-wrap items-center gap-2">

                        <span
                            className={`rounded-full
                                px-3 py-1 text-xs
                                ${STATUS_COLORS[
                                reminder.status
                                ]}`}
                        >

                            {STATUS_LABELS[
                                reminder.status
                            ]}

                        </span>

                        <span className={`rounded-full
                            px-3 py-1 text-xs capitalize
                            ${reminder.priority === 'high'
                                ? 'bg-red-500/10 text-red-600'
                                : reminder.priority === 'medium'
                                    ? 'bg-amber-500/10 text-amber-600'
                                    : 'bg-gray-500/10'
                            }`}>

                            {reminder.priority} priority

                        </span>

                        <span className="text-xs
                            opacity-65">

                            {SOURCE_LABELS[
                                reminder.source
                            ]}

                        </span>

                    </div>

                </div>

            </div>


            {reminder.description && (

                <p className="whitespace-pre-wrap
                    break-words text-sm opacity-75">

                    {reminder.description}

                </p>
            )}


            <div className="space-y-2 text-sm">

                <div className="flex
                    items-center gap-2">

                    <Clock size={16} />

                    <span>

                        Reminder:
                        {' '}
                        {formatDate(reminder.remind_at)}
                        {' '}IST

                    </span>

                </div>

                {reminder.deadline_at && (

                    <div className="flex
                        items-center gap-2 opacity-75">

                        <CalendarDays size={16} />

                        Deadline:
                        {' '}
                        {formatDate(
                            reminder.deadline_at
                        )}
                        {' '}IST

                    </div>
                )}

                {reminder.delivered_at && (

                    <div className="flex
                        items-center gap-2
                        text-emerald-600">

                        <CheckCircle2 size={16} />

                        Delivered:
                        {' '}
                        {formatDate(
                            reminder.delivered_at
                        )}

                    </div>
                )}

            </div>


            {reminder.evidence && (

                <details className="rounded-xl
                    border border-[var(--border)] p-3">

                    <summary className="cursor-pointer
                        text-xs font-semibold">

                        Supporting evidence

                    </summary>

                    <p className="mt-3
                        whitespace-pre-wrap
                        break-words text-sm opacity-75">

                        {reminder.evidence}

                    </p>

                    {reminder.note_id != null && (

                        <p className="mt-2
                            text-xs opacity-50">

                            Source memory ID:
                            {' '}
                            {reminder.note_id}

                        </p>
                    )}

                </details>
            )}


            {reminder.status === 'pending' && timePassed && (

                <p className="text-xs text-amber-600">

                    The proposed reminder time has passed.
                    Edit its time before confirming.

                </p>
            )}


            {reminder.last_error && (

                <p role="alert"
                    className="rounded-xl
                    bg-red-500/10 p-3 text-xs
                    text-[var(--danger)]">

                    {reminder.last_error}

                </p>
            )}


            {(editable || cancellable || dismissible) && (

                <div className="flex flex-wrap gap-2
                    border-t border-[var(--border)]
                    pt-3">

                    {reminder.status === 'pending' && (

                        <button
                            type="button"
                            disabled={disabled || timePassed}
                            onClick={() =>
                                onDecision('confirm')
                            }
                            className="flex items-center
                                gap-2 rounded-xl
                                bg-[#164a41] px-4 py-2.5
                                text-xs font-semibold
                                text-white disabled:opacity-50"
                        >

                            <CheckCircle2 size={15} />

                            Confirm & schedule

                        </button>
                    )}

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

                    {cancellable && (

                        <button
                            type="button"
                            disabled={disabled}
                            onClick={() =>
                                onDecision('cancel')
                            }
                            className="flex items-center
                                gap-2 rounded-xl
                                px-4 py-2.5 text-xs
                                text-red-600
                                disabled:opacity-50"
                        >

                            <XCircle size={15} />

                            Cancel reminder

                        </button>
                    )}

                    {dismissible && (

                        <button
                            type="button"
                            disabled={disabled}
                            onClick={() =>
                                onDecision('dismiss')
                            }
                            className="rounded-xl border
                                border-[var(--border)]
                                px-4 py-2.5 text-xs
                                disabled:opacity-50"
                        >

                            Dismiss

                        </button>
                    )}

                </div>
            )}

        </article>
    )
}