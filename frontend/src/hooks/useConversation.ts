import {
    useEffect,
    useRef,
    useState,
} from 'react'

import { useSearchParams } from 'react-router-dom'

import { useAuth } from '../context/AuthContext'

import { conversationService } from '../services/conversationService'

import { getApiError } from '../services/api'

import type {
    StreamEvent,
} from '../lib/streamUtils'

import {
    getAIConsent,
    saveAIConsent,
} from '../lib/aiConsent'

import {
    DEFAULT_CHAT_SETTINGS,
    createConversation,
    createUserMessage,
    createAssistantMessage,
    getChatMode,
} from '../lib/chatUtils'

import {
    savePendingRequest,
    getPendingRequest,
    clearPendingRequest,
} from '../lib/pendingConversationRequest'

import {
    mapServerConversation,
    mapServerMessage,
} from '../types/conversation'

import type {
    PendingConversationRequest,
    ConversationTurnResponse,
} from '../types/conversation'

import type {
    ChatMode,
    ChatSettings,
    Conversation,
} from '../types/chat'


export function useConversation() {

    const { user } = useAuth()

    const userId = user?.user_id

    const [searchParams, setSearchParams] =
        useSearchParams()

    const selectedId =
        searchParams.get('conversation')


    // ==========================================
    // CONVERSATION STATE
    // ==========================================

    const [conversation, setConversation] =
        useState<Conversation>(
            () => createConversation('agent'),
        )

    const [persistedId, setPersistedId] =
        useState<string | null>(null)

    const activeIdRef =
        useRef<string | null>(null)


    // ==========================================
    // SETTINGS AND CONSENT
    // ==========================================

    const [settings, setSettings] =
        useState<ChatSettings>(() => ({
            ...DEFAULT_CHAT_SETTINGS,
            allowExternalProcessing:
                getAIConsent(userId),
        }))

    const [consentOwner, setConsentOwner] =
        useState(userId)


    // ==========================================
    // REQUEST STATE
    // ==========================================

    const [isSending, setIsSending] =
        useState(false)

    const [streamPreview, setStreamPreview] =
        useState<{
            ownerId: number | undefined
            conversationId: string
            requestId: string
            content: string
            sequence: number
        } | null>(null)

    const [isLoading, setIsLoading] =
        useState(Boolean(selectedId))

    const [needsRefresh, setNeedsRefresh] =
        useState(false)

    const [error, setError] =
        useState<string | null>(null)

    const [pendingRequest, setPendingRequest] =
        useState<PendingConversationRequest | null>(
            null,
        )

    const pendingRef =
        useRef<PendingConversationRequest | null>(
            null,
        )

    const requestRef =
        useRef<AbortController | null>(null)

    const loadRef =
        useRef<AbortController | null>(null)


    const effectiveSettings: ChatSettings = {

        ...settings,

        allowExternalProcessing:
            userId != null &&
            consentOwner === userId &&
            settings.allowExternalProcessing,
    }


    const isServerProcessing =
        !isSending &&
        conversation.messages.some(
            message => message.status === 'sending',
        )


    const hasPendingRequest =
        pendingRequest !== null &&
        pendingRequest.conversationId === persistedId


    const canRetry =
        hasPendingRequest &&
        !isSending &&
        !isLoading &&
        !isServerProcessing &&
        effectiveSettings.allowExternalProcessing


    // ==========================================
    // PENDING REQUEST MANAGEMENT
    // ==========================================

    function updatePending(
        request: PendingConversationRequest | null,
    ) {

        pendingRef.current = request

        setPendingRequest(request)
    }


    // HANDLE LIVE STREAM EVENTS

    function handleStreamEvent(

        event: StreamEvent,

        controller: AbortController,

        conversationId: string,

        requestId: string,

    ) {

        if (
            controller.signal.aborted ||
            requestRef.current !== controller ||
            activeIdRef.current !== conversationId
        ) return

        if (event.event === 'preview') {

            setStreamPreview(previous => {

                if (
                    previous?.requestId === requestId &&
                    event.data.sequence <= previous.sequence
                ) {

                    return previous
                }

                return {

                    ownerId: userId,

                    conversationId,

                    requestId,

                    content: event.data.content,

                    sequence: event.data.sequence,
                }
            })
        }
    }


    function rememberPending(
        request: PendingConversationRequest,
    ) {

        updatePending(request)

        if (userId != null) {

            savePendingRequest(
                userId,
                request,
            )
        }
    }


    function restorePending(
        conversationId: string,
    ) {

        if (userId == null) {

            updatePending(null)
            return
        }

        updatePending(
            getPendingRequest(
                userId,
                conversationId,
            ),
        )
    }


    function forgetPending(
        request: PendingConversationRequest,
    ) {

        if (userId != null) {

            clearPendingRequest(
                userId,
                request.conversationId,
                request.payload.request_id,
            )
        }

        if (
            pendingRef.current?.payload.request_id ===
            request.payload.request_id
        ) {

            updatePending(null)
        }
    }


    // ==========================================
    // URL MANAGEMENT
    // ==========================================

    function updateConversationUrl(
        id: string | null,
    ) {

        setSearchParams(previous => {

            const next =
                new URLSearchParams(previous)

            if (id) {

                next.set('conversation', id)
                next.delete('q')

            } else {

                next.delete('conversation')
                next.delete('q')
            }

            return next

        }, {
            replace: true,
        })
    }


    // ==========================================
    // ACCOUNT-SPECIFIC CONSENT
    // ==========================================

    useEffect(() => {

        setSettings({
            ...DEFAULT_CHAT_SETTINGS,
            allowExternalProcessing:
                getAIConsent(userId),
        })

        setConsentOwner(userId)

    }, [userId])


    // ==========================================
    // CLEANUP ON UNMOUNT
    // ==========================================

    useEffect(() => {

        return () => {

            requestRef.current?.abort()
            loadRef.current?.abort()

            requestRef.current = null
            loadRef.current = null
        }

    }, [])


    // ==========================================
    // RESTORE CONVERSATION
    // ==========================================

    useEffect(() => {

        if (userId == null) return

        if (selectedId === activeIdRef.current) {

            setIsLoading(false)
            return
        }

        requestRef.current?.abort()
        requestRef.current = null

        loadRef.current?.abort()
        loadRef.current = null

        activeIdRef.current = null

        setIsSending(false)
        setNeedsRefresh(false)
        setError(null)

        updatePending(null)

        if (!selectedId) {

            setPersistedId(null)

            setConversation(
                createConversation('agent'),
            )

            setIsLoading(false)
            return
        }

        const controller =
            new AbortController()

        loadRef.current = controller

        setIsLoading(true)
        setPersistedId(null)

        setConversation(
            createConversation('agent'),
        )

        async function restore() {

            try {

                const data =
                    await conversationService.get(
                        selectedId!,
                        controller.signal,
                    )

                if (
                    controller.signal.aborted ||
                    loadRef.current !== controller
                ) return

                activeIdRef.current =
                    data.conversation_id

                setPersistedId(
                    data.conversation_id,
                )

                setConversation(
                    mapServerConversation(
                        data,
                        data.messages,
                    ),
                )

                restorePending(
                    data.conversation_id,
                )

            } catch (requestError) {

                if (
                    controller.signal.aborted ||
                    loadRef.current !== controller
                ) return

                setError(
                    getApiError(requestError),
                )

                setNeedsRefresh(true)

            } finally {

                if (
                    loadRef.current === controller
                ) {

                    loadRef.current = null

                    setIsLoading(false)
                }
            }
        }

        void restore()

        return () => {

            controller.abort()

            if (
                loadRef.current === controller
            ) {

                loadRef.current = null
            }
        }

    }, [selectedId, userId])


    // ==========================================
    // REFRESH SERVER STATE
    // ==========================================

    async function refreshConversation() {

        const id =
            activeIdRef.current || selectedId

        if (
            !id ||
            requestRef.current ||
            loadRef.current
        ) return

        const controller =
            new AbortController()

        loadRef.current = controller

        setIsLoading(true)
        setError(null)

        try {

            const data =
                await conversationService.get(
                    id,
                    controller.signal,
                )

            if (
                controller.signal.aborted ||
                loadRef.current !== controller
            ) return

            activeIdRef.current =
                data.conversation_id

            setPersistedId(
                data.conversation_id,
            )

            setConversation(
                mapServerConversation(
                    data,
                    data.messages,
                ),
            )

            if (
                pendingRef.current?.conversationId !== id
            ) {

                restorePending(id)
            }

            setNeedsRefresh(false)

        } catch (requestError) {

            if (
                controller.signal.aborted ||
                loadRef.current !== controller
            ) return

            setError(
                getApiError(requestError),
            )

            setNeedsRefresh(true)

        } finally {

            if (
                loadRef.current === controller
            ) {

                loadRef.current = null

                setIsLoading(false)
            }
        }
    }


    // ==========================================
    // NEW CONVERSATION
    // ==========================================

    function newConversation(
        mode: ChatMode = conversation.mode,
    ) {

        if (requestRef.current) return

        loadRef.current?.abort()
        loadRef.current = null

        activeIdRef.current = null

        updatePending(null)

        setPersistedId(null)

        setConversation(
            createConversation(mode),
        )

        setIsLoading(false)
        setNeedsRefresh(false)
        setError(null)

        updateConversationUrl(null)
    }


    // ==========================================
    // CHANGE MODE
    // ==========================================

    function changeMode(mode: ChatMode) {

        if (
            requestRef.current ||
            mode === conversation.mode
        ) return

        newConversation(mode)
    }


    // ==========================================
    // UPDATE SETTINGS
    // ==========================================

    function updateSettings(
        changes: Partial<ChatSettings>,
    ) {

        if (
            userId == null ||
            requestRef.current
        ) return

        if (
            typeof changes.allowExternalProcessing
            === 'boolean'
        ) {

            saveAIConsent(
                userId,
                changes.allowExternalProcessing,
            )

            setConsentOwner(userId)

            if (changes.allowExternalProcessing) {

                setError(null)
            }
        }

        setSettings(previous => ({
            ...previous,
            ...changes,
        }))
    }


    // ==========================================
    // MERGE AUTHORITATIVE RESPONSE
    // ==========================================

    function mergeTurn(
        base: Conversation,
        turn: ConversationTurnResponse,
    ): Conversation {

        const mode = turn.conversation.mode

        const userMessage = mapServerMessage(
            turn.user_message,
            mode,
        )

        const assistantMessage = mapServerMessage(
            turn.assistant_message,
            mode,
        )

        const messages = [...base.messages]

        for (
            const message of [
                userMessage,
                assistantMessage,
            ]
        ) {

            const index = messages.findIndex(
                existing => existing.id === message.id,
            )

            if (index >= 0) {

                messages[index] = message

            } else {

                messages.push(message)
            }
        }

        return {
            ...mapServerConversation(
                turn.conversation,
            ),
            messages,
        }
    }


    // ==========================================
    // SEND NEW LOGICAL REQUEST
    // ==========================================

    async function sendMessage(
        input: string,
    ): Promise<boolean> {

        const content = input.trim()

        const mode = conversation.mode

        const configuration = getChatMode(mode)

        if (
            requestRef.current ||
            loadRef.current ||
            isLoading ||
            isServerProcessing ||
            needsRefresh ||
            pendingRef.current
        ) return false

        if (userId == null) {

            setError(
                'Please sign in before using MEMORA.',
            )

            return false
        }

        if (!content) {

            setError(
                'Please enter a message.',
            )

            return false
        }

        if (
            content.length >
            configuration.maxLength
        ) {

            setError(
                `Messages in this mode cannot exceed ${configuration.maxLength} characters.`,
            )

            return false
        }

        if (
            !effectiveSettings.allowExternalProcessing
        ) {

            setError(
                'Please allow external AI processing before sending.',
            )

            return false
        }


        // CAPTURE IMMUTABLE REQUEST PAYLOAD

        const payload = {

            request_id: crypto.randomUUID(),

            message: content,

            allow_external_processing: true,

            top_k:
                effectiveSettings.topK,

            min_similarity:
                effectiveSettings.minSimilarity,

            retrieval_mode:
                effectiveSettings.retrievalMode,

            use_reranking:
                effectiveSettings.useReranking,

            source:
                effectiveSettings.source === 'all'
                    ? null
                    : effectiveSettings.source,
        }


        const controller =
            new AbortController()

        requestRef.current = controller

        setStreamPreview(null)

        const previousConversation =
            conversation

        let serverConversation =
            previousConversation

        let serverId =
            activeIdRef.current

        const userMessage =
            createUserMessage(content, mode)

        const assistantMessage =
            createAssistantMessage(mode)


        function isCurrentRequest() {

            return (
                !controller.signal.aborted &&
                requestRef.current === controller
            )
        }


        // OPTIMISTIC MESSAGE PAIR

        setConversation(previous => ({
            ...previous,
            messages: [
                ...previous.messages,
                userMessage,
                assistantMessage,
            ],
        }))

        setIsSending(true)
        setError(null)


        try {

            // CREATE CONVERSATION IF NECESSARY

            if (!serverId) {

                const created =
                    await conversationService.create(
                        { mode },
                        controller.signal,
                    )

                if (!isCurrentRequest()) {

                    return false
                }

                serverId =
                    created.conversation_id

                activeIdRef.current =
                    serverId

                setPersistedId(serverId)

                serverConversation =
                    mapServerConversation(created)

                setConversation({
                    ...serverConversation,
                    messages: [
                        userMessage,
                        assistantMessage,
                    ],
                })

                updateConversationUrl(serverId)
            }


            // SAVE REQUEST BEFORE NETWORK SUBMISSION

            const pending: PendingConversationRequest = {

                conversationId: serverId,

                payload,

                createdAt:
                    new Date().toISOString(),
            }

            rememberPending(pending)


            // SUBMIT WITH IDEMPOTENCY IDENTIFIER

            const turn =
                await conversationService.sendMessage(

                    serverId,

                    pending.payload,

                    controller.signal,

                    event => handleStreamEvent(

                        event,

                        controller,

                        pending.conversationId,

                        pending.payload.request_id,
                    ),
                )

            if (!isCurrentRequest()) {

                return false
            }


            // TERMINAL RESPONSE CONFIRMED

            forgetPending(pending)

            setConversation(
                mergeTurn(
                    serverConversation,
                    turn,
                ),
            )

            setNeedsRefresh(false)

            return (
                turn.assistant_message.status
                === 'completed'
            )

        } catch (requestError) {

            if (!isCurrentRequest()) {

                return false
            }

            setError(
                getApiError(requestError),
            )

            if (serverId) {

                setNeedsRefresh(true)

                try {

                    const data =
                        await conversationService.get(
                            serverId,
                            controller.signal,
                        )

                    if (!isCurrentRequest()) {

                        return false
                    }

                    setConversation(
                        mapServerConversation(
                            data,
                            data.messages,
                        ),
                    )

                    setNeedsRefresh(false)

                } catch {

                    if (!isCurrentRequest()) {

                        return false
                    }

                    setConversation(
                        serverConversation,
                    )
                }

            } else {

                setConversation(
                    previousConversation,
                )
            }

            // Keep the original request identity.
            // Do not automatically submit again.

            return false

        } finally {

            if (
                requestRef.current === controller
            ) {

                requestRef.current = null

                setStreamPreview(null)

                setIsSending(false)
            }
        }
    }


    // ==========================================
    // RETRY ORIGINAL LOGICAL REQUEST
    // ==========================================

    async function retryPendingRequest():
        Promise<boolean> {

        const pending =
            pendingRef.current

        if (
            !pending ||
            userId == null ||
            pending.conversationId !==
            activeIdRef.current ||
            requestRef.current ||
            loadRef.current ||
            isLoading ||
            isServerProcessing
        ) return false

        if (
            !effectiveSettings.allowExternalProcessing
        ) {

            setError(
                'External AI processing consent is required before retrying.',
            )

            return false
        }

        const controller =
            new AbortController()

        requestRef.current = controller

        setStreamPreview(null)

        setIsSending(true)
        setError(null)


        function isCurrentRequest() {

            return (
                !controller.signal.aborted &&
                requestRef.current === controller
            )
        }


        try {

            // IMPORTANT:
            // Reuse the complete original payload.
            // Never generate a new UUID here.

            const turn =
                await conversationService.sendMessage(

                    pending.conversationId,

                    pending.payload,

                    controller.signal,

                    event => handleStreamEvent(

                        event,

                        controller,

                        pending.conversationId,

                        pending.payload.request_id,
                    ),
                )

            if (!isCurrentRequest()) {

                return false
            }


            // Backend confirmed a terminal result.

            forgetPending(pending)


            // Reload authoritative conversation history
            // to avoid duplicate or out-of-order messages.

            try {

                const data =
                    await conversationService.get(
                        pending.conversationId,
                        controller.signal,
                    )

                if (!isCurrentRequest()) {

                    return false
                }

                setConversation(
                    mapServerConversation(
                        data,
                        data.messages,
                    ),
                )

                setNeedsRefresh(false)

            } catch {

                if (!isCurrentRequest()) {

                    return false
                }

                setConversation(previous =>
                    mergeTurn(previous, turn),
                )

                setNeedsRefresh(true)

                setError(
                    'The request was resolved. Refresh to synchronize the complete conversation.',
                )
            }

            return (
                turn.assistant_message.status
                === 'completed'
            )

        } catch (requestError) {

            if (!isCurrentRequest()) {

                return false
            }

            setError(
                getApiError(requestError),
            )

            setNeedsRefresh(true)

            try {

                const data =
                    await conversationService.get(
                        pending.conversationId,
                        controller.signal,
                    )

                if (!isCurrentRequest()) {

                    return false
                }

                setConversation(
                    mapServerConversation(
                        data,
                        data.messages,
                    ),
                )

                setNeedsRefresh(false)

            } catch {

                // Retain the original pending request.
            }

            return false

        } finally {

            if (
                requestRef.current === controller
            ) {

                requestRef.current = null

                setStreamPreview(null)

                setIsSending(false)
            }
        }
    }


    // ==========================================
    // DISCARD LOCAL RETRY RECORD
    // ==========================================

    function discardPendingRequest() {

        const pending =
            pendingRef.current

        if (
            !pending ||
            requestRef.current ||
            loadRef.current
        ) return

        const confirmed = window.confirm(
            'Discard the saved retry request? This does not cancel server processing or remove any pending actions. Check your conversation and actions before submitting the same request again.',
        )

        if (!confirmed) return

        forgetPending(pending)

        setNeedsRefresh(true)

        setError(
            'Retry record discarded. Refresh the conversation before continuing.',
        )
    }


    // ==========================================
    // STOP WAITING
    // ==========================================

    function stopResponse() {

        const controller =
            requestRef.current

        if (!controller) return

        requestRef.current = null

        controller.abort()

        setIsSending(false)

        setNeedsRefresh(
            Boolean(activeIdRef.current),
        )

        setError(
            activeIdRef.current
                ? 'Stopped waiting. The server may still be processing. Refresh the conversation or safely retry the original request.'
                : 'Stopped waiting. A conversation may have been created on the server.',
        )

        setConversation(previous => ({
            ...previous,

            messages: previous.messages.map(
                message => {

                    if (
                        message.status !== 'sending'
                    ) return message

                    return {
                        ...message,
                        status: 'failed',

                        content:
                            'Stopped waiting for the response.',

                        error:
                            'Server completion has not been confirmed.',
                    }
                },
            ),
        }))

        // Do not discard the pending request.
        // Stopping the client is not server cancellation.
    }


    // ==========================================
    // UI-ONLY STREAMING MESSAGE PROJECTION

    let renderedMessages = conversation.messages

    if (
        isSending &&
        streamPreview &&
        streamPreview.ownerId === userId &&
        streamPreview.conversationId === persistedId &&
        streamPreview.requestId ===
            pendingRef.current?.payload.request_id
    ) {

        const sendingMessage =
            conversation.messages.find(

                message =>
                    message.role === 'assistant' &&
                    message.status === 'sending',
            )

        if (sendingMessage) {

            renderedMessages =
                conversation.messages.map(message =>

                    message.id === sendingMessage.id

                        ? {
                            ...message,

                            streamPreview:
                                streamPreview.content,
                        }

                        : message,
                )

        } else {

            // Retrying a request may not have an
            // optimistic assistant placeholder.

            renderedMessages = [

                ...conversation.messages,

                {
                    id: `preview-${streamPreview.requestId}`,

                    role: 'assistant',

                    content: '',

                    mode: conversation.mode,

                    status: 'sending',

                    createdAt:
                        pendingRef.current?.createdAt ||
                        conversation.updatedAt,

                    streamPreview:
                        streamPreview.content,
                },
            ]
        }
    }


    // PUBLIC CONTROLLER
    // ==========================================

    return {

        conversation,

        messages: renderedMessages,

        mode: conversation.mode,

        persistedId,

        settings: effectiveSettings,

        isSending,

        isLoading,

        isServerProcessing,

        needsRefresh,

        error,

        pendingRequest,

        hasPendingRequest,

        canRetry,

        sendMessage,

        retryPendingRequest,

        discardPendingRequest,

        stopResponse,

        refreshConversation,

        newConversation,

        changeMode,

        updateSettings,

        clearError: () => setError(null),
    }
}