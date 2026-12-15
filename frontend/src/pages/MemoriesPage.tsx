import { useMemo, useState } from 'react'

import { useSearchParams } from 'react-router-dom'

import {
    Brain,
    RefreshCw,
    Database,
    SearchX,
    AlertCircle,
    Plus,
    UploadCloud,
} from 'lucide-react'

import MemoryCard from '../components/memory/MemoryCard'
import MemoryFilters from '../components/memory/MemoryFilters'
import MemoryDetail from '../components/memory/MemoryDetail'
import CaptureMemoryDialog from '../components/memory/CaptureMemoryDialog'

import UploadDocumentDialog from '../components/memory/UploadDocumentDialog'

import { useMemories } from '../hooks/useMemories'

import { filterMemories } from '../lib/memoryUtils'
import { cn } from '../lib/utils'
import { getApiError } from '../services/api'

import type {
    MemoryFilters as MemoryFiltersType,
    MemoryView,
} from '../types/memory'


// DEFAULT FILTERS

const DEFAULT_FILTERS: MemoryFiltersType = {
    search: '',
    source: 'all',
    category: 'all',
    sort: 'newest',
}


// MAIN PAGE

export default function MemoriesPage() {

    const [searchParams, setSearchParams] =
        useSearchParams()

    const isCaptureOpen =
        searchParams.get('new') === '1'


    const isUploadOpen = searchParams.get('upload') === '1' && !isCaptureOpen

    function openUpload() {
        setSearchParams(previous => {
            const next = new URLSearchParams(previous)
            next.delete('note')
            next.delete('new')
            next.delete('upload')
            next.set('upload', '1')
            return next
        })
    }

    function closeUpload() {
        setSearchParams(previous => {
            const next = new URLSearchParams(previous)
            next.delete('upload')
            return next
        }, { replace: true })
    }

    // FILTER STATE

    const [filters, setFilters] =
        useState<MemoryFiltersType>(() => ({
            ...DEFAULT_FILTERS,
            search: searchParams.get('q') || '',
        }))


    // GRID / LIST VIEW

    const [view, setView] =
        useState<MemoryView>(() => {

            const savedView =
                localStorage.getItem(
                    'memora-memory-view'
                )

            return savedView === 'list'
                ? 'list'
                : 'grid'
        })


    // SELECTED MEMORY

    const noteParam =
        searchParams.get('note')

    const parsedNote =
        noteParam ? Number(noteParam) : null

    const selectedNote =
        parsedNote !== null &&
            Number.isSafeInteger(parsedNote) &&
            parsedNote > 0
            ? parsedNote
            : null


    // LOAD MEMORIES

    const {
        data,
        isLoading,
        isFetching,
        isError,
        error,
        refetch,
    } = useMemories(
        filters.source === 'all'
            ? undefined
            : filters.source
    )

    const memories = useMemo(
        () => data?.data ?? [],
        [data]
    )

    const filteredMemories = useMemo(
        () => filterMemories(memories, filters),
        [memories, filters]
    )


    // CHANGE VIEW

    function changeView(nextView: MemoryView) {

        setView(nextView)

        localStorage.setItem(
            'memora-memory-view',
            nextView
        )
    }


    // OPEN MEMORY DETAIL

    function openMemory(noteId: number) {

        setSearchParams((previous) => {

            const next =
                new URLSearchParams(previous)

            next.delete('new')
            next.delete('upload')

            next.set('note', String(noteId))

            return next
        })
    }


    // CLOSE MEMORY DETAIL

    function closeMemory() {

        setSearchParams((previous) => {

            const next =
                new URLSearchParams(previous)

            next.delete('note')

            return next

        }, { replace: true })
    }


    // OPEN CAPTURE FORM

    function openCapture() {

        setSearchParams((previous) => {

            const next =
                new URLSearchParams(previous)

            next.delete('note')

            next.delete('upload')
            next.set('new', '1')

            return next
        })
    }


    // CLOSE CAPTURE FORM

    function closeCapture() {

        setSearchParams((previous) => {

            const next =
                new URLSearchParams(previous)

            next.delete('new')
            next.delete('upload')

            return next

        }, { replace: true })
    }


    // HANDLE SUCCESSFUL MEMORY CREATION

    function handleMemoryCreated(noteId: number) {

        setFilters({ ...DEFAULT_FILTERS })

        setSearchParams((previous) => {

            const next =
                new URLSearchParams(previous)

            next.delete('new')
            next.delete('upload')

            next.delete('q')

            next.set('note', String(noteId))

            return next

        }, { replace: true })
    }


    return (

        <div className="animate-enter space-y-7">

            {/* PAGE HEADER */}

            <div className="flex flex-wrap items-center justify-between gap-5">

                <div>

                    <p className="memora-label mb-2">
                        Your personal knowledge space
                    </p>

                    <h1 className="memora-heading text-4xl md:text-5xl">
                        My memories.
                    </h1>

                    <p className="mt-3 text-[var(--text-secondary)]">
                        Everything worth remembering,
                        in one place.
                    </p>

                </div>


                {/* HEADER ACTIONS */}

                <div className="flex flex-wrap items-center gap-3">

                    <button
                        type="button"
                        onClick={() => refetch()}
                        disabled={isFetching}
                        className="
                            inline-flex min-h-12
                            items-center gap-2
                            rounded-xl
                            border border-[var(--border)]
                            bg-[var(--surface)]
                            px-5 py-3
                            text-sm font-bold
                            transition-colors
                            hover:bg-[var(--surface-hover)]
                            disabled:opacity-60
                        "
                    >

                        <RefreshCw
                            size={18}
                            className={
                                isFetching
                                    ? 'animate-spin'
                                    : ''
                            }
                        />

                        Refresh

                    </button>


                    <button type="button" onClick={openUpload}
                        className="inline-flex min-h-12 items-center gap-2 rounded-xl border border-[var(--border)] bg-[var(--surface)] px-5 py-3 text-sm font-bold hover:bg-[var(--surface-hover)]">
                        <UploadCloud size={20} />
                        Upload document
                    </button>

                    <button
                        type="button"
                        onClick={openCapture}
                        className="
                            inline-flex min-h-12
                            items-center gap-2
                            rounded-xl
                            bg-[var(--primary)]
                            px-5 py-3
                            text-sm font-extrabold
                            text-[var(--primary-text)]
                            transition-colors
                            hover:bg-[var(--primary-hover)]
                        "
                    >

                        <Plus size={20} />

                        Capture a memory

                    </button>

                </div>

            </div>


            {/* MEMORY SUMMARY */}

            <section className="relative overflow-hidden rounded-[28px] bg-[#164A41] p-6 text-white md:p-8">

                <div className="relative z-10 flex items-center gap-5">

                    <div className="flex h-16 w-16 shrink-0 items-center justify-center rounded-2xl bg-[#D5E88B] text-[#164A41]">

                        <Brain size={32} />

                    </div>

                    <div>

                        <p className="text-sm font-semibold text-[#D5E88B]">
                            Your second brain
                        </p>

                        <h2 className="mt-1 text-2xl font-bold md:text-3xl">
                            A little less to remember.
                        </h2>

                        <p className="mt-2 text-sm text-[#D1E2D8]">
                            Keep your notes, emails, documents
                            and important information connected.
                        </p>

                    </div>

                </div>

                <div
                    aria-hidden="true"
                    className="absolute -right-16 -top-24 h-72 w-72 rounded-full border-[30px] border-white/5"
                />

            </section>


            {/* FILTERS */}

            <MemoryFilters
                filters={filters}
                view={view}
                onChange={setFilters}
                onViewChange={changeView}
            />


            {/* RESULT COUNT */}

            {!isLoading && !isError && (

                <div className="flex flex-wrap items-center justify-between gap-3">

                    <p className="flex items-center gap-2 text-sm font-semibold text-[var(--text-secondary)]">

                        <Database size={17} />

                        Showing {filteredMemories.length} of {
                            memories.length
                        } loaded memories

                    </p>

                    {memories.length === 100 && (

                        <p className="text-xs text-[var(--text-muted)]">
                            Showing up to 100 records per source selection.
                        </p>

                    )}

                </div>

            )}


            {/* LOADING SKELETONS */}

            {isLoading && (

                <div
                    aria-label="Loading memories"
                    className="grid gap-5 sm:grid-cols-2 xl:grid-cols-3"
                >

                    {Array.from({ length: 6 }).map((_, index) => (

                        <div
                            key={index}
                            className="memora-card animate-pulse space-y-5 p-6"
                        >

                            <div className="h-12 w-12 rounded-xl bg-[var(--surface-secondary)]" />

                            <div className="h-5 w-3/4 rounded bg-[var(--surface-secondary)]" />

                            <div className="h-4 w-full rounded bg-[var(--surface-secondary)]" />

                            <div className="h-4 w-2/3 rounded bg-[var(--surface-secondary)]" />

                            <div className="h-8 w-24 rounded-lg bg-[var(--surface-secondary)]" />

                        </div>

                    ))}

                </div>

            )}


            {/* ERROR STATE */}

            {isError && (

                <div className="memora-card space-y-4 p-10 text-center">

                    <AlertCircle
                        size={38}
                        className="mx-auto text-[var(--danger)]"
                    />

                    <h2 className="text-xl font-bold">
                        Unable to load memories
                    </h2>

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


            {/* EMPTY STATE */}

            {!isLoading &&
                !isError &&
                filteredMemories.length === 0 && (

                    <div className="memora-card flex flex-col items-center gap-4 p-12 text-center">

                        <div className="rounded-3xl bg-[var(--surface-secondary)] p-6">

                            <SearchX
                                size={36}
                                className="text-[var(--text-secondary)]"
                            />

                        </div>

                        <h2 className="text-xl font-bold">

                            {memories.length === 0 &&
                                filters.source === 'all'
                                ? 'Your memory space is waiting'
                                : 'No memories found'}

                        </h2>

                        <p className="max-w-md text-sm text-[var(--text-secondary)]">

                            {memories.length === 0 &&
                                filters.source === 'all'
                                ? 'Capture your first memory and start building your personal knowledge space.'
                                : 'Try a different search or clear your filters to explore your memories.'}

                        </p>

                        <div className="flex flex-wrap justify-center gap-3">

                            <button
                                type="button"
                                onClick={() =>
                                    setFilters({
                                        ...DEFAULT_FILTERS
                                    })
                                }
                                className="rounded-xl border border-[var(--border)] px-5 py-3 text-sm font-bold transition-colors hover:bg-[var(--surface-hover)]"
                            >

                                Clear filters

                            </button>

                            <button
                                type="button"
                                onClick={openCapture}
                                className="inline-flex items-center gap-2 rounded-xl bg-[var(--primary)] px-5 py-3 text-sm font-bold text-[var(--primary-text)] transition-colors hover:bg-[var(--primary-hover)]"
                            >

                                <Plus size={18} />

                                Capture a memory

                            </button>

                        </div>

                    </div>

                )}


            {/* MEMORY COLLECTION */}

            {!isLoading &&
                !isError &&
                filteredMemories.length > 0 && (

                    <div
                        className={cn(
                            'grid gap-5',
                            view === 'grid'
                                ? 'grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 2xl:grid-cols-4'
                                : 'grid-cols-1'
                        )}
                    >

                        {filteredMemories.map((memory) => (

                            <MemoryCard
                                key={memory.note_id}
                                memory={memory}
                                view={view}
                                onOpen={openMemory}
                            />

                        ))}

                    </div>

                )}


            {/* MEMORY DETAIL PANEL */}

            <MemoryDetail
                noteId={
                    isCaptureOpen || isUploadOpen
                        ? null
                        : selectedNote
                }
                onClose={closeMemory}
            />


            {isUploadOpen && <UploadDocumentDialog
                open={isUploadOpen}
                onClose={closeUpload}
                onCreated={handleMemoryCreated}
            />}

            {/* CAPTURE MEMORY DIALOG */}

            <CaptureMemoryDialog
                open={isCaptureOpen}
                onClose={closeCapture}
                onCreated={handleMemoryCreated}
            />

        </div>

    )
}
