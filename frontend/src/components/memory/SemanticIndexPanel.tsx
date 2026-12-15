import { useState } from 'react'

import {
    Database,
    RefreshCw,
    Trash2,
    LoaderCircle,
    ShieldCheck,
    CheckCircle2,
    AlertCircle,
} from 'lucide-react'

import {
    useIndexStatus,
    useIndexMemory,
    useRemoveIndex,
} from '../../hooks/useIntelligence'

import { getApiError } from '../../services/api'


interface SemanticIndexPanelProps {
    noteId: number
}


export default function SemanticIndexPanel({
    noteId,
}: SemanticIndexPanelProps) {

    const [consent, setConsent] = useState(false)

    const [confirmRemove, setConfirmRemove] =
        useState(false)

    const statusQuery = useIndexStatus(noteId)

    const index = useIndexMemory(noteId)

    const remove = useRemoveIndex(noteId)

    const info = statusQuery.data

    const busy =
        index.isPending || remove.isPending

    const embedded =
        info?.status === 'embedded'

    const stale =
        info?.status === 'stale'

    const available =
        info?.status === 'pending' ||
        embedded ||
        stale

    function generateIndex() {

        if (!consent || busy || !available) return

        setConfirmRemove(false)

        index.mutate({
            allow_external_processing: true,
            force: embedded || stale,
        })
    }

    function deleteIndex() {

        if (busy || !confirmRemove) return

        remove.mutate(undefined, {
            onSuccess: (result) => {
                if (result.status === 'deleted') {
                    setConfirmRemove(false)
                }
            },
        })
    }

    return (

        <section className="memora-card space-y-5 p-5">

            {/* HEADER */}

            <div className="flex items-center gap-3">

                <div className="rounded-xl bg-[#E9CBA7] p-3 text-[#59432F]">
                    <Database size={24} />
                </div>

                <div className="flex-1">

                    <h3 className="font-bold">
                        Semantic memory
                    </h3>

                    <p className="text-xs text-[var(--text-muted)]">
                        Vector embeddings and intelligent retrieval
                    </p>

                </div>

                <button
                    type="button"
                    aria-label="Refresh index status"
                    disabled={busy || statusQuery.isFetching}
                    onClick={() => statusQuery.refetch()}
                    className="rounded-xl bg-[var(--surface-secondary)] p-3 disabled:opacity-50"
                >

                    <RefreshCw
                        size={18}
                        className={
                            statusQuery.isFetching
                                ? 'animate-spin'
                                : ''
                        }
                    />

                </button>

            </div>


            {/* LOADING */}

            {statusQuery.isLoading && (

                <div className="flex items-center gap-2 text-sm">

                    <LoaderCircle
                        size={18}
                        className="animate-spin"
                    />

                    Checking semantic index...

                </div>
            )}


            {/* ERROR */}

            {statusQuery.isError && (

                <p
                    role="alert"
                    className="text-sm text-[var(--danger)]"
                >
                    {getApiError(statusQuery.error)}
                </p>
            )}


            {/* STATUS */}

            {info && (

                <>

                    <div className="rounded-2xl bg-[var(--surface-secondary)] p-4">

                        <div className="flex items-center gap-2">

                            {embedded ? (

                                <CheckCircle2
                                    size={20}
                                    className="text-[var(--success)]"
                                />

                            ) : (

                                <AlertCircle
                                    size={20}
                                    className="text-[var(--warning)]"
                                />
                            )}

                            <p className="font-bold">

                                {embedded
                                    ? 'Ready for intelligent search'
                                    : stale
                                        ? 'Index needs updating'
                                        : info.status === 'not_found'
                                            ? 'Memory unavailable'
                                            : 'Not indexed yet'}

                            </p>

                        </div>

                        <p className="mt-2 text-sm text-[var(--text-secondary)]">

                            {embedded
                                ? 'MEMORA can retrieve this memory based on meaning rather than exact keywords.'
                                : stale
                                    ? 'The stored embeddings no longer match the current memory or model configuration.'
                                    : info.status === 'not_found'
                                        ? 'This memory could not be located.'
                                        : 'Generate embeddings to make this memory available for semantic retrieval.'}

                        </p>

                    </div>


                    <div className="grid grid-cols-2 gap-4">

                        <div>

                            <p className="memora-label">
                                Stored chunks
                            </p>

                            <p className="mt-2 text-xl font-bold">
                                {info.chunk_count}
                            </p>

                        </div>

                        <div>

                            <p className="memora-label">
                                Vector dimensions
                            </p>

                            <p className="mt-2 text-xl font-bold">
                                {info.dimension ?? 'Unavailable'}
                            </p>

                        </div>

                    </div>

                    <p className="break-words text-xs text-[var(--text-muted)]">
                        Embedding model: {info.model || 'Unavailable'}
                    </p>

                </>
            )}


            {/* CONSENT */}

            {available && (

                <label className="flex cursor-pointer items-start gap-3 rounded-2xl border border-[var(--border)] p-4">

                    <input
                        type="checkbox"
                        checked={consent}
                        disabled={busy}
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
                            I allow this memory's text to be sent to the
                            configured embedding provider to generate
                            searchable vector representations.
                        </p>

                    </div>

                </label>
            )}


            {/* ACTIONS */}

            <div className="flex flex-wrap gap-3">

                <button
                    type="button"
                    disabled={
                        !consent ||
                        busy ||
                        !available ||
                        confirmRemove
                    }
                    onClick={generateIndex}
                    className="inline-flex items-center gap-2 rounded-xl bg-[var(--primary)] px-4 py-3 text-sm font-bold text-[var(--primary-text)] disabled:opacity-50"
                >

                    {index.isPending ? (

                        <LoaderCircle
                            size={18}
                            className="animate-spin"
                        />

                    ) : (

                        <Database size={18} />
                    )}

                    {index.isPending
                        ? 'Generating embeddings...'
                        : embedded || stale
                            ? 'Reindex memory'
                            : 'Generate embeddings'}

                </button>

                {Boolean(info?.chunk_count) &&
                    !confirmRemove && (

                        <button
                            type="button"
                            disabled={busy}
                            onClick={() => setConfirmRemove(true)}
                            className="inline-flex items-center gap-2 rounded-xl border border-[var(--border)] px-4 py-3 text-sm font-bold text-[var(--danger)] disabled:opacity-50"
                        >

                            <Trash2 size={17} />

                            Remove index

                        </button>
                    )}

            </div>


            {/* REMOVE CONFIRMATION */}

            {confirmRemove && (

                <div className="space-y-3 rounded-2xl border border-[var(--border)] p-4">

                    <p className="font-bold">
                        Remove semantic index?
                    </p>

                    <p className="text-sm text-[var(--text-secondary)]">
                        Your original memory will remain saved.
                        Automatic indexing may regenerate its
                        embeddings later if enabled.
                    </p>

                    <div className="flex flex-wrap gap-3">

                        <button
                            type="button"
                            disabled={busy}
                            onClick={() => setConfirmRemove(false)}
                            className="rounded-xl border border-[var(--border)] px-4 py-2 text-sm font-bold"
                        >
                            Cancel
                        </button>

                        <button
                            type="button"
                            disabled={busy}
                            onClick={deleteIndex}
                            className="rounded-xl bg-[var(--danger)] px-4 py-2 text-sm font-bold text-white disabled:opacity-50"
                        >

                            {remove.isPending
                                ? 'Removing...'
                                : 'Confirm removal'}

                        </button>

                    </div>

                </div>
            )}


            {/* MUTATION ERRORS */}

            {index.isError && (

                <p role="alert" className="text-sm text-[var(--danger)]">
                    {getApiError(index.error)}
                </p>
            )}

            {index.data?.error && (

                <p role="alert" className="text-sm text-[var(--danger)]">
                    {index.data.error}
                </p>
            )}

            {remove.isError && (

                <p role="alert" className="text-sm text-[var(--danger)]">
                    {getApiError(remove.error)}
                </p>
            )}

            {index.data?.status === 'embedded' && (
                index.data.latency_ms !== null
            ) && (

                    <p className="text-xs text-[var(--text-muted)]">
                        Indexing completed in {
                            (index.data.latency_ms / 1000).toFixed(2)
                        } seconds.
                    </p>
                )}

        </section>
    )
}