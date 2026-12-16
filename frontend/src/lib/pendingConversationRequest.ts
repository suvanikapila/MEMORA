import type {
    PendingConversationRequest,
} from '../types/conversation'


type UserId = number | string


const PREFIX = 'memora-pending-request'


function getStorageKey(
    userId: UserId,
    conversationId: string,
): string {

    return `${PREFIX}:${userId}:${conversationId}`
}


export function savePendingRequest(
    userId: UserId,
    request: PendingConversationRequest,
): boolean {

    try {

        sessionStorage.setItem(

            getStorageKey(
                userId,
                request.conversationId,
            ),

            JSON.stringify(request),
        )

        return true

    } catch {

        return false
    }
}


export function getPendingRequest(
    userId: UserId,
    conversationId: string,
): PendingConversationRequest | null {

    try {

        const raw = sessionStorage.getItem(
            getStorageKey(userId, conversationId),
        )

        if (!raw) return null

        const request = JSON.parse(
            raw,
        ) as PendingConversationRequest

        if (
            request.conversationId !== conversationId ||
            typeof request.payload?.request_id !== 'string' ||
            typeof request.payload?.message !== 'string' ||
            !request.payload.message.trim() ||
            request.payload.allow_external_processing !== true ||
            typeof request.createdAt !== 'string'
        ) {

            clearPendingRequest(
                userId,
                conversationId,
            )

            return null
        }

        return request

    } catch {

        return null
    }
}


export function clearPendingRequest(
    userId: UserId,
    conversationId: string,
    requestId?: string,
): void {

    try {

        const key = getStorageKey(
            userId,
            conversationId,
        )

        if (requestId) {

            const raw = sessionStorage.getItem(key)

            if (!raw) return

            const current = JSON.parse(raw)

            if (
                current.payload?.request_id !== requestId
            ) return
        }

        sessionStorage.removeItem(key)

    } catch {

        // Browser storage may be unavailable.
    }
}