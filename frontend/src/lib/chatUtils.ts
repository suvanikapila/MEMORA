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

    const history: ChatMessage[] = []

    for (let index = 0; index < messages.length - 1; index++) {

        const userMessage = messages[index]

        const assistantMessage = messages[index + 1]

        if (
            userMessage.role !== 'user' ||
            assistantMessage.role !== 'assistant' ||
            userMessage.mode !== 'rag' ||
            assistantMessage.mode !== 'rag' ||
            userMessage.status !== 'completed' ||
            assistantMessage.status !== 'completed' ||
            !userMessage.content.trim() ||
            !assistantMessage.content.trim()
        ) {
            continue
        }

        history.push(
            {
                role: 'user',
                content: userMessage.content
                    .trim()
                    .slice(0, 2000),
            },
            {
                role: 'assistant',
                content: assistantMessage.content
                    .trim()
                    .slice(0, 2000),
            }
        )

        index++
    }

    return history.slice(-6)
}


// EXTRACT DISPLAYABLE RESPONSE

export function getChatResultText(
    result: ChatResult
): string {

    switch (result.mode) {

        // LANGGRAPH AGENT

        case 'agent':

            return result.data.response ||
                result.data.error ||
                'No response was returned.'


        // RETRIEVAL-AUGMENTED GENERATION

        case 'rag':

            return result.data.answer ||
                result.data.error ||
                'No answer was returned.'


        // SEMANTIC MEMORY SEARCH

        case 'semantic': {

            if (result.data.status === 'failed') {

                return result.data.error ||
                    'Semantic search failed.'
            }

            const memories = result.data.results ?? []

            if (memories.length === 0) {

                return (
                    'I couldn’t find sufficiently relevant ' +
                    'memories. Try rephrasing your search ' +
                    'or indexing additional memories.'
                )
            }

            if (memories.length === 1) {

                return (
                    'Here is the relevant information ' +
                    'from your memories.'
                )
            }

            return (
                `I found ${memories.length} relevant memory ` +
                'chunks. Here are the matching results.'
            )
        }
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

    if (
        tokens == null ||
        !Number.isFinite(tokens) ||
        tokens < 0
    ) {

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