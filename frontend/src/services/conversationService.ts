import api, {
    getAccessToken,
    expireSession,
} from './api'

import {
    consumeConversationStream,
    StreamRequestError,
} from '../lib/streamUtils'

import type {
    StreamEvent,
} from '../lib/streamUtils'

import type {
    ConversationCreateRequest,
    ConversationUpdateRequest,
    ConversationMessageRequest,
    ServerConversation,
    ConversationDetailResponse,
    ConversationListResponse,
    ConversationTurnResponse,
} from '../types/conversation'


const STREAM_TIMEOUT_MS = 180_000


// ==========================================
// BUILD STREAMING URL
// ==========================================

function buildStreamUrl(
    conversationId: string,
): string {

    const baseUrl = (
        api.defaults.baseURL || '/api'
    ).replace(/\/+$/, '')

    return (
        `${baseUrl}/conversations/` +
        `${encodeURIComponent(conversationId)}` +
        '/messages/stream'
    )
}


// ==========================================
// CONVERSATION SERVICE
// ==========================================

export const conversationService = {


    // CREATE CONVERSATION

    async create(
        data: ConversationCreateRequest,
        signal?: AbortSignal,
    ): Promise<ServerConversation> {

        const response =
            await api.post<ServerConversation>(

                '/conversations',

                data,

                { signal },
            )

        return response.data
    },


    // LIST CONVERSATIONS

    async list(
        limit = 50,
        offset = 0,
        signal?: AbortSignal,
    ): Promise<ConversationListResponse> {

        const response =
            await api.get<ConversationListResponse>(

                '/conversations',

                {
                    params: {
                        limit,
                        offset,
                    },

                    signal,
                },
            )

        return response.data
    },


    // GET CONVERSATION WITH MESSAGES

    async get(
        conversationId: string,
        signal?: AbortSignal,
    ): Promise<ConversationDetailResponse> {

        const response =
            await api.get<ConversationDetailResponse>(

                `/conversations/${conversationId}`,

                { signal },
            )

        return response.data
    },


    // RENAME CONVERSATION

    async rename(
        conversationId: string,
        data: ConversationUpdateRequest,
    ): Promise<ServerConversation> {

        const response =
            await api.patch<ServerConversation>(

                `/conversations/${conversationId}`,

                data,
            )

        return response.data
    },


    // DELETE CONVERSATION

    async remove(
        conversationId: string,
    ): Promise<void> {

        await api.delete(
            `/conversations/${conversationId}`
        )
    },


    // ==========================================
    // SEND PERSISTENT STREAMING MESSAGE
    // ==========================================

    async sendMessage(

        conversationId: string,

        data: ConversationMessageRequest,

        signal?: AbortSignal,

        onEvent?: (event: StreamEvent) => void,

    ): Promise<ConversationTurnResponse> {


        // VALIDATE AUTHENTICATION

        const token = getAccessToken()

        if (!token) {

            throw new StreamRequestError(

                'Please sign in before using MEMORA.',

                'authentication_required',

                401,
            )
        }


        // VALIDATE EXTERNAL AI CONSENT

        if (!data.allow_external_processing) {

            throw new StreamRequestError(

                'Please allow external AI processing before sending.',

                'consent_required',

                403,
            )
        }


        // PRESERVE IDEMPOTENCY

        if (!data.request_id) {

            throw new StreamRequestError(

                'A request identifier is required.',

                'request_id_required',

                422,
            )
        }


        // CANCELLATION AND TIMEOUT

        const controller =
            new AbortController()

        let timedOut = false

        function abortRequest() {

            controller.abort()
        }

        if (signal?.aborted) {

            throw new DOMException(
                'Request cancelled',
                'AbortError',
            )
        }

        signal?.addEventListener(
            'abort',
            abortRequest,
            { once: true },
        )

        const timeout = window.setTimeout(() => {

            timedOut = true

            controller.abort()

        }, STREAM_TIMEOUT_MS)


        try {


            // AUTHENTICATED SSE REQUEST

            const response = await fetch(

                buildStreamUrl(conversationId),

                {
                    method: 'POST',

                    headers: {

                        Authorization:
                            `Bearer ${token}`,

                        'Content-Type':
                            'application/json',

                        Accept:
                            'text/event-stream',
                    },

                    body: JSON.stringify(data),

                    signal: controller.signal,

                    cache: 'no-store',

                    redirect: 'error',
                },
            )


            // HANDLE EXPIRED AUTHENTICATION

            if (response.status === 401) {

                expireSession(token)

                throw new StreamRequestError(

                    'Your session has expired. Please sign in again.',

                    'session_expired',

                    401,
                )
            }


            // CONSUME SERVER EVENTS

            const turn =
                await consumeConversationStream(

                    response,

                    onEvent,

                    controller.signal,
                )


            // ONLY RETURN THE AUTHORITATIVE
            // FINAL CONVERSATION TURN

            return turn


        } catch (error) {


            // USER-INITIATED DISCONNECTION

            if (signal?.aborted) {

                throw new DOMException(
                    'Request cancelled',
                    'AbortError',
                )
            }


            // REQUEST TIMEOUT

            if (timedOut) {

                throw new StreamRequestError(

                    'The connection timed out. The server may still be processing. Refresh the conversation before retrying.',

                    'stream_timeout',

                    504,
                )
            }


            // STRUCTURED STREAMING ERRORS

            if (error instanceof StreamRequestError) {

                if (error.statusCode === 401) {

                    expireSession(token)
                }

                throw error
            }


            // NATIVE NETWORK ERRORS

            throw new StreamRequestError(

                'The connection to MEMORA was interrupted. Refresh the conversation or retry the original request.',

                'stream_connection_failed',

                503,
            )


        } finally {

            window.clearTimeout(timeout)

            signal?.removeEventListener(
                'abort',
                abortRequest,
            )
        }
    },
}