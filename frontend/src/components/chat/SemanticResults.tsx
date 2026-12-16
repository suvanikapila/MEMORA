import { Link } from 'react-router-dom'

import {
    FileText,
    ArrowUpRight,
    SearchX,
} from 'lucide-react'

import {
    formatSimilarity,
    formatLatency,
} from '../../lib/chatUtils'

import type {
    SemanticSearchResponse,
} from '../../types/chat'


interface SemanticResultsProps {
    response: SemanticSearchResponse
}


export default function SemanticResults({
    response,
}: SemanticResultsProps) {

    if (response.status === 'failed') {
        return null
    }

    const results = response.results ?? []

    if (results.length === 0) {

        return (
            <div className="mt-3 rounded-xl
                bg-[var(--surface-secondary)] p-4">

                <SearchX size={22} />

                <p className="mt-2 text-sm">
                    Try rephrasing your search or indexing
                    additional memories.
                </p>

            </div>
        )
    }

    return (

        <section
            className="mt-4 space-y-3"
            aria-label="Retrieved memories"
        >

            {results.map((result) => (

                <article
                    key={result.chunk_id}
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
                                    font-semibold">

                                    {result.title}

                                </h4>

                                <p className="mt-1 text-xs
                                    capitalize opacity-60">

                                    {result.source}
                                    {' · '}
                                    Match #{result.rank}

                                </p>

                            </div>

                        </div>

                        <span className="text-xs font-semibold">

                            {formatSimilarity(
                                result.similarity
                            )}

                            {' similarity'}

                        </span>

                    </div>

                    {Number.isFinite(result.similarity) && (

                        <div className="mt-3 h-1.5
                            overflow-hidden rounded-full
                            bg-[var(--surface-secondary)]">

                            <div
                                className="h-full rounded-full
                                bg-[var(--primary)]"
                                style={{
                                    width: `${Math.max(
                                        0,
                                        Math.min(
                                            100,
                                            result.similarity * 100
                                        )
                                    )}%`,
                                }}
                            />

                        </div>

                    )}

                    <div className="mt-4 rounded-xl
                        bg-[var(--surface-secondary)] p-4">

                        <p className="mb-2 text-xs
                            font-semibold opacity-60">

                            Retrieved information

                        </p>

                        <p className="whitespace-pre-wrap
                            break-words text-sm leading-relaxed">

                            {result.content}

                        </p>

                    </div>

                    <Link
                        to={`/memories?note=${result.note_id}`}
                        className="mt-4 inline-flex items-center
                        gap-2 text-sm font-semibold
                        text-[var(--primary)] hover:underline"
                    >

                        View original memory

                        <ArrowUpRight size={15} />

                    </Link>

                </article>

            ))}

            <details className="rounded-xl border
                border-[var(--border)] p-3">

                <summary className="cursor-pointer
                    text-xs font-semibold">

                    Search diagnostics

                </summary>

                <div className="mt-3 space-y-2 text-xs">

                    <p>
                        Retrieved chunks: {response.count}
                    </p>

                    <p>
                        Embedding latency: {
                            formatLatency(
                                response.embedding_latency_ms
                            )
                        }
                    </p>

                    <p>
                        Database latency: {
                            formatLatency(
                                response.database_latency_ms
                            )
                        }
                    </p>

                    <p>
                        Total latency: {
                            formatLatency(
                                response.total_latency_ms
                            )
                        }
                    </p>

                    <p className="opacity-60">
                        Similarity measures semantic relevance,
                        not factual accuracy or model confidence.
                    </p>

                </div>

            </details>

        </section>
    )
}