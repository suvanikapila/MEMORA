import MemoryTaskAction from './MemoryTaskAction'
import {
    useEffect,
    useRef,
    useState,
} from 'react'

import {
    X,
    Brain,
    LoaderCircle,
    AlertCircle,
    Cloud,
    Pencil,
    Trash2,
} from 'lucide-react'

import {
    useMemory,
    useUpdateMemory,
    useDeleteMemory,
    useClassifyMemory,
    useCorrectCategory,
} from '../../hooks/useMemories'

import MemoryForm from './MemoryForm'
import SemanticIndexPanel from './SemanticIndexPanel'
import ReminderExtractionPanel from './ReminderExtractionPanel'

import type {
    MemoryInput,
    UserCategory,
} from '../../types/memory'

import {
    getSourceStyle,
    getMemoryDate,
    formatMemoryDateTime,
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


    // LOCAL STATE

    const [mode, setMode] =
        useState<'view' | 'edit' | 'delete'>('view')

    const [category, setCategory] =
        useState<UserCategory | ''>('')


    // MUTATIONS

    const update = useUpdateMemory()

    const remove = useDeleteMemory()

    const classify = useClassifyMemory()

    const correct = useCorrectCategory()

    const busy =
        update.isPending ||
        remove.isPending ||
        classify.isPending ||
        correct.isPending


    // RESET STATE WHEN MEMORY CHANGES

    useEffect(() => {

        setMode('view')

        update.reset()
        remove.reset()
        classify.reset()
        correct.reset()

        setCategory('')

        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [noteId])


    // CLOSE HANDLER

    function requestClose() {

        if (busy) return

        if (mode !== 'view') {

            setMode('view')

            update.reset()
            remove.reset()

            return
        }

        onClose()
    }


    // UPDATE MEMORY

    function save(data: MemoryInput) {

        if (
            !memory ||
            memory.external_provider ||
            busy
        ) return

        update.mutate(
            {
                noteId: memory.note_id,
                data,
            },
            {
                onSuccess: () => {
                    setMode('view')
                },
            }
        )
    }


    // DELETE MEMORY

    function confirmDelete() {

        if (
            !memory ||
            memory.external_provider ||
            busy
        ) return

        remove.mutate(
            memory.note_id,
            {
                onSuccess: () => {

                    setMode('view')

                    onClose()
                },
            }
        )
    }


    // DIALOG LIFECYCLE

    useEffect(() => {

        const dialog = dialogRef.current

        if (!dialog) return

        if (
            noteId !== null &&
            !dialog.open
        ) {

            dialog.showModal()
        }

        if (
            noteId === null &&
            dialog.open
        ) {

            dialog.close()
        }

    }, [noteId])


    // PREVENT BACKGROUND SCROLLING

    useEffect(() => {

        if (noteId === null) return

        const previous =
            document.body.style.overflow

        document.body.style.overflow = 'hidden'

        return () => {

            document.body.style.overflow =
                previous
        }

    }, [noteId])


    // DERIVED VALUES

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
            onClose={() => {

                if (noteId !== null) {
                    onClose()
                }
            }}
            onCancel={(event) => {

                event.preventDefault()

                requestClose()
            }}
            onClick={(event) => {

                if (
                    event.target ===
                    event.currentTarget
                ) {

                    requestClose()
                }
            }}
            className="
                fixed inset-y-0 right-0 left-auto
                m-0 h-full max-h-none
                w-full max-w-[680px]
                border-0
                bg-[var(--surface)]
                p-0
                text-[var(--text-primary)]
                shadow-2xl
                backdrop:bg-black/50
            "
        >

            <div className="flex min-h-full flex-col">


                {/* HEADER */}

                <header className="
                    sticky top-0 z-10
                    flex items-center justify-between
                    border-b border-[var(--border)]
                    bg-[var(--surface)]
                    px-6 py-5
                ">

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
                        onClick={requestClose}
                        disabled={busy}
                        className="
                            rounded-xl
                            bg-[var(--surface-secondary)]
                            p-3
                            hover:bg-[var(--surface-hover)]
                            disabled:opacity-50
                        "
                    >

                        <X size={21} />

                    </button>

                </header>


                {/* LOADING STATE */}

                {isLoading && (

                    <div className="flex flex-1 items-center justify-center gap-3 p-12">

                        <LoaderCircle
                            size={24}
                            className="animate-spin"
                        />

                        Loading memory...

                    </div>
                )}


                {/* ERROR STATE */}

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
                            className="
                                rounded-xl
                                bg-[var(--primary)]
                                px-5 py-3
                                font-bold
                                text-[var(--primary-text)]
                            "
                        >

                            Try again

                        </button>

                    </div>
                )}


                {/* EDIT MODE */}

                {memory &&
                    !memory.external_provider &&
                    mode === 'edit' && (

                        <div className="p-6 md:p-8">

                            <h2 className="memora-heading mb-5 text-2xl">

                                Edit memory

                            </h2>

                            <MemoryForm
                                key={memory.note_id}
                                memory={memory}
                                isSaving={update.isPending}
                                error={
                                    update.isError
                                        ? getApiError(update.error)
                                        : null
                                }
                                onSubmit={save}
                                onCancel={requestClose}
                            />

                        </div>
                    )}


                {/* DELETE CONFIRMATION */}

                {memory &&
                    !memory.external_provider &&
                    mode === 'delete' && (

                        <section className="space-y-4 p-6 md:p-8">

                            <h2 className="memora-heading text-2xl">

                                Delete memory?

                            </h2>

                            <p className="break-words">

                                {memory.title}

                            </p>

                            <p className="text-sm text-[var(--text-secondary)]">

                                This permanently deletes the
                                memory and its search index.
                                This cannot be undone.

                            </p>

                            {remove.isError && (

                                <p
                                    role="alert"
                                    className="text-sm text-[var(--danger)]"
                                >

                                    {getApiError(remove.error)}

                                </p>
                            )}

                            <div className="flex flex-wrap gap-3">

                                <button
                                    type="button"
                                    disabled={busy}
                                    onClick={requestClose}
                                    className="
                                    rounded-xl
                                    border border-[var(--border)]
                                    px-4 py-3
                                    font-bold
                                    disabled:opacity-50
                                "
                                >

                                    Cancel

                                </button>

                                <button
                                    type="button"
                                    disabled={busy}
                                    onClick={confirmDelete}
                                    className="
                                    rounded-xl
                                    bg-[var(--danger)]
                                    px-4 py-3
                                    font-bold text-white
                                    disabled:opacity-50
                                "
                                >

                                    {remove.isPending
                                        ? 'Deleting...'
                                        : 'Delete permanently'}

                                </button>

                            </div>

                        </section>
                    )}


                {/* MEMORY VIEW */}

                {memory &&
                    classification &&
                    mode === 'view' && (

                        <div className="space-y-7 p-6 md:p-8">


                            {/* SOURCE AND DATE */}

                            <div className="flex items-center gap-3">

                                {SourceIcon && source && (

                                    <div
                                        className="rounded-2xl p-4"
                                        style={{
                                            backgroundColor:
                                                source.background,
                                            color:
                                                source.color,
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

                                        {formatMemoryDateTime(
                                            getMemoryDate(memory)
                                        )}

                                    </p>

                                </div>

                            </div>


                            {/* MEMORY TITLE */}

                            <h2 className="memora-heading break-words text-3xl">

                                {memory.title}

                            </h2>


                            {/* EDIT AND DELETE ACTIONS */}

                            {!memory.external_provider && (

                                <div className="flex flex-wrap gap-3">

                                    <button
                                        type="button"
                                        disabled={busy}
                                        onClick={() => {

                                            update.reset()

                                            setMode('edit')
                                        }}
                                        className="
                                        flex items-center gap-2
                                        rounded-xl
                                        bg-[var(--primary)]
                                        px-4 py-3
                                        font-bold
                                        text-[var(--primary-text)]
                                        disabled:opacity-50
                                    "
                                    >

                                        <Pencil size={17} />

                                        Edit memory

                                    </button>

                                    <button
                                        type="button"
                                        disabled={busy}
                                        onClick={() => {

                                            remove.reset()

                                            setMode('delete')
                                        }}
                                        className="
                                        flex items-center gap-2
                                        rounded-xl
                                        border border-[var(--border)]
                                        px-4 py-3
                                        font-bold
                                        text-[var(--danger)]
                                        disabled:opacity-50
                                    "
                                    >

                                        <Trash2 size={17} />

                                        Delete

                                    </button>

                                </div>
                            )}


                            {/* IMPORTED INFORMATION */}

                            {memory.external_provider && (

                                <div className="
                                flex items-center gap-3
                                rounded-2xl
                                bg-[var(--surface-secondary)]
                                p-4
                            ">

                                    <Cloud size={21} />

                                    <div>

                                        <p className="text-sm font-bold">

                                            Imported from {
                                                memory.external_provider
                                            }

                                        </p>

                                        <p className="text-xs text-[var(--text-muted)]">

                                            Synced information ·
                                            Original content is read-only

                                        </p>

                                    </div>

                                </div>
                            )}


                            {/* ORIGINAL CONTENT */}

                            <section>

                                <h3 className="mb-3 text-lg font-bold">

                                    Original content

                                </h3>

                                <div className="
                                whitespace-pre-wrap
                                break-words
                                rounded-2xl
                                border border-[var(--border)]
                                bg-[var(--background)]
                                p-5
                                text-sm leading-relaxed
                            ">

                                    {memory.content}

                                </div>

                            </section>


                            {/* ML INTELLIGENCE */}

                            <section className="memora-card space-y-5 p-5">


                                {/* ML HEADER */}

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


                                {/* CLASSIFICATION DETAILS */}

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


                                {/* CONFIDENCE BAR */}

                                {classification.confidence !== null && (

                                    <div
                                        role="progressbar"
                                        aria-label="Classification confidence"
                                        aria-valuemin={0}
                                        aria-valuemax={100}
                                        aria-valuenow={
                                            classification.confidence * 100
                                        }
                                        className="
                                        h-2.5 overflow-hidden
                                        rounded-full
                                        bg-[var(--surface-secondary)]
                                    "
                                    >

                                        <div
                                            className="
                                            h-full rounded-full
                                            bg-[#8CA94D]
                                            transition-all
                                        "
                                            style={{
                                                width: `${classification.confidence * 100
                                                    }%`,
                                            }}
                                        />

                                    </div>
                                )}


                                {/* CLASSIFICATION REASON */}

                                {classification.classification_reason && (

                                    <p className="
                                    rounded-xl
                                    bg-[var(--surface-secondary)]
                                    p-4
                                    text-sm
                                    text-[var(--text-secondary)]
                                ">

                                        {classification.classification_reason}

                                    </p>
                                )}


                                {/* RECOGNIZED FEATURES */}

                                {Array.isArray(
                                    classification.recognized_features
                                ) &&
                                    classification.recognized_features.length > 0 && (

                                        <div className="space-y-2">

                                            <h4 className="text-sm font-bold">

                                                Recognized features

                                            </h4>

                                            <div className="flex flex-wrap gap-2">

                                                {classification.recognized_features.map(
                                                    (feature, index) => (

                                                        <span
                                                            key={index}
                                                            className="
                                                        break-all
                                                        rounded-lg
                                                        bg-[var(--surface-secondary)]
                                                        px-3 py-1
                                                        text-xs
                                                    "
                                                        >

                                                            {typeof feature === 'string'
                                                                ? feature
                                                                : JSON.stringify(feature)}

                                                        </span>
                                                    )
                                                )}

                                            </div>

                                        </div>
                                    )}


                                {/* HUMAN-IN-THE-LOOP CONTROLS */}

                                <div className="
                                space-y-3
                                border-t border-[var(--border)]
                                pt-4
                            ">

                                    <p className="text-sm text-[var(--text-secondary)]">

                                        {classification.user_category
                                            ? 'Manual category override is active.'
                                            : 'The automatic category is active.'}

                                        {' '}

                                        Confidence is a model estimate,
                                        not a guarantee of accuracy.

                                    </p>


                                    {/* CATEGORY SELECTOR */}

                                    <label
                                        htmlFor="memory-category"
                                        className="block text-sm font-bold"
                                    >

                                        Correct category

                                    </label>

                                    <select
                                        id="memory-category"
                                        disabled={busy}
                                        value={category}
                                        onChange={(event) =>
                                            setCategory(
                                                event.target.value as UserCategory | ''
                                            )
                                        }
                                        className="
                                        w-full rounded-xl
                                        border border-[var(--border)]
                                        bg-[var(--surface)]
                                        p-3
                                        disabled:opacity-50
                                    "
                                    >

                                        <option value="">

                                            Choose a category

                                        </option>

                                        {([
                                            'academic',
                                            'career',
                                            'finance',
                                            'meeting',
                                            'personal',
                                            'general',
                                        ] as const).map((value) => (

                                            <option
                                                key={value}
                                                value={value}
                                            >

                                                {formatCategory(value)}

                                            </option>
                                        ))}

                                    </select>


                                    {/* CLASSIFICATION ACTIONS */}

                                    <div className="flex flex-wrap gap-3">

                                        <button
                                            type="button"
                                            disabled={busy}
                                            onClick={() =>
                                                classify.mutate(
                                                    memory.note_id
                                                )
                                            }
                                            className="
                                            rounded-xl
                                            border border-[var(--border)]
                                            px-4 py-3
                                            text-sm font-bold
                                            disabled:opacity-50
                                        "
                                        >

                                            {classify.isPending
                                                ? 'Classifying...'
                                                : 'Run classification'}

                                        </button>


                                        {/* SAVE CATEGORY */}

                                        <button
                                            type="button"
                                            disabled={busy || !category}
                                            onClick={() => {

                                                if (!category) return

                                                correct.mutate(
                                                    {
                                                        noteId: memory.note_id,
                                                        category,
                                                    },
                                                    {
                                                        onSuccess: () => {
                                                            setCategory('')
                                                        },
                                                    }
                                                )
                                            }}
                                            className="
                                            rounded-xl
                                            bg-[var(--primary)]
                                            px-4 py-3
                                            text-sm font-bold
                                            text-[var(--primary-text)]
                                            disabled:opacity-50
                                        "
                                        >

                                            {correct.isPending
                                                ? 'Saving...'
                                                : 'Save category'}

                                        </button>


                                        {/* RESTORE AUTOMATIC CATEGORY */}

                                        {classification.user_category && (

                                            <button
                                                type="button"
                                                disabled={busy}
                                                onClick={() =>

                                                    correct.mutate(
                                                        {
                                                            noteId: memory.note_id,
                                                            category: null,
                                                        },
                                                        {
                                                            onSuccess: () => {
                                                                setCategory('')
                                                            },
                                                        }
                                                    )
                                                }
                                                className="
                                                rounded-xl
                                                border border-[var(--border)]
                                                px-4 py-3
                                                text-sm font-bold
                                                disabled:opacity-50
                                            "
                                            >

                                                Restore automatic category

                                            </button>
                                        )}

                                    </div>


                                    {/* CLASSIFICATION ERRORS */}

                                    {(classify.isError ||
                                        correct.isError) && (

                                            <p
                                                role="alert"
                                                className="text-sm text-[var(--danger)]"
                                            >

                                                {getApiError(
                                                    classify.isError
                                                        ? classify.error
                                                        : correct.error
                                                )}

                                            </p>
                                        )}


                                    {/* ABSTENTION WARNING */}

                                    {classification.classification_status ===
                                        'abstained' && (

                                            <p className="text-sm text-[var(--warning)]">

                                                The model is uncertain.
                                                Choose a category manually
                                                if appropriate.

                                            </p>
                                        )}

                                </div>


                                {/* MODEL INFORMATION */}

                                <p className="text-xs text-[var(--text-muted)]">

                                    Model version: {
                                        classification.model_version ||
                                        'Not available'
                                    }

                                </p>

                            </section>


                            {/* MODULE 5F: SEMANTIC INDEX */}

                            <SemanticIndexPanel
                                key={`index-${memory.note_id}`}
                                noteId={memory.note_id}
                            />

                            {/* MODULE 7E: MEMORY TO TASK */}
                            {!(
                                memory.source === 'task' &&
                                memory.external_provider
                            ) && (
                                    <MemoryTaskAction
                                        title={memory.title}
                                        content={memory.content}
                                        disabled={busy}
                                    />
                                )}

                            {/* MODULE 5F: INTELLIGENT REMINDERS */}

                            <ReminderExtractionPanel
                                key={`extraction-${memory.note_id}`}
                                noteId={memory.note_id}
                            />


                        </div>
                    )}

            </div>

        </dialog>
    )
}
