import { useState } from 'react'

import {
    Sparkles,
    UserRound,
    Copy,
    Check,
    AlertCircle,
    Clock,
} from 'lucide-react'

import type {
    ConversationMessage,
} from '../../types/chat'

import {
    formatIntent,
    formatSimilarity,
} from '../../lib/chatUtils'

import TypingIndicator from './TypingIndicator'
import MarkdownMessage from './MarkdownMessage'
import SemanticResults from './SemanticResults'
import RAGSources from './RAGSources'
import RAGDiagnostics from './RAGDiagnostics'
import ActionApprovalCard from './ActionApprovalCard'


interface ChatBubbleProps {
    message: ConversationMessage
}


export default function ChatBubble({
    message,
}: ChatBubbleProps) {

    const [copied, setCopied] = useState(false)

    const [copyError, setCopyError] = useState(false)

    const isUser = message.role === 'user'

    const isFailed = message.status === 'failed'


    // MODE-SPECIFIC RESULTS

    const agentResult =
        message.result?.mode === 'agent'
            ? message.result.data
            : null

    const semanticResult =
        message.result?.mode === 'semantic'
            ? message.result.data
            : null

    const ragResult =
        message.result?.mode === 'rag'
            ? message.result.data
            : null


    // MESSAGE TIMESTAMP

    const time = new Date(
        message.createdAt
    ).toLocaleTimeString('en-IN', {

        hour: 'numeric',

        minute: '2-digit',

        hour12: true,

        timeZone: 'Asia/Kolkata',
    })


    // COPY COMPLETE RESPONSE

    async function copyMessage() {

        try {

            const sections = [message.content]


            // COPY SEMANTIC RESULTS

            if (semanticResult?.results?.length) {

                const memories =
                    semanticResult.results.map(
                        (result) => [

                            `Match #${result.rank}`,

                            `Title: ${result.title}`,

                            `Source: ${result.source}`,

                            `Similarity: ${formatSimilarity(
                                result.similarity
                            )}`,

                            '',

                            result.content,

                        ].join('\n')
                    )

                sections.push(...memories)
            }


            // COPY RAG SUPPORTING EVIDENCE

            if (ragResult?.sources?.length) {

                sections.push('Supporting evidence:')

                const evidence =
                    ragResult.sources.map(
                        (source) => [

                            `[${source.source_id}] ${source.title}`,

                            `Source: ${source.source}`,

                            `Similarity: ${formatSimilarity(
                                source.similarity
                            )}`,

                            '',

                            source.content,

                        ].join('\n')
                    )

                sections.push(...evidence)
            }


            await navigator.clipboard.writeText(
                sections.join('\n\n')
            )

            setCopied(true)

            setCopyError(false)

        } catch {

            setCopied(false)

            setCopyError(true)
        }
    }


    // LOADING STATE

    if (message.status === 'sending') {

        return (
            <TypingIndicator
            mode={message.mode}
            preview={message.streamPreview}
        />
        )
    }


    return (

        <article
            className={`flex items-start gap-3
                ${isUser ? 'flex-row-reverse' : ''}`}
        >

            {/* AVATAR */}

            <div
                className={`flex h-10 w-10 shrink-0
                    items-center justify-center rounded-xl
                    ${isUser
                        ? 'bg-[#d5e88b] text-[#164a41]'
                        : 'bg-[#164a41] text-[#d5e88b]'
                    }`}
            >

                {isUser
                    ? <UserRound size={19} />
                    : <Sparkles size={19} />
                }

            </div>


            {/* MESSAGE CONTAINER */}

            <div
                className={`min-w-0 space-y-2
                    ${isUser
                        ? 'max-w-[85%]'
                        : 'flex-1 max-w-full sm:max-w-[90%]'
                    }`}
            >

                {/* MESSAGE HEADER */}

                <div
                    className={`flex items-center gap-2
                        text-xs opacity-65
                        ${isUser ? 'justify-end' : ''}`}
                >

                    <span className="font-semibold">

                        {isUser ? 'You' : 'MEMORA'}

                    </span>

                    <Clock size={12} />

                    <span>{time}</span>

                </div>


                {/* MESSAGE BUBBLE */}

                <div
                    className={`rounded-2xl px-5 py-4
                        ${isUser
                            ? 'rounded-tr-sm bg-[#164a41] text-white'
                            : 'memora-card rounded-tl-sm'
                        }`}
                >

                    {/* FAILURE STATE */}

                    {isFailed && (

                        <div className="mb-3 flex items-center
                            gap-2 text-sm text-[var(--danger)]">

                            <AlertCircle size={17} />

                            Request incomplete

                        </div>

                    )}


                    {/* MESSAGE CONTENT */}

                    {isUser ? (

                        <p className="whitespace-pre-wrap
                            break-words text-sm leading-relaxed">

                            {message.content}

                        </p>

                    ) : (

                        <MarkdownMessage
                            content={message.content}
                        />

                    )}


                    {/* SEMANTIC SEARCH RESULTS */}

                    {!isUser && semanticResult && (

                        <SemanticResults
                            response={semanticResult}
                        />

                    )}


                    {/* RAG SUPPORTING EVIDENCE */}

                    {!isUser &&
                        ragResult &&
                        ragResult.status !== 'failed' && (

                            <RAGSources
                                sources={
                                    ragResult.sources ?? []
                                }
                                insufficientContext={
                                    ragResult.status ===
                                    'insufficient_context'
                                }
                            />

                        )}


                    {/* RAG DIAGNOSTICS */}

                    {!isUser && ragResult && (

                        <RAGDiagnostics
                            response={ragResult}
                        />

                    )}


                    {/* ADDITIONAL ERROR INFORMATION */}

                    {isFailed &&
                        message.error &&
                        message.error !== message.content && (

                            <p className="mt-3 text-xs
                                opacity-70 break-words">

                                {message.error}

                            </p>

                        )}


                    {/* AGENT DIAGNOSTICS */}

                    {agentResult?.intent && (

                        <details className="mt-4 rounded-xl
                            border border-[var(--border)] p-3">

                            <summary className="cursor-pointer
                                text-xs font-semibold opacity-70">

                                Agent diagnostics

                            </summary>

                            <div className="mt-3
                                space-y-2 text-xs">

                                <p>

                                    Intent:
                                    {' '}
                                    {formatIntent(
                                        agentResult.intent
                                    )}

                                </p>

                                {agentResult.selected_tool && (

                                    <p>

                                        Tool:
                                        {' '}
                                        {agentResult.selected_tool}

                                    </p>

                                )}

                                <p>

                                    Initial response status:
                                    {' '}
                                    {formatIntent(
                                        agentResult.status
                                    )}

                                </p>

                            </div>

                        </details>

                    )}


                    {/* ACTION APPROVAL INTERFACE */}

                    {!isUser && agentResult?.action_id && (

                        <ActionApprovalCard
                            key={agentResult.action_id}
                            actionId={agentResult.action_id}
                        />

                    )}

                </div>


                {/* MESSAGE ACTIONS */}

                {!isUser && message.content && (

                    <div className="flex items-center gap-3">

                        <button
                            type="button"
                            onClick={copyMessage}
                            aria-label="Copy response"
                            className="flex items-center gap-1.5
                                rounded-lg px-2 py-1 text-xs
                                opacity-65 hover:opacity-100"
                        >

                            {copied
                                ? <Check size={14} />
                                : <Copy size={14} />
                            }

                            {copied ? 'Copied' : 'Copy'}

                        </button>

                        {copyError && (

                            <span
                                role="alert"
                                className="text-xs"
                            >

                                Unable to copy response.

                            </span>

                        )}

                    </div>

                )}

            </div>

        </article>
    )
}