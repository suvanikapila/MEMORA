import type {
    ChatMode,
    ChatResult,
    MessageStatus,
    RetrievalMode,
    Conversation,
    ConversationMessage,
} from './chat'

import type { MemorySource } from './briefing'


export interface ConversationCreateRequest {
    mode: ChatMode
    title?: string
}


export interface ConversationUpdateRequest {
    title: string
}


export interface ConversationMessageRequest {
    request_id?: string

    message: string

    allow_external_processing: boolean

    top_k?: number

    min_similarity?: number

    retrieval_mode?: RetrievalMode

    use_reranking?: boolean

    source?: MemorySource | null
}


export interface PendingConversationRequest {
    conversationId: string

    payload: ConversationMessageRequest & {
        request_id: string
    }

    createdAt: string
}


export interface ServerConversation {
    conversation_id: string
    title: string
    mode: ChatMode
    created_at: string
    updated_at: string
}


export interface ServerConversationMessage {
    message_id: string
    conversation_id: string
    sequence_number: number
    role: 'user' | 'assistant'
    content: string
    status: MessageStatus
    result: ChatResult | null
    error: string | null
    created_at: string
    updated_at: string
}


export interface ConversationDetailResponse
    extends ServerConversation {

    messages: ServerConversationMessage[]
}


export interface ConversationListResponse {
    count: number
    total: number
    limit: number
    offset: number
    conversations: ServerConversation[]
}


export interface ConversationTurnResponse {
    conversation: ServerConversation
    user_message: ServerConversationMessage
    assistant_message: ServerConversationMessage
}


export function mapServerMessage(
    message: ServerConversationMessage,
    mode: ChatMode,
): ConversationMessage {

    return {
        id: message.message_id,
        role: message.role,
        content: message.content,
        mode,
        status: message.status,
        createdAt: message.created_at,
        result: message.result ?? undefined,
        error: message.error ?? undefined,
    }
}


export function mapServerConversation(
    conversation: ServerConversation,
    messages: ServerConversationMessage[] = [],
): Conversation {

    return {
        id: conversation.conversation_id,
        title: conversation.title,
        mode: conversation.mode,
        createdAt: conversation.created_at,
        updatedAt: conversation.updated_at,

        messages: [...messages]
            .sort(
                (a, b) =>
                    a.sequence_number -
                    b.sequence_number
            )
            .map(
                message =>
                    mapServerMessage(
                        message,
                        conversation.mode,
                    )
            ),
    }
}