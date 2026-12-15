
import {
    useEffect,
    useRef,
} from 'react'

import {
    X,
    Brain,
    LoaderCircle,
    AlertCircle,
    Cloud,
} from 'lucide-react'

import { useMemory } from '../../hooks/useMemories'

import {
    getSourceStyle,
    formatMemoryDate,
    formatCategory,
    formatConfidence,
} from '../../lib/memoryUtils'

import { getApiError } from '../../services/api'

interface MemoryDetailProps {
    noteId: number | null
    onClose: () => void
}

export default function MemoryDetail({
    noteId,
    onClose,
}: MemoryDetailProps) {

    const dialogRef =
        useRef<HTMLDialogElement>(null)

    const {
        data: memory,
        isLoading,
        isError,
        error,
        refetch,
    } = useMemory(noteId)

    useEffect(() => {

        const dialog = dialogRef.current

        if (!dialog) return

        if (noteId !== null && !dialog.open) {
            dialog.showModal()
        }

        if (noteId === null && dialog.open) {
            dialog.close()
        }

    }, [noteId])

    useEffect(() => {

        if (noteId === null) return

        const previous =
            document.body.style.overflow

        document.body.style.overflow = 'hidden'

        return () => {
            document.body.style.overflow = previous
        }

    }, [noteId])

    const source = memory
        ? getSourceStyle(memory.source)
        : null

    const SourceIcon = source?.icon

    const classification =
        memory?.classification

    return (
        <dialog
            ref={dialogRef}
            aria-label="Memory details"
            onClose={onClose}
            onClick={(event) => {
                if (event.target === event.currentTarget) {
                    onClose()
                }
            }}
            className="fixed inset-y-0 right-0 left-auto m-0 h-full max-h-none w-full max-w-[680px] border-0 bg-[var(--surface)] p-0 text-[var(--text-primary)] shadow-2xl backdrop:bg-black/50"
        >

            <div className="flex min-h-full flex-col">

                {/* HEADER */}

                <header className="sticky top-0 z-10 flex items-center justify-between border-b border-[var(--border)] bg-[var(--surface)] px-6 py-5">

                    <div>

                        <p className="memora-label">
                            Your memory
                        </p>

                        <p className="mt-1 text-sm text-[var(--text-muted)]">
                            Details and intelligence
                        </p>

                    </div>

                    <button
                        type="button"
                        aria-label="Close memory"
                        onClick={onClose}
                        className="rounded-xl bg-[var(--surface-secondary)] p-3 hover:bg-[var(--surface-hover)]"
                    >
                        <X size={21} />
                    </button>

                </header>

                {/* LOADING */}

                {isLoading && (
                    <div className="flex flex-1 items-center justify-center gap-3 p-12">

                        <LoaderCircle
                            size={24}
                            className="animate-spin"
                        />

                        Loading memory...

                    </div>
                )}

                {/* ERROR */}

                {isError && (
                    <div className="space-y-4 p-8">

                        <AlertCircle
                            size={32}
                            className="text-[var(--danger)]"
                        />

                        <h3 className="text-lg font-bold">
                            Unable to load memory
                        </h3>

                        <p className="text-sm text-[var(--text-secondary)]">
                            {getApiError(error)}
                        </p>

                        <button
                            type="button"
                            onClick={() => refetch()}
                            className="rounded-xl bg-[var(--primary)] px-5 py-3 font-bold text-[var(--primary-text)]"
                        >
                            Try again
                        </button>

                    </div>
                )}

                {/* MEMORY */}

                {memory && classification && (
                    <div className="space-y-7 p-6 md:p-8">

                        <div className="flex items-center gap-3">

                            {SourceIcon && source && (
                                <div
                                    className="rounded-2xl p-4"
                                    style={{
                                        backgroundColor: source.background,
                                        color: source.color,
                                    }}
                                >
                                    <SourceIcon size={26} />
                                </div>
                            )}

                            <div>

                                <p className="font-bold">
                                    {source?.label}
                                </p>

                                <p className="text-sm text-[var(--text-muted)]">
                                    {formatMemoryDate(memory.created_at)}
                                </p>

                            </div>

                        </div>

                        <h2 className="memora-heading break-words text-3xl">
                            {memory.title}
                        </h2>

                        {/* IMPORTED INFORMATION */}

                        {memory.external_provider && (

                            <div className="flex items-center gap-3 rounded-2xl bg-[var(--surface-secondary)] p-4">

                                <Cloud size={21} />

                                <div>

                                    <p className="text-sm font-bold">
                                        Imported from {memory.external_provider}
                                    </p>

                                    <p className="text-xs text-[var(--text-muted)]">
                                        Synced information
                                    </p>

                                </div>

                            </div>
                        )}

                        {/* ORIGINAL CONTENT */}

                        <section>

                            <h3 className="mb-3 text-lg font-bold">
                                Original content
                            </h3>

                            <div className="whitespace-pre-wrap break-words rounded-2xl border border-[var(--border)] bg-[var(--background)] p-5 text-sm leading-relaxed">
                                {memory.content}
                            </div>

                        </section>

                        {/* ML INTELLIGENCE */}

                        <section className="memora-card space-y-5 p-5">

                            <div className="flex items-center gap-3">

                                <div className="rounded-xl bg-[#D5E88B] p-3 text-[#164A41]">
                                    <Brain size={24} />
                                </div>

                                <div>

                                    <h3 className="font-bold">
                                        MEMORA intelligence
                                    </h3>

                                    <p className="text-xs text-[var(--text-muted)]">
                                        Machine learning classification
                                    </p>

                                </div>

                            </div>

                            <div className="grid grid-cols-2 gap-4">

                                <div>

                                    <p className="memora-label">
                                        Current category
                                    </p>

                                    <p className="mt-2 font-bold">
                                        {formatCategory(
                                            classification.effective_category
                                        )}
                                    </p>

                                </div>

                                <div>

                                    <p className="memora-label">
                                        Status
                                    </p>

                                    <p className="mt-2 font-bold capitalize">
                                        {classification.classification_status}
                                    </p>

                                </div>

                                <div>

                                    <p className="memora-label">
                                        Predicted category
                                    </p>

                                    <p className="mt-2 font-bold">
                                        {classification.predicted_category
                                            ? formatCategory(
                                                classification.predicted_category
                                            )
                                            : 'Not available'}
                                    </p>

                                </div>

                                <div>

                                    <p className="memora-label">
                                        Model confidence
                                    </p>

                                    <p className="mt-2 font-bold">
                                        {formatConfidence(
                                            classification.confidence
                                        )}
                                    </p>

                                </div>

                            </div>

                            {classification.confidence !== null && (

                                <div
                                    role="progressbar"
                                    aria-label="Classification confidence"
                                    aria-valuemin={0}
                                    aria-valuemax={100}
                                    aria-valuenow={
                                        classification.confidence * 100
                                    }
                                    className="h-2.5 overflow-hidden rounded-full bg-[var(--surface-secondary)]"
                                >

                                    <div
                                        className="h-full rounded-full bg-[#8CA94D] transition-all"
                                        style={{
                                            width: `${classification.confidence * 100
                                                }%`,
                                        }}
                                    />

                                </div>
                            )}

                            {classification.classification_reason && (
                                <p className="rounded-xl bg-[var(--surface-secondary)] p-4 text-sm text-[var(--text-secondary)]">
                                    {classification.classification_reason}
                                </p>
                            )}

                            <p className="text-xs text-[var(--text-muted)]">
                                Model version: {
                                    classification.model_version ||
                                    'Not available'
                                }
                            </p>

                        </section>

                    </div>
                )}

            </div>

        </dialog>
    )
}
