import {
    useEffect,
    useRef,
    useState,
} from 'react'

import { chatService } from '../services/chatService'

import { getApiError } from '../services/api'

import {
    DEFAULT_CHAT_SETTINGS,
    buildRAGHistory,
    createConversation,
    createUserMessage,
    createAssistantMessage,
    generateConversationTitle,
    getChatMode,
    getChatResultText,
} from '../lib/chatUtils'

import type {
    ChatMode,
    ChatSettings,
    ChatResult,
    Conversation,
    ConversationMessage,
} from '../types/chat'


export function useConversation() {

    const [conversation, setConversation] =
        useState<Conversation>(
            () => createConversation('agent')
        )

    const [settings, setSettings] =
        useState<ChatSettings>(
            () => ({ ...DEFAULT_CHAT_SETTINGS })
        )

    const [isSending, setIsSending] =
        useState(false)

    const [error, setError] =
        useState<string | null>(null)

    const requestRef =
        useRef<AbortController | null>(null)


    // ABORT CLIENT REQUEST ON UNMOUNT

    useEffect(() => {

        return () => {

            requestRef.current?.abort()

            requestRef.current = null
        }

    }, [])


    // UPDATE ONE MESSAGE

    function updateMessage(
        conversationId: string,
        messageId: string,
        changes: Partial<ConversationMessage>
    ) {

        setConversation((previous) => {

            if (previous.id !== conversationId) {

                return previous
            }

            return {

                ...previous,

                updatedAt: new Date().toISOString(),

                messages: previous.messages.map(
                    (message) => {

                        if (message.id !== messageId) {

                            return message
                        }

                        return {
                            ...message,
                            ...changes,
                        }
                    }
                ),
            }
        })
    }


    // START NEW CONVERSATION

    function newConversation(
        mode: ChatMode = conversation.mode
    ) {

        if (requestRef.current) return

        setConversation(
            createConversation(mode)
        )

        setError(null)
    }


    // SWITCH INTELLIGENCE MODE

    function changeMode(mode: ChatMode) {

        if (
            requestRef.current ||
            mode === conversation.mode
        ) return

        newConversation(mode)
    }


    // UPDATE CHAT SETTINGS

    function updateSettings(
        changes: Partial<ChatSettings>
    ) {

        setSettings((previous) => ({

            ...previous,
            ...changes,
        }))
    }


    // SEND MESSAGE

    async function sendMessage(
        input: string
    ): Promise<boolean> {

        const content = input.trim()

        const mode = conversation.mode

        const configuration = getChatMode(mode)


        // VALIDATION

        if (requestRef.current) {

            return false
        }

        if (!content) {

            setError('Please enter a message.')

            return false
        }

        if (
            content.length >
            configuration.maxLength
        ) {

            setError(
                `Messages in this mode cannot exceed ${configuration.maxLength
                } characters.`
            )

            return false
        }

        if (!settings.allowExternalProcessing) {

            setError(
                'Please allow external AI processing before sending.'
            )

            return false
        }


        // CAPTURE REQUEST CONTEXT

        const conversationId = conversation.id

        const previousMessages =
            conversation.messages

        const requestSettings = { ...settings }

        const controller = new AbortController()

        requestRef.current = controller


        // CREATE MESSAGE PAIR

        const userMessage =
            createUserMessage(content, mode)

        const assistantMessage =
            createAssistantMessage(mode)


        // OPTIMISTIC UI UPDATE

        setConversation((previous) => ({

            ...previous,

            title:
                previous.messages.length === 0
                    ? generateConversationTitle(content)
                    : previous.title,

            messages: [

                ...previous.messages,

                userMessage,

                assistantMessage,
            ],

            updatedAt: new Date().toISOString(),
        }))


        setIsSending(true)

        setError(null)


        try {

            let result: ChatResult


            // MODE 1: LANGGRAPH AGENT

            if (mode === 'agent') {

                const data =
                    await chatService.sendAgentMessage(
                        {
                            message: content,

                            allow_external_processing:
                                requestSettings.allowExternalProcessing,
                        },
                        controller.signal
                    )

                result = {
                    mode: 'agent',
                    data,
                }
            }


            // MODE 2: HYBRID RAG

            else if (mode === 'rag') {

                const data =
                    await chatService.askMemories(
                        {
                            question: content,

                            history:
                                buildRAGHistory(
                                    previousMessages
                                ),

                            top_k:
                                requestSettings.topK,

                            min_similarity:
                                requestSettings.minSimilarity,

                            retrieval_mode:
                                requestSettings.retrievalMode,

                            use_reranking:
                                requestSettings.useReranking,

                            source:
                                requestSettings.source === 'all'
                                    ? null
                                    : requestSettings.source,

                            allow_external_processing:
                                requestSettings.allowExternalProcessing,
                        },
                        controller.signal
                    )

                result = {
                    mode: 'rag',
                    data,
                }
            }


            // MODE 3: SEMANTIC SEARCH

            else {

                const data =
                    await chatService.semanticSearch(
                        {
                            query: content,

                            top_k:
                                requestSettings.topK,

                            min_similarity:
                                requestSettings.minSimilarity,

                            source:
                                requestSettings.source === 'all'
                                    ? null
                                    : requestSettings.source,

                            allow_external_processing:
                                requestSettings.allowExternalProcessing,
                        },
                        controller.signal
                    )

                result = {
                    mode: 'semantic',
                    data,
                }
            }


            // IGNORE CANCELLED OR OBSOLETE REQUEST

            if (
                controller.signal.aborted ||
                requestRef.current !== controller
            ) {

                return false
            }


            // HANDLE APPLICATION-LEVEL FAILURES

            const failed =
                result.data.status === 'failed' ||
                (
                    result.mode === 'agent' &&
                    Boolean(result.data.error)
                )

            const resultText =
                getChatResultText(result)


            // UPDATE ASSISTANT MESSAGE

            updateMessage(
                conversationId,
                assistantMessage.id,
                {
                    content: resultText,

                    status:
                        failed
                            ? 'failed'
                            : 'completed',

                    result,

                    error:
                        failed
                            ? result.data.error ||
                            'The AI request failed.'
                            : undefined,
                }
            )

            return !failed

        } catch (requestError) {

            if (
                controller.signal.aborted ||
                requestRef.current !== controller
            ) {

                return false
            }

            const message =
                getApiError(requestError)

            updateMessage(
                conversationId,
                assistantMessage.id,
                {
                    content: message,
                    status: 'failed',
                    error: message,
                }
            )

            return false

        } finally {

            if (
                requestRef.current === controller
            ) {

                requestRef.current = null

                setIsSending(false)
            }
        }
    }


    // STOP WAITING FOR CURRENT RESPONSE

    function stopResponse() {

        const controller = requestRef.current

        if (!controller) return

        requestRef.current = null

        controller.abort()

        setIsSending(false)

        setConversation((previous) => ({

            ...previous,

            updatedAt: new Date().toISOString(),

            messages: previous.messages.map(
                (message) => {

                    if (
                        message.status !== 'sending'
                    ) {

                        return message
                    }

                    return {

                        ...message,

                        status: 'failed',

                        content:
                            'Stopped waiting for the response.',

                        error:
                            'The server may still be processing this request.',
                    }
                }
            ),
        }))
    }


    // PUBLIC CONTROLLER

    return {

        conversation,

        messages: conversation.messages,

        mode: conversation.mode,

        settings,

        isSending,

        error,

        sendMessage,

        stopResponse,

        newConversation,

        changeMode,

        updateSettings,

        clearError: () => setError(null),
    }
}