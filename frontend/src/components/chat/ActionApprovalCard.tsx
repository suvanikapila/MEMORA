import {
    useCallback,
    useEffect,
    useRef,
    useState,
} from 'react'

import {
    ShieldCheck,
    CheckCircle2,
    XCircle,
    AlertCircle,
    Clock,
    RefreshCw,
    Loader2,
} from 'lucide-react'

import { actionService } from '../../services/actionService'
import { getApiError } from '../../services/api'

import type {
    ActionStatus,
    PendingActionResponse,
} from '../../types/chat'


interface ActionApprovalCardProps {
    actionId: string
}


const STATUS_LABELS: Record<ActionStatus, string> = {

    pending: 'Awaiting approval',

    executing: 'Executing',

    completed: 'Completed',

    rejected: 'Rejected',

    expired: 'Expired',

    failed: 'Execution failed',
}


const STATUS_COLORS: Record<ActionStatus, string> = {

    pending:
        'bg-amber-500/10 text-amber-600',

    executing:
        'bg-blue-500/10 text-blue-600',

    completed:
        'bg-emerald-500/10 text-emerald-600',

    rejected:
        'bg-gray-500/10 text-gray-500',

    expired:
        'bg-amber-500/10 text-amber-600',

    failed:
        'bg-red-500/10 text-red-600',
}


const TOOL_LABELS: Record<string, string> = {

    google_calendar: 'Google Calendar',

    google_tasks: 'Google Tasks',

    reminder_service: 'MEMORA Reminder',
}


function readString(value: unknown): string {

    return typeof value === 'string'
        ? value
        : ''
}


function formatDateTime(
    value: unknown,
    timezone = 'Asia/Kolkata',
): string {

    if (typeof value !== 'string' || !value) {
        return ''
    }

    const date = new Date(value)

    if (Number.isNaN(date.getTime())) {
        return value
    }

    try {

        return date.toLocaleString('en-IN', {

            dateStyle: 'medium',

            timeStyle: 'short',

            timeZone: timezone,
        })

    } catch {

        return value
    }
}


function DetailRow({
    label,
    value,
}: {
    label: string
    value: string
}) {

    if (!value) return null

    return (

        <div className="grid grid-cols-[100px_1fr]
            gap-2 text-xs sm:grid-cols-[120px_1fr]">

            <span className="opacity-65">
                {label}
            </span>

            <span className="min-w-0 break-words
                whitespace-pre-wrap font-medium">

                {value}

            </span>

        </div>
    )
}


export default function ActionApprovalCard({
    actionId,
}: ActionApprovalCardProps) {

    const [action, setAction] =
        useState<PendingActionResponse | null>(null)

    const [checking, setChecking] =
        useState(true)

    const [busy, setBusy] =
        useState<'approve' | 'reject' | null>(null)

    const [readError, setReadError] =
        useState<string | null>(null)

    const [mutationError, setMutationError] =
        useState<string | null>(null)


    const actionRef =
        useRef<PendingActionResponse | null>(null)

    const busyRef = useRef(false)

    const checkingRef = useRef(false)

    const mountedRef = useRef(false)

    const versionRef = useRef(0)


    const refresh = useCallback(async () => {

        if (
            !mountedRef.current
            || busyRef.current
            || checkingRef.current
        ) {
            return
        }

        const version = versionRef.current

        checkingRef.current = true

        setChecking(true)

        try {

            const result =
                await actionService.get(actionId)

            if (
                !mountedRef.current
                || version !== versionRef.current
            ) {
                return
            }

            actionRef.current = result

            setAction(result)

            setReadError(null)

            if (result.status !== 'pending') {
                setMutationError(null)
            }

        } catch (error) {

            if (
                mountedRef.current
                && version === versionRef.current
            ) {

                setReadError(getApiError(error))
            }

        } finally {

            if (
                mountedRef.current
                && version === versionRef.current
            ) {

                checkingRef.current = false

                setChecking(false)
            }
        }

    }, [actionId])


    // Retrieve authoritative status when the card opens.
    // Poll pending and executing actions only.

    useEffect(() => {

        mountedRef.current = true

        versionRef.current += 1

        checkingRef.current = false

        busyRef.current = false

        actionRef.current = null

        setAction(null)

        setBusy(null)

        setMutationError(null)

        setReadError(null)

        void refresh()

        const timer = window.setInterval(() => {

            const status = actionRef.current?.status

            if (
                status === 'pending'
                || status === 'executing'
            ) {

                void refresh()
            }

        }, 10_000)

        return () => {

            mountedRef.current = false

            versionRef.current += 1

            window.clearInterval(timer)
        }

    }, [refresh])


    async function submitDecision(
        decision: 'approve' | 'reject',
    ) {

        const current = actionRef.current

        if (
            busyRef.current
            || checkingRef.current
            || readError
            || !current
            || current.status !== 'pending'
        ) {
            return
        }

        if (
            Date.parse(current.expires_at) <= Date.now()
        ) {

            void refresh()

            return
        }

        if (decision === 'approve') {

            const tool = readString(
                current.action_plan.tool
            )

            const operation = readString(
                current.action_plan.operation
            )

            if (
                !TOOL_LABELS[tool]
                || operation !== 'create'
            ) {
                return
            }
        }

        const version = versionRef.current

        busyRef.current = true

        setBusy(decision)

        setMutationError(null)

        let needsRefresh = false

        try {

            const result =
                decision === 'approve'

                    ? await actionService.approve(actionId)

                    : await actionService.reject(actionId)

            if (
                !mountedRef.current
                || version !== versionRef.current
            ) {
                return
            }

            actionRef.current = result

            setAction(result)

            setReadError(null)

        } catch (error) {

            if (
                !mountedRef.current
                || version !== versionRef.current
            ) {
                return
            }

            setMutationError(

                `${getApiError(error)} ` +
                'Check the action status before trying again.'
            )

            // The server may already have processed
            // the decision. Never retry automatically.

            setReadError(
                'Action status needs verification.'
            )

            needsRefresh = true

        } finally {

            if (
                mountedRef.current
                && version === versionRef.current
            ) {

                busyRef.current = false

                setBusy(null)

                if (needsRefresh) {

                    void refresh()
                }
            }
        }
    }


    // INITIAL STATUS LOADING

    if (!action) {

        return (

            <section className="mt-4 rounded-xl
                border border-[var(--border)] p-4">

                <div className="flex items-center
                    gap-2 text-sm font-semibold">

                    <ShieldCheck size={18} />

                    Action review

                </div>

                {checking ? (

                    <div role="status"
                        className="mt-3 flex items-center
                        gap-2 text-xs opacity-70">

                        <Loader2 size={15}
                            className="animate-spin" />

                        Checking action status...

                    </div>

                ) : (

                    <div className="mt-3 space-y-3">

                        <p role="alert"
                            className="text-xs
                            text-[var(--danger)]">

                            {readError ||
                                'Action status unavailable.'}

                        </p>

                        <button
                            type="button"
                            onClick={() => void refresh()}
                            className="rounded-lg border
                                border-[var(--border)]
                                px-3 py-2 text-xs"
                        >

                            Check status

                        </button>

                    </div>
                )}

            </section>
        )
    }


    const plan = action.action_plan

    const tool = readString(plan.tool)

    const operation = readString(plan.operation)

    const timezone =
        readString(plan.timezone) || 'Asia/Kolkata'

    const toolName =
        TOOL_LABELS[tool] || tool || 'Unknown tool'

    const expiredLocally =
        Date.parse(action.expires_at) <= Date.now()

    const supportedAction =
        Boolean(TOOL_LABELS[tool]) &&
        operation === 'create'

    const canDecide =
        action.status === 'pending' &&
        !expiredLocally &&
        !busy &&
        !checking &&
        !readError

    const resultMessage =
        readString(action.result?.message)

    const externalId =
        readString(action.result?.external_id)


    return (

        <section className="mt-4 space-y-4 rounded-xl
            border border-[var(--border)]
            bg-[var(--surface-secondary)] p-4">

            {/* HEADER */}

            <div className="flex flex-wrap
                items-center justify-between gap-2">

                <div className="flex items-center
                    gap-2 text-sm font-semibold">

                    <ShieldCheck size={19}
                        className="text-[#8ba879]" />

                    Action review

                </div>

                <span className={`rounded-full
                    px-3 py-1 text-xs font-semibold
                    ${STATUS_COLORS[action.status]}`}>

                    {STATUS_LABELS[action.status]}

                </span>

            </div>


            {/* AUTHORITATIVE ACTION PLAN */}

            <div className="space-y-3 rounded-lg
                bg-[var(--surface)] p-3">

                <DetailRow
                    label="Service"
                    value={toolName}
                />

                <DetailRow
                    label="Operation"
                    value={
                        operation === 'create'
                            ? 'Create'
                            : operation
                    }
                />

                <DetailRow
                    label="Title"
                    value={readString(plan.title)}
                />

                <DetailRow
                    label="Description"
                    value={readString(plan.description)}
                />

                <DetailRow
                    label="Start"
                    value={formatDateTime(
                        plan.start,
                        timezone
                    )}
                />

                <DetailRow
                    label="End"
                    value={formatDateTime(
                        plan.end,
                        timezone
                    )}
                />

                <DetailRow
                    label="Due date"
                    value={readString(plan.due_date)}
                />

                <DetailRow
                    label="Reminder time"
                    value={formatDateTime(
                        plan.reminder_at,
                        timezone
                    )}
                />

                <DetailRow
                    label="Location"
                    value={readString(plan.location)}
                />

                <DetailRow
                    label="Timezone"
                    value={timezone}
                />

                <DetailRow
                    label="External ID"
                    value={readString(plan.external_id)}
                />

            </div>


            {/* PENDING STATE */}

            {action.status === 'pending' && (

                <div className="space-y-3">

                    <div className="flex items-start
                        gap-2 text-xs opacity-75">

                        <Clock size={16}
                            className="shrink-0" />

                        <div>

                            <p>
                                Review the action before
                                approving execution.
                            </p>

                            <p className="mt-1">

                                Approval expires:
                                {' '}

                                {formatDateTime(
                                    action.expires_at
                                )}

                            </p>

                        </div>

                    </div>

                    {expiredLocally && (

                        <p className="text-xs
                            text-amber-600">

                            The approval deadline
                            has passed. Check status.

                        </p>
                    )}

                    {!supportedAction && (

                        <p className="text-xs
                            text-[var(--danger)]">

                            This operation is not
                            supported for approval.

                        </p>
                    )}

                    <div className="flex flex-wrap gap-2">

                        <button
                            type="button"
                            disabled={
                                !canDecide ||
                                !supportedAction
                            }
                            onClick={() =>
                                void submitDecision('approve')
                            }
                            className="flex flex-1
                                items-center justify-center
                                gap-2 rounded-lg bg-[#164a41]
                                px-4 py-2.5 text-xs
                                font-semibold text-white
                                disabled:cursor-not-allowed
                                disabled:opacity-50"
                        >

                            {busy === 'approve' ? (

                                <Loader2 size={16}
                                    className="animate-spin" />

                            ) : (

                                <CheckCircle2 size={16} />
                            )}

                            {busy === 'approve'
                                ? 'Executing...'
                                : 'Approve & execute'}

                        </button>

                        <button
                            type="button"
                            disabled={!canDecide}
                            onClick={() =>
                                void submitDecision('reject')
                            }
                            className="flex items-center
                                justify-center gap-2
                                rounded-lg border
                                border-[var(--border)]
                                px-4 py-2.5 text-xs
                                font-semibold
                                disabled:cursor-not-allowed
                                disabled:opacity-50"
                        >

                            {busy === 'reject' ? (

                                <Loader2 size={16}
                                    className="animate-spin" />

                            ) : (

                                <XCircle size={16} />
                            )}

                            Reject

                        </button>

                    </div>

                </div>
            )}


            {/* EXECUTING STATE */}

            {action.status === 'executing' && (

                <div role="status"
                    className="flex items-center
                    gap-2 text-sm text-blue-600">

                    <Loader2 size={18}
                        className="animate-spin" />

                    Execution in progress...

                </div>
            )}


            {/* SUCCESS STATE */}

            {action.status === 'completed' && (

                <div className="space-y-2">

                    <div role="status"
                        className="flex items-center
                        gap-2 text-sm font-semibold
                        text-emerald-600">

                        <CheckCircle2 size={19} />

                        Action completed successfully

                    </div>

                    {resultMessage && (

                        <p className="text-xs opacity-80">

                            {resultMessage}

                        </p>
                    )}

                    <DetailRow
                        label="Executed at"
                        value={formatDateTime(
                            action.executed_at
                        )}
                    />

                    <DetailRow
                        label="External ID"
                        value={externalId}
                    />

                    {action.result && (

                        <details className="rounded-lg
                            border border-[var(--border)]
                            p-3">

                            <summary className="cursor-pointer
                                text-xs font-semibold">

                                Execution details

                            </summary>

                            <pre className="mt-2
                                max-h-48 overflow-auto
                                whitespace-pre-wrap
                                break-all text-xs">

                                {JSON.stringify(
                                    action.result,
                                    null,
                                    2
                                )}

                            </pre>

                        </details>
                    )}

                </div>
            )}


            {/* REJECTED STATE */}

            {action.status === 'rejected' && (

                <div className="flex items-center
                    gap-2 text-xs opacity-75">

                    <XCircle size={18} />

                    Action rejected. Nothing was executed.

                </div>
            )}


            {/* EXPIRED STATE */}

            {action.status === 'expired' && (

                <div className="flex items-center
                    gap-2 text-xs text-amber-600">

                    <Clock size={18} />

                    Approval expired. Request a new
                    action if needed.

                </div>
            )}


            {/* FAILED STATE */}

            {action.status === 'failed' && (

                <div role="alert"
                    className="rounded-lg
                    bg-red-500/10 p-3 text-xs
                    text-[var(--danger)]">

                    <div className="flex items-center
                        gap-2 font-semibold">

                        <AlertCircle size={18} />

                        Action execution failed

                    </div>

                    <p className="mt-2">

                        {action.error ||
                            'Execution could not be confirmed.'}

                    </p>

                    <p className="mt-2">

                        Check the destination service
                        before requesting this action again.

                    </p>

                </div>
            )}


            {/* NETWORK ERROR */}

            {(readError || mutationError) && (

                <div role="alert"
                    className="space-y-1 text-xs
                    text-[var(--danger)]">

                    {readError && (
                        <p>{readError}</p>
                    )}

                    {mutationError && (
                        <p>{mutationError}</p>
                    )}

                </div>
            )}


            {/* STATUS SYNCHRONIZATION */}

            <div className="flex items-center
                justify-between gap-3 border-t
                border-[var(--border)] pt-3">

                <span className="min-w-0 break-all
                    text-[10px] opacity-50">

                    Action ID: {action.action_id}

                </span>

                <button
                    type="button"
                    disabled={checking || Boolean(busy)}
                    onClick={() => void refresh()}
                    className="flex shrink-0 items-center
                        gap-1.5 rounded-lg px-2 py-1
                        text-xs opacity-70
                        hover:opacity-100
                        disabled:opacity-40"
                >

                    <RefreshCw
                        size={14}
                        className={
                            checking ? 'animate-spin' : ''
                        }
                    />

                    {checking
                        ? 'Checking...'
                        : 'Check status'}

                </button>

            </div>

        </section>
    )
}