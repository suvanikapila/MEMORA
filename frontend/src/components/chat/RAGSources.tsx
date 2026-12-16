import { Link } from 'react-router-dom'

import {
    BookOpen,
    FileText,
    ArrowUpRight,
    SearchX,
} from 'lucide-react'

import type { RAGSource } from '../../types/chat'

import { formatSimilarity } from '../../lib/chatUtils'


interface RAGSourcesProps {
    sources: RAGSource[]
    insufficientContext?: boolean
}


export default function RAGSources({
    sources,
    insufficientContext = false,
}: RAGSourcesProps) {

    if (!sources.length) {

        return (
            <div className="mt-4 flex items-start gap-3
                rounded-xl bg-[var(--surface-secondary)] p-4">

                <SearchX
                    size={20}
                    className="shrink-0"
                />

                <div>

                    <p className="text-sm font-semibold">
                        No supporting sources
                    </p>

                    <p className="mt-1 text-xs opacity-70">
                        No supporting memory sources were
                        returned for this answer.
                    </p>

                </div>

            </div>
        )
    }

    return (

        <section
            className="mt-5 space-y-3"
            aria-label="Supporting memory sources"
        >

            <div className="flex items-center gap-2">

                <BookOpen size={18} />

                <h3 className="text-sm font-semibold">

                    Supporting evidence

                </h3>

                <span className="ml-auto text-xs opacity-60">

                    {sources.length}
                    {' '}
                    {sources.length === 1
                        ? 'source'
                        : 'sources'}

                </span>

            </div>

            {insufficientContext && (

                <p className="rounded-xl
                    bg-[var(--surface-secondary)]
                    p-3 text-xs leading-relaxed">

                    Related memories were retrieved,
                    but they may not contain enough
                    information to answer your question.

                </p>

            )}

            {sources.map((source) => (

                <article
                    key={`${source.source_id}-${source.chunk_id}`}
                    className="rounded-2xl border
                    border-[var(--border)] p-4"
                >

                    <div className="flex flex-wrap
                        items-start justify-between gap-3">

                        <div className="flex min-w-0
                            items-start gap-3">

                            <div className="flex h-10 w-10
                                shrink-0 items-center
                                justify-center rounded-xl
                                bg-[#d5e88b] text-[#164a41]">

                                <FileText size={20} />

                            </div>

                            <div className="min-w-0">

                                <h4 className="break-words
                                    text-sm font-semibold">

                                    [{source.source_id}]
                                    {' '}
                                    {source.title}

                                </h4>

                                <p className="mt-1 text-xs
                                    capitalize opacity-60">

                                    {source.source}

                                </p>

                            </div>

                        </div>

                        {source.similarity != null && (

                            <span className="text-xs
                                font-medium opacity-75">

                                {formatSimilarity(
                                    source.similarity
                                )}
                                {' similarity'}

                            </span>

                        )}

                    </div>

                    <details
                        open={sources.length === 1}
                        className="mt-3 rounded-xl
                        bg-[var(--surface-secondary)] p-3"
                    >

                        <summary className="cursor-pointer
                            text-xs font-semibold">

                            View retrieved evidence

                        </summary>

                        <p className="mt-3 whitespace-pre-wrap
                            break-words text-sm leading-relaxed">

                            {source.content}

                        </p>

                    </details>

                    <Link
                        to={`/memories?note=${source.note_id}`}
                        className="mt-3 inline-flex
                        items-center gap-2 text-xs font-semibold
                        text-[var(--primary)] hover:underline"
                    >

                        View original memory

                        <ArrowUpRight size={14} />

                    </Link>

                </article>

            ))}

        </section>
    )
}