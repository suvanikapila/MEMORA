import type {
    ConversationTurnResponse,
} from '../types/conversation'


export type StreamEvent =
    | {
        event: 'processing'

        data: {
            stage: string
            message: string
            elapsed_ms: number
        }
    }
    | {
        event: 'heartbeat'

        data: {
            elapsed_ms: number
        }
    }
    | {
        event: 'preview'

        data: {
            content: string
            sequence: number
            elapsed_ms: number
            provisional: true
        }
    }
    | {
        event: 'final'

        data: {
            turn: ConversationTurnResponse
            elapsed_ms: number
        }
    }
    | {
        event: 'error'

        data: {
            code: string
            status_code: number
            message: string
        }
    }


export class StreamRequestError extends Error {

    readonly code: string
    readonly statusCode: number

    constructor(
        message: string,
        code = 'stream_failed',
        statusCode = 500,
    ) {

        super(message)

        this.name = 'StreamRequestError'
        this.code = code
        this.statusCode = statusCode
    }
}


// PARSE INDIVIDUAL SSE EVENT

export function parseStreamEvent(
    raw: string,
): StreamEvent | null {

    let eventName = ''

    const dataLines: string[] = []

    for (const line of raw.split(/\r?\n/)) {

        if (line.startsWith(':')) {

            continue
        }

        if (line.startsWith('event:')) {

            eventName = line
                .slice(6)
                .trim()

        } else if (line.startsWith('data:')) {

            dataLines.push(
                line.slice(5).replace(/^ /, '')
            )
        }
    }

    if (!eventName || dataLines.length === 0) {

        return null
    }

    if (
        eventName !== 'processing' &&
        eventName !== 'heartbeat' &&
        eventName !== 'preview' &&
        eventName !== 'final' &&
        eventName !== 'error'
    ) {

        return null
    }

    let data: unknown

    try {

        data = JSON.parse(
            dataLines.join('\n')
        )

    } catch {

        throw new StreamRequestError(
            'Invalid response received from MEMORA.',
            'invalid_stream_payload',
        )
    }

    if (
        typeof data !== 'object' ||
        data === null ||
        Array.isArray(data)
    ) {

        throw new StreamRequestError(
            'Invalid streaming event.',
            'invalid_stream_event',
        )
    }

    const payload = data as Record<string, unknown>

    if (
        eventName === 'processing' &&
        (
            typeof payload.stage !== 'string' ||
            typeof payload.message !== 'string' ||
            typeof payload.elapsed_ms !== 'number'
        )
    ) {

        throw new StreamRequestError(
            'Invalid processing event.',
            'invalid_stream_event',
        )
    }

    if (
        eventName === 'heartbeat' &&
        typeof payload.elapsed_ms !== 'number'
    ) {

        throw new StreamRequestError(
            'Invalid heartbeat event.',
            'invalid_stream_event',
        )
    }

    if (
        eventName === 'error' &&
        (
            typeof payload.code !== 'string' ||
            typeof payload.message !== 'string' ||
            typeof payload.status_code !== 'number'
        )
    ) {

        throw new StreamRequestError(
            'Invalid error event.',
            'invalid_stream_event',
        )
    }

    if (
        eventName === 'preview' &&
        (
            typeof payload.content !== 'string' ||
            payload.content.length > 64_000 ||
            typeof payload.sequence !== 'number' ||
            !Number.isSafeInteger(payload.sequence) ||
            payload.sequence < 1 ||
            typeof payload.elapsed_ms !== 'number' ||
            payload.provisional !== true
        )
    ) {

        throw new StreamRequestError(
            'Invalid streaming preview.',
            'invalid_stream_preview',
        )
    }

    if (eventName === 'final') {

        const turn = payload.turn

        if (
            typeof payload.elapsed_ms !== 'number' ||
            typeof turn !== 'object' ||
            turn === null ||
            !('conversation' in turn) ||
            !('user_message' in turn) ||
            !('assistant_message' in turn)
        ) {

            throw new StreamRequestError(
                'Incomplete final conversation response.',
                'invalid_final_response',
            )
        }
    }

    return {
        event: eventName,
        data: payload,
    } as StreamEvent
}


// CONSUME STREAMING RESPONSE

export async function consumeConversationStream(

    response: Response,

    onEvent?: (event: StreamEvent) => void,

    signal?: AbortSignal,

): Promise<ConversationTurnResponse> {

    if (!response.ok) {

        let message =
            `Request failed (${response.status})`

        try {

            const error = await response.json()

            if (typeof error.detail === 'string') {

                message = error.detail
            }

        } catch {

            // Preserve fallback error message.
        }

        throw new StreamRequestError(
            message,
            'http_error',
            response.status,
        )
    }

    const contentType =
        response.headers.get('content-type') || ''

    if (!contentType.includes('text/event-stream')) {

        throw new StreamRequestError(
            'Expected a streaming response.',
            'unexpected_content_type',
        )
    }

    if (!response.body) {

        throw new StreamRequestError(
            'Streaming response is unavailable.',
            'missing_response_body',
        )
    }

    const reader = response.body.getReader()

    const decoder = new TextDecoder('utf-8')

    let buffer = ''

    function handleAbort() {

        void reader.cancel().catch(() => { })
    }

    function ensureNotAborted() {

        if (signal?.aborted) {

            throw new DOMException(
                'Stream disconnected',
                'AbortError',
            )
        }
    }

    signal?.addEventListener(
        'abort',
        handleAbort,
        { once: true },
    )

    try {

        while (true) {

            ensureNotAborted()

            const {
                value,
                done,
            } = await reader.read()

            ensureNotAborted()

            if (value) {

                buffer += decoder.decode(
                    value,
                    { stream: true },
                )
            }

            if (done) {

                buffer += decoder.decode()
            }

            // Network chunks may contain incomplete
            // events or multiple events together.

            let boundary =
                /\r?\n\r?\n/.exec(buffer)

            while (boundary) {

                const rawEvent = buffer.slice(
                    0,
                    boundary.index,
                )

                buffer = buffer.slice(
                    boundary.index +
                    boundary[0].length,
                )

                const event =
                    parseStreamEvent(rawEvent)

                if (event) {

                    onEvent?.(event)

                    if (event.event === 'error') {

                        throw new StreamRequestError(
                            event.data.message,
                            event.data.code,
                            event.data.status_code,
                        )
                    }

                    if (event.event === 'final') {

                        return event.data.turn
                    }
                }

                boundary =
                    /\r?\n\r?\n/.exec(buffer)
            }

            if (done) {

                break
            }
        }

        // A closed connection does not necessarily
        // mean server-side processing has failed.

        throw new StreamRequestError(
            'Connection closed before the final response. Refresh the conversation to check its status.',
            'stream_interrupted',
            503,
        )

    } finally {

        signal?.removeEventListener(
            'abort',
            handleAbort,
        )

        try {

            await reader.cancel()

        } catch {

            // Stream may already be closed.
        }

        reader.releaseLock()
    }
}