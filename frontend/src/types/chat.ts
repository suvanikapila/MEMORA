import type { MemorySource } from './briefing'


// CHAT MODES

export type ChatMode =
    | 'agent'
    | 'rag'
    | 'semantic'


// CONVERSATION HISTORY

export interface ChatMessage {
    role: 'user' | 'assistant'
    content: string
}


// AGENT INTENTS

export type AgentIntent =
    | 'recall'
    | 'extract'
    | 'calendar_action'
    | 'task_action'
    | 'reminder'
    | 'general'
    | 'clarification'
    | 'unsupported'


// AGENT REQUEST

export interface AgentRequest {
    message: string
    allow_external_processing: boolean
}


// AGENT RESPONSE

export interface AgentResponse {
    status: string
    message: string
    intent?: AgentIntent | null
    reasoning_summary?: string | null
    selected_tool?: string | null
    requires_approval: boolean
    response: string
    error?: string | null
    tool_result?: Record<string, unknown> | null
    action_plan?: Record<string, unknown> | null
    action_id?: string | null
}


// RETRIEVAL MODES

export type RetrievalMode =
    | 'semantic'
    | 'hybrid'


// RAG REQUEST

export interface RAGRequest {
    question: string
    top_k?: number
    min_similarity?: number
    history?: ChatMessage[]
    retrieval_mode?: RetrievalMode
    use_reranking?: boolean
    source?: MemorySource | null
    allow_external_processing: boolean
}


// RAG SOURCE CITATIONS

export interface RAGSource {
    source_id: number
    note_id: number
    chunk_id: number
    title: string
    content: string
    source: string
    similarity?: number | null
}


// RAG RESPONSE

export interface RAGResponse {
    status:
    | 'answered'
    | 'insufficient_context'
    | 'failed'

    question: string
    answer: string
    sources: RAGSource[]

    model?: string | null

    retrieved_count: number
    context_characters: number

    retrieval_latency_ms?: number | null
    generation_latency_ms?: number | null
    total_latency_ms?: number | null

    input_tokens?: number | null
    output_tokens?: number | null

    error?: string | null

    rewritten_question?: string | null

    retrieval_mode: string
    reranking_applied: boolean
}


// SEMANTIC SEARCH REQUEST

export interface SemanticSearchRequest {
    query: string
    top_k?: number
    min_similarity?: number
    source?: MemorySource | null
    allow_external_processing: boolean
}


// RETRIEVED MEMORY

export interface RetrievedMemory {
    rank: number
    chunk_id: number
    note_id: number
    chunk_index: number

    title: string
    content: string
    source: string

    similarity: number

    start_char: number
    end_char: number

    created_at: string
}


// SEMANTIC SEARCH RESPONSE

export interface SemanticSearchResponse {
    status:
    | 'success'
    | 'no_results'
    | 'failed'

    query: string
    results: RetrievedMemory[]
    count: number

    embedding_latency_ms?: number | null
    database_latency_ms?: number | null
    total_latency_ms?: number | null

    error?: string | null
}


// ACTION APPROVAL STATUS

export type ActionStatus =
    | 'pending'
    | 'executing'
    | 'completed'
    | 'rejected'
    | 'expired'
    | 'failed'


// PENDING ACTION

export interface PendingActionResponse {
    action_id: string
    status: ActionStatus

    action_plan: Record<string, unknown>

    created_at: string
    expires_at: string

    approved_at?: string | null
    executed_at?: string | null
    updated_at?: string | null

    result?: Record<string, unknown> | null
    error?: string | null
}


// CHAT CONFIGURATION

export interface ChatSettings {
    allowExternalProcessing: boolean
    retrievalMode: RetrievalMode
    useReranking: boolean
    topK: number
    minSimilarity: number
    source: MemorySource | 'all'
}


// FRONTEND MESSAGE STATE

export type MessageStatus =
    | 'sending'
    | 'completed'
    | 'failed'


// MODE-SPECIFIC RESPONSE

export type ChatResult =
    | {
        mode: 'agent'
        data: AgentResponse
    }
    | {
        mode: 'rag'
        data: RAGResponse
    }
    | {
        mode: 'semantic'
        data: SemanticSearchResponse
    }


// FRONTEND CHAT MESSAGE

export interface ConversationMessage {

    // Temporary UI-only streaming text.
    // Never sent to or persisted by the backend.

    streamPreview?: string

    id: string

    role: 'user' | 'assistant'

    content: string

    mode: ChatMode

    status: MessageStatus

    createdAt: string

    result?: ChatResult

    error?: string
}


// CONVERSATION SESSION

export interface Conversation {
    id: string
    title: string
    mode: ChatMode
    messages: ConversationMessage[]
    createdAt: string
    updatedAt: string
}