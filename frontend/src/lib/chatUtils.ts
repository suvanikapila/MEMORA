import type {
    ChatMode,
    ChatSettings,
    ChatMessage,
    Conversation,
    ConversationMessage,
    ChatResult,
} from '../types/chat'


// DEFAULT AI SETTINGS

export const DEFAULT_CHAT_SETTINGS: ChatSettings = {

    allowExternalProcessing: false,

    retrievalMode: 'hybrid',

    useReranking: true,

    topK: 5,

    minSimilarity: 0.65,

    source: 'all',
}


// CHAT MODE INFORMATION

export const CHAT_MODES = [

    {
        value: 'agent',
        label: 'AI Assistant',
        description:
            'Ask questions, plan actions and manage commitments.',
        placeholder:
            'Ask MEMORA anything...',
        maxLength: 4000,
    },

    {
        value: 'rag',
        label: 'Ask My Memories',
        description:
            'Get answers grounded in your saved information.',
        placeholder:
            'What would you like to recall?',
        maxLength: 1000,
    },

    {
        value: 'semantic',
        label: 'Semantic Search',
        description:
            'Find information based on meaning, not just keywords.',
        placeholder:
            'Search your memories by meaning...',
        maxLength: 1000,
    },

] as const


// GET MODE CONFIGURATION

export function getChatMode(mode: ChatMode) {

    return CHAT_MODES.find(
        (item) => item.value === mode
    ) ?? CHAT_MODES[0]
}


// CREATE UNIQUE ID

export function createChatId(): string {

    return crypto.randomUUID()
}


// CREATE NEW CONVERSATION

export function createConversation(
    mode: ChatMode = 'agent'
): Conversation {

    const now = new Date().toISOString()

    return {
        id: createChatId(),
        title: 'New conversation',
        mode,
        messages: [],
        createdAt: now,
        updatedAt: now,
    }
}


// CREATE USER MESSAGE

export function createUserMessage(
    content: string,
    mode: ChatMode
): ConversationMessage {

    return {
        id: createChatId(),
        role: 'user',
        content: content.trim(),
        mode,
        status: 'completed',
        createdAt: new Date().toISOString(),
    }
}


// CREATE ASSISTANT PLACEHOLDER

export function createAssistantMessage(
    mode: ChatMode
): ConversationMessage {

    return {
        id: createChatId(),
        role: 'assistant',
        content: '',
        mode,
        status: 'sending',
        createdAt: new Date().toISOString(),
    }
}


// GENERATE CONVERSATION TITLE

export function generateConversationTitle(
    message: string
): string {

    const clean = message
        .trim()
        .replace(/\s+/g, ' ')

    if (clean.length <= 48) {

        return clean || 'New conversation'
    }

    return `${clean.slice(0, 45)}...`
}


// PREPARE RAG HISTORY

export function buildRAGHistory(
    messages: ConversationMessage[]
): ChatMessage[] {

    return messages

        .filter(
            (message) =>
                message.mode === 'rag' &&
                message.status === 'completed' &&
                message.content.trim().length > 0
        )

        .slice(-6)

        .map((message) => ({

            role: message.role,

            content: message.content
                .trim()
                .slice(0, 2000),
        }))
}


// EXTRACT DISPLAYABLE RESPONSE

export function getChatResultText(
    result: ChatResult
): string {

    switch (result.mode) {

        case 'agent':

            return result.data.response ||
                result.data.error ||
                'No response was returned.'


        case 'rag':

            return result.data.answer ||
                result.data.error ||
                'No answer was returned.'


        case 'semantic':

            if (result.data.status === 'failed') {

                return result.data.error ||
                    'Semantic search failed.'
            }

            if (result.data.count === 0) {

                return 'No sufficiently relevant memories were found.'
            }

            return `Found ${result.data.count} relevant memory chunk${result.data.count === 1 ? '' : 's'
                }.`
    }
}


// FORMAT AI LATENCY

export function formatLatency(
    milliseconds?: number | null
): string {

    if (
        milliseconds == null ||
        !Number.isFinite(milliseconds) ||
        milliseconds < 0
    ) {

        return 'Unavailable'
    }

    if (milliseconds < 1000) {

        return `${Math.round(milliseconds)} ms`
    }

    return `${(milliseconds / 1000).toFixed(2)} s`
}


// FORMAT TOKEN COUNT

export function formatTokenCount(
    tokens?: number | null
): string {

    if (tokens == null) {

        return 'Unavailable'
    }

    return tokens.toLocaleString('en-IN')
}


// FORMAT SIMILARITY

export function formatSimilarity(
    similarity?: number | null
): string {

    if (
        similarity == null ||
        !Number.isFinite(similarity)
    ) {

        return 'Unavailable'
    }

    return `${(similarity * 100).toFixed(1)}%`
}


// FORMAT INTENT

export function formatIntent(
    intent?: string | null
): string {

    if (!intent) {

        return 'Unknown'
    }

    return intent

        .split('_')

        .map(
            (word) =>
                word.charAt(0).toUpperCase() +
                word.slice(1)
        )

        .join(' ')
}