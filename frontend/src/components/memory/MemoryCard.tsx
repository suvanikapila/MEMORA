
import {
    ArrowUpRight,
    Cloud,
    Brain,
} from 'lucide-react'

import { motion } from 'motion/react'

import type {
    Memory,
    MemoryView,
} from '../../types/memory'

import {
    getSourceStyle,
    formatCategory,
    formatConfidence,
    getMemoryDate,
    formatMemoryDateTime,
    getMemorySender,
    getMemoryPreview,
} from '../../lib/memoryUtils'

import { cn } from '../../lib/utils'

interface MemoryCardProps {
    memory: Memory
    view: MemoryView
    onOpen: (noteId: number) => void
}

export default function MemoryCard({
    memory,
    view,
    onOpen,
}: MemoryCardProps) {

    const source = getSourceStyle(memory.source)
    const SourceIcon = source.icon

    const classification = memory.classification

    const isList = view === 'list'

    const sender = getMemorySender(memory)

    const preview = getMemoryPreview(memory)

    const displayDate = formatMemoryDateTime(
        getMemoryDate(memory)
    )

    return (

        <motion.button
            layout
            type="button"
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.2 }}
            onClick={() => onOpen(memory.note_id)}
            className={cn(
                'memora-card memora-interactive',
                'group w-full cursor-pointer text-left',
                'p-5 md:p-6',
                isList
                    ? 'flex flex-col gap-4 sm:flex-row sm:items-center'
                    : 'flex h-full flex-col gap-4'
            )}
        >

            {/* SOURCE AND DATE */}

            <div className="flex w-full shrink-0 items-center gap-3 sm:w-auto">

                <div
                    className="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl"
                    style={{
                        backgroundColor: source.background,
                        color: source.color,
                    }}
                >
                    <SourceIcon size={22} />
                </div>

                {!isList && (

                    <div className="min-w-0 flex-1">

                        <p className="text-sm font-bold text-[var(--text-primary)]">
                            {source.label}
                        </p>

                        <p
                            className="text-xs leading-relaxed text-[var(--text-muted)]"
                            title={
                                memory.source === 'email'
                                    ? 'Email received time, or import time if unavailable'
                                    : 'Memory creation time'
                            }
                        >
                            {displayDate}
                        </p>

                    </div>

                )}

                {!isList && memory.external_provider && (

                    <Cloud
                        size={17}
                        className="ml-auto shrink-0 text-[var(--text-muted)]"
                        aria-label="Imported memory"
                    />

                )}

            </div>


            {/* CONTENT */}

            <div className="min-w-0 flex-1">

                <h3 className="line-clamp-2 break-words text-lg font-bold text-[var(--text-primary)]">

                    {memory.title}

                </h3>

                {sender && (

                    <p
                        className="mt-2 truncate text-xs font-semibold text-[var(--text-muted)]"
                        title={sender}
                    >

                        From: {sender}

                    </p>

                )}

                <p
                    className={cn(
                        'mt-2 break-words text-sm leading-relaxed text-[var(--text-secondary)]',
                        isList
                            ? 'line-clamp-1'
                            : 'line-clamp-3'
                    )}
                >

                    {preview || 'No content available.'}

                </p>

            </div>


            {/* CLASSIFICATION */}

            <div
                className={cn(
                    'flex flex-wrap items-center gap-2',
                    !isList && 'mt-auto'
                )}
            >

                <span className="rounded-lg bg-[var(--surface-secondary)] px-3 py-1.5 text-xs font-bold text-[var(--text-primary)]">

                    {formatCategory(
                        classification.effective_category
                    )}

                </span>

                {classification.classification_status ===
                    'classified' &&
                    classification.confidence !== null && (

                        <span className="flex items-center gap-1 text-xs font-semibold text-[var(--success)]">

                            <Brain size={14} />

                            {formatConfidence(
                                classification.confidence
                            )}

                        </span>

                    )}

                {classification.classification_status ===
                    'abstained' && (

                        <span className="text-xs font-semibold text-[var(--warning)]">

                            Needs review

                        </span>

                    )}

            </div>


            {/* FOOTER */}

            <div
                className={cn(
                    'flex items-center justify-between gap-3',
                    !isList &&
                    'border-t border-[var(--border)] pt-4'
                )}
            >

                <span className="text-xs font-medium text-[var(--text-muted)]">

                    {isList
                        ? displayDate
                        : 'View memory'}

                </span>

                <ArrowUpRight
                    size={18}
                    className="shrink-0 text-[var(--text-secondary)] transition-transform group-hover:-translate-y-1 group-hover:translate-x-1"
                />

            </div>

        </motion.button>

    )
}
