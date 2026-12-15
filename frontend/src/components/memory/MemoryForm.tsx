
import { useState } from 'react'
import type { FormEvent } from 'react'

import {
    NotebookPen,
    Sparkles,
    Save,
    X,
    LoaderCircle,
    AlertCircle,
} from 'lucide-react'

import type {
    Memory,
    MemoryInput,
} from '../../types/memory'

interface MemoryFormProps {
    memory?: Memory
    isSaving?: boolean
    error?: string | null
    onSubmit: (data: MemoryInput) => void
    onCancel: () => void
}

const sourceOptions = [
    { value: 'note', label: 'Personal note' },
    { value: 'email', label: 'Email' },
    { value: 'document', label: 'Document' },
    { value: 'calendar', label: 'Calendar event' },
    { value: 'task', label: 'Task' },
] as const

const inputClass = `
    w-full rounded-xl
    border border-[var(--border)]
    bg-[var(--surface)]
    px-4 py-3
    text-sm text-[var(--text-primary)]
    placeholder:text-[var(--text-muted)]
    transition-colors
    focus:border-[var(--primary)]
    focus:outline-none
    focus:ring-2 focus:ring-[var(--primary)]/20
    disabled:opacity-60
`

export default function MemoryForm({
    memory,
    isSaving = false,
    error,
    onSubmit,
    onCancel,
}: MemoryFormProps) {

    const isEditing = Boolean(memory)

    const [title, setTitle] = useState(
        memory?.title ?? ''
    )

    const [content, setContent] = useState(
        memory?.content ?? ''
    )

    const [source, setSource] =
        useState<MemoryInput['source']>(
            memory?.source ?? 'note'
        )

    const [submitted, setSubmitted] =
        useState(false)

    const titleError =
        title.trim().length === 0
            ? 'Please enter a title.'
            : title.trim().length > 200
                ? 'Title cannot exceed 200 characters.'
                : null

    const contentError =
        content.trim().length === 0
            ? 'Please enter some content.'
            : content.trim().length > 20000
                ? 'Content cannot exceed 20,000 characters.'
                : null

    function handleSubmit(
        event: FormEvent<HTMLFormElement>
    ) {
        event.preventDefault()

        if (isSaving) return

        setSubmitted(true)

        if (titleError || contentError) {
            return
        }

        onSubmit({
            title: title.trim(),
            content: content.trim(),
            source,
        })
    }

    return (
        <form
            onSubmit={handleSubmit}
            noValidate
            className="space-y-6"
        >

            {/* FORM HEADER */}

            <div className="flex items-start gap-4">

                <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl bg-[#D5E88B] text-[#164A41]">
                    <NotebookPen size={25} />
                </div>

                <div className="flex-1">

                    <h2 className="memora-heading text-2xl">
                        {isEditing
                            ? 'Edit memory'
                            : 'Capture a memory'}
                    </h2>

                    <p className="mt-1 text-sm text-[var(--text-secondary)]">
                        {isEditing
                            ? 'Keep your information accurate and up to date.'
                            : 'Give your thoughts a place to live.'}
                    </p>

                </div>

                <button
                    type="button"
                    onClick={onCancel}
                    disabled={isSaving}
                    aria-label="Close memory form"
                    className="rounded-xl p-2 text-[var(--text-muted)] hover:bg-[var(--surface-hover)] disabled:opacity-50"
                >
                    <X size={22} />
                </button>

            </div>

            {/* TITLE */}

            <div>

                <div className="mb-2 flex items-center justify-between">

                    <label
                        htmlFor="memory-title"
                        className="text-sm font-bold"
                    >
                        Title
                    </label>

                    <span className="text-xs tabular-nums text-[var(--text-muted)]">
                        {title.length}/200
                    </span>

                </div>

                <input
                    id="memory-title"
                    type="text"
                    value={title}
                    onChange={(event) =>
                        setTitle(event.target.value)
                    }
                    maxLength={200}
                    placeholder="What would you like to remember?"
                    disabled={isSaving}
                    required
                    aria-invalid={
                        submitted && Boolean(titleError)
                    }
                    aria-describedby={
                        submitted && titleError
                            ? 'memory-title-error'
                            : undefined
                    }
                    className={inputClass}
                />

                {submitted && titleError && (
                    <p
                        id="memory-title-error"
                        className="mt-2 text-xs text-[var(--danger)]"
                    >
                        {titleError}
                    </p>
                )}

            </div>

            {/* SOURCE */}

            <div>

                <label
                    htmlFor="memory-source"
                    className="mb-2 block text-sm font-bold"
                >
                    Information type
                </label>

                <select
                    id="memory-source"
                    value={source}
                    onChange={(event) =>
                        setSource(
                            event.target.value as MemoryInput['source']
                        )
                    }
                    disabled={isSaving}
                    className={inputClass}
                >

                    {sourceOptions.map((option) => (
                        <option
                            key={option.value}
                            value={option.value}
                        >
                            {option.label}
                        </option>
                    ))}

                </select>

                <p className="mt-2 text-xs text-[var(--text-muted)]">
                    Choose the type that best describes
                    this information.
                </p>

            </div>

            {/* CONTENT */}

            <div>

                <div className="mb-2 flex items-center justify-between">

                    <label
                        htmlFor="memory-content"
                        className="text-sm font-bold"
                    >
                        Content
                    </label>

                    <span className="text-xs tabular-nums text-[var(--text-muted)]">
                        {content.length.toLocaleString()}/20,000
                    </span>

                </div>

                <textarea
                    id="memory-content"
                    value={content}
                    onChange={(event) =>
                        setContent(event.target.value)
                    }
                    maxLength={20000}
                    rows={8}
                    placeholder="Write a thought, meeting note, important information, deadline or anything worth remembering..."
                    disabled={isSaving}
                    required
                    aria-invalid={
                        submitted && Boolean(contentError)
                    }
                    aria-describedby={
                        submitted && contentError
                            ? 'memory-content-error'
                            : undefined
                    }
                    className={`${inputClass} min-h-[180px] resize-y leading-relaxed`}
                />

                {submitted && contentError && (
                    <p
                        id="memory-content-error"
                        className="mt-2 text-xs text-[var(--danger)]"
                    >
                        {contentError}
                    </p>
                )}

            </div>

            {/* INTELLIGENCE INFORMATION */}

            <div className="flex items-start gap-3 rounded-2xl border border-[var(--border)] bg-[var(--surface-secondary)] p-4">

                <Sparkles
                    size={20}
                    className="mt-0.5 shrink-0 text-[var(--primary)]"
                />

                <div>

                    <p className="text-sm font-bold">
                        More than just a note.
                    </p>

                    <p className="mt-1 text-xs leading-relaxed text-[var(--text-secondary)]">
                        Your memory can be classified,
                        semantically indexed and used to
                        discover important information.
                        External AI processing follows your
                        configured permissions.
                    </p>

                </div>

            </div>

            {/* API ERROR */}

            {error && (
                <div
                    role="alert"
                    className="flex items-start gap-3 rounded-xl border border-[var(--danger)] p-4 text-sm text-[var(--danger)]"
                >
                    <AlertCircle
                        size={19}
                        className="shrink-0"
                    />

                    <p>{error}</p>
                </div>
            )}

            {/* ACTION BUTTONS */}

            <div className="flex flex-col-reverse gap-3 border-t border-[var(--border)] pt-5 sm:flex-row sm:justify-end">

                <button
                    type="button"
                    onClick={onCancel}
                    disabled={isSaving}
                    className="min-h-12 rounded-xl border border-[var(--border)] px-6 py-3 text-sm font-bold hover:bg-[var(--surface-hover)] disabled:opacity-50"
                >
                    Cancel
                </button>

                <button
                    type="submit"
                    disabled={isSaving}
                    aria-busy={isSaving}
                    className="inline-flex min-h-12 items-center justify-center gap-2 rounded-xl bg-[var(--primary)] px-6 py-3 text-sm font-bold text-[var(--primary-text)] transition-colors hover:bg-[var(--primary-hover)] disabled:opacity-60"
                >

                    {isSaving ? (
                        <LoaderCircle
                            size={19}
                            className="animate-spin"
                        />
                    ) : (
                        <Save size={19} />
                    )}

                    {isSaving
                        ? 'Saving memory...'
                        : isEditing
                            ? 'Save changes'
                            : 'Save memory'}

                </button>

            </div>

        </form>
    )
}
