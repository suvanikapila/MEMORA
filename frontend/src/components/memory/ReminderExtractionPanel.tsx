import { useState } from 'react'

import {
    Bell,
    Sparkles,
    LoaderCircle,
    ShieldCheck,
    CalendarClock,
    Quote,
    AlertCircle,
} from 'lucide-react'

import { useExtractReminders } from '../../hooks/useIntelligence'

import { getApiError } from '../../services/api'

import { formatMemoryDateTime } from '../../lib/memoryUtils'


interface ReminderExtractionPanelProps {
    noteId: number
}


export default function ReminderExtractionPanel({
    noteId,
}: ReminderExtractionPanelProps) {

    const [consent, setConsent] = useState(false)

    const extraction = useExtractReminders(noteId)

    const result = extraction.data

    function extract() {

        if (!consent || extraction.isPending) return

        extraction.mutate(true)
    }

    return (

        <section className="memora-card space-y-5 p-5">

            {/* HEADER */}

            <div className="flex items-center gap-3">

                <div className="rounded-xl bg-[#F3C8B9] p-3 text-[#873F2D]">
                    <Bell size={24} />
                </div>

                <div>

                    <h3 className="font-bold">
                        Intelligent reminders
                    </h3>

                    <p className="text-xs text-[var(--text-muted)]">
                        Discover commitments and deadlines
                    </p>

                </div>

            </div>


            {/* DESCRIPTION */}

            <p className="text-sm leading-relaxed text-[var(--text-secondary)]">

                MEMORA can analyze this memory to identify
                actionable commitments, deadlines and tasks
                that you might otherwise forget.

                Extracted reminders require review before
                scheduling.

            </p>


            {/* CONSENT */}

            <label className="flex cursor-pointer items-start gap-3 rounded-2xl border border-[var(--border)] p-4">

                <input
                    type="checkbox"
                    checked={consent}
                    disabled={extraction.isPending}
                    onChange={(event) =>
                        setConsent(event.target.checked)
                    }
                    className="mt-1 h-4 w-4 shrink-0 accent-[#164A41]"
                />

                <div>

                    <span className="flex items-center gap-2 text-sm font-bold">

                        <ShieldCheck size={17} />

                        Allow external AI processing

                    </span>

                    <p className="mt-1 text-xs text-[var(--text-muted)]">

                        I allow the configured AI provider
                        to analyze this memory's content
                        for commitments and deadlines.

                    </p>

                </div>

            </label>


            {/* EXTRACTION ACTION */}

            <button
                type="button"
                disabled={
                    !consent || extraction.isPending
                }
                onClick={extract}
                className="inline-flex w-full items-center justify-center gap-2 rounded-xl bg-[var(--primary)] px-5 py-3 text-sm font-bold text-[var(--primary-text)] disabled:opacity-50"
            >

                {extraction.isPending ? (

                    <LoaderCircle
                        size={19}
                        className="animate-spin"
                    />

                ) : (

                    <Sparkles size={19} />
                )}

                {extraction.isPending
                    ? 'Analyzing memory...'
                    : 'Extract reminders'}

            </button>


            {/* PROCESSING STATE */}

            {extraction.isPending && (

                <p
                    role="status"
                    className="text-center text-xs text-[var(--text-muted)]"
                >
                    Identifying commitments, validating
                    deadlines and checking supporting evidence.
                </p>
            )}


            {/* HTTP ERROR */}

            {extraction.isError && (

                <div
                    role="alert"
                    className="flex items-start gap-2 rounded-xl bg-[var(--surface-secondary)] p-4 text-sm text-[var(--danger)]"
                >

                    <AlertCircle
                        size={18}
                        className="shrink-0"
                    />

                    {getApiError(extraction.error)}

                </div>
            )}


            {/* EXTRACTION FAILURE */}

            {result &&
                result.status !== 'completed' && (

                    <p
                        role="alert"
                        className="rounded-xl bg-[var(--surface-secondary)] p-4 text-sm text-[var(--danger)]"
                    >

                        {result.status === 'consent_required'
                            ? 'External processing permission is required.'
                            : result.status === 'source_changed'
                                ? 'The memory changed during analysis. Please try again.'
                                : 'MEMORA could not complete reminder extraction. Please try again.'}

                    </p>
                )}


            {/* EXTRACTION RESULTS */}

            {result?.status === 'completed' && (

                <div className="space-y-4">

                    <div className="flex flex-wrap items-center justify-between gap-2">

                        <h4 className="font-bold">

                            Extraction results

                        </h4>

                        <span className="rounded-full bg-[var(--surface-secondary)] px-3 py-1 text-xs font-bold">

                            {result.count} identified

                        </span>

                    </div>


                    {result.reminders.length === 0 && (

                        <div className="rounded-2xl bg-[var(--surface-secondary)] p-4 text-sm text-[var(--text-secondary)]">

                            No actionable reminders with
                            supported dates were identified
                            in this memory.

                        </div>
                    )}


                    {result.reminders.map((reminder) => (

                        <article
                            key={reminder.reminder_id}
                            className="space-y-3 rounded-2xl border border-[var(--border)] bg-[var(--background)] p-4"
                        >

                            <div className="flex items-start justify-between gap-3">

                                <h5 className="break-words font-bold">

                                    {reminder.title}

                                </h5>

                                <span className="shrink-0 rounded-full bg-[var(--surface-secondary)] px-3 py-1 text-xs font-bold capitalize">

                                    {reminder.status}

                                </span>

                            </div>


                            {reminder.description && (

                                <p className="break-words text-sm text-[var(--text-secondary)]">

                                    {reminder.description}

                                </p>
                            )}


                            <div className="flex items-start gap-2">

                                <CalendarClock
                                    size={18}
                                    className="mt-1 shrink-0 text-[var(--text-muted)]"
                                />

                                <div>

                                    <p className="text-xs text-[var(--text-muted)]">
                                        Reminder time
                                    </p>

                                    <p className="text-sm font-semibold">

                                        {formatMemoryDateTime(
                                            reminder.remind_at
                                        )}

                                    </p>

                                </div>

                            </div>


                            {reminder.deadline_at && (

                                <div>

                                    <p className="text-xs text-[var(--text-muted)]">
                                        Deadline
                                    </p>

                                    <p className="text-sm font-semibold">

                                        {formatMemoryDateTime(
                                            reminder.deadline_at
                                        )}

                                    </p>

                                </div>
                            )}


                            {reminder.evidence && (

                                <div className="rounded-xl bg-[var(--surface-secondary)] p-3">

                                    <p className="mb-2 flex items-center gap-2 text-xs font-bold">

                                        <Quote size={15} />

                                        Supporting evidence

                                    </p>

                                    <p className="whitespace-pre-wrap break-words text-sm italic text-[var(--text-secondary)]">

                                        {reminder.evidence}

                                    </p>

                                </div>
                            )}

                        </article>
                    ))}


                    {Boolean(result.skipped) && (

                        <p className="text-xs text-[var(--text-muted)]">

                            {result.skipped} candidate(s)
                            skipped during validation.

                        </p>
                    )}


                    {result.reminders.some(
                        (reminder) =>
                            reminder.status === 'pending'
                    ) && (

                            <p className="rounded-xl bg-[var(--surface-secondary)] p-3 text-xs text-[var(--text-secondary)]">

                                Pending reminders have been saved
                                for review. They are not scheduled
                                until confirmed.

                            </p>
                        )}

                </div>
            )}

        </section>
    )
}