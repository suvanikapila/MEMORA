import {
    Activity,
    Clock,
    Database,
    Cpu,
} from 'lucide-react'

import type { RAGResponse } from '../../types/chat'

import {
    formatLatency,
    formatTokenCount,
    formatIntent,
} from '../../lib/chatUtils'


interface RAGDiagnosticsProps {
    response: RAGResponse
}


interface MetricProps {
    label: string
    value: string | number
}


function Metric({
    label,
    value,
}: MetricProps) {

    return (

        <div className="min-w-0 rounded-xl
            bg-[var(--surface-secondary)] p-3">

            <p className="text-xs opacity-60">

                {label}

            </p>

            <p className="mt-1 break-words
                text-sm font-semibold">

                {value}

            </p>

        </div>
    )
}


export default function RAGDiagnostics({
    response,
}: RAGDiagnosticsProps) {

    return (

        <details className="mt-4 rounded-xl
            border border-[var(--border)] p-3">

            <summary className="cursor-pointer
                text-xs font-semibold">

                <span className="inline-flex
                    items-center gap-2">

                    <Activity size={15} />

                    Retrieval and generation diagnostics

                </span>

            </summary>

            <div className="mt-4 space-y-4">

                {/* PIPELINE INFORMATION */}

                <section>

                    <div className="mb-2 flex
                        items-center gap-2 text-xs
                        font-semibold">

                        <Database size={15} />

                        Retrieval pipeline

                    </div>

                    <div className="grid grid-cols-2 gap-2">

                        <Metric
                            label="Retrieval strategy"
                            value={formatIntent(
                                response.retrieval_mode
                            )}
                        />

                        <Metric
                            label="Reranking"
                            value={
                                response.reranking_applied
                                    ? 'Applied'
                                    : 'Not applied'
                            }
                        />

                        <Metric
                            label="Retrieved chunks"
                            value={response.retrieved_count}
                        />

                        <Metric
                            label="Context characters"
                            value={
                                response.context_characters
                                    .toLocaleString('en-IN')
                            }
                        />

                        <Metric
                            label="Answer status"
                            value={formatIntent(
                                response.status
                            )}
                        />

                        <Metric
                            label="Returned sources"
                            value={response.sources.length}
                        />

                    </div>

                </section>


                {/* LATENCY INFORMATION */}

                <section>

                    <div className="mb-2 flex
                        items-center gap-2 text-xs
                        font-semibold">

                        <Clock size={15} />

                        Performance

                    </div>

                    <div className="grid grid-cols-2
                        gap-2 sm:grid-cols-3">

                        <Metric
                            label="Retrieval"
                            value={formatLatency(
                                response.retrieval_latency_ms
                            )}
                        />

                        <Metric
                            label="Generation"
                            value={formatLatency(
                                response.generation_latency_ms
                            )}
                        />

                        <Metric
                            label="Total latency"
                            value={formatLatency(
                                response.total_latency_ms
                            )}
                        />

                    </div>

                </section>


                {/* MODEL AND TOKEN USAGE */}

                <section>

                    <div className="mb-2 flex
                        items-center gap-2 text-xs
                        font-semibold">

                        <Cpu size={15} />

                        Model and token usage

                    </div>

                    <div className="grid grid-cols-2 gap-2">

                        <Metric
                            label="Input tokens"
                            value={formatTokenCount(
                                response.input_tokens
                            )}
                        />

                        <Metric
                            label="Output tokens"
                            value={formatTokenCount(
                                response.output_tokens
                            )}
                        />

                    </div>

                    <div className="mt-2">

                        <Metric
                            label="Generation model"
                            value={
                                response.model ||
                                'Unavailable'
                            }
                        />

                    </div>

                </section>


                {/* QUERY REWRITING */}

                {response.rewritten_question &&
                    response.rewritten_question !==
                    response.question && (

                        <section className="rounded-xl
                            bg-[var(--surface-secondary)] p-3">

                            <h4 className="text-xs
                                font-semibold">

                                Query rewriting

                            </h4>

                            <p className="mt-3 text-xs
                                opacity-60">

                                Original question

                            </p>

                            <p className="mt-1 break-words
                                text-sm">

                                {response.question}

                            </p>

                            <p className="mt-3 text-xs
                                opacity-60">

                                Rewritten question

                            </p>

                            <p className="mt-1 break-words
                                text-sm">

                                {response.rewritten_question}

                            </p>

                        </section>

                    )}

            </div>

        </details>
    )
}