import api from './api'

import type {
    PendingActionResponse,
} from '../types/chat'


export const actionService = {

    async get(
        actionId: string,
        signal?: AbortSignal,
    ): Promise<PendingActionResponse> {

        const response =
            await api.get<PendingActionResponse>(

                `/agent/actions/${encodeURIComponent(actionId)}`,

                { signal }
            )

        return response.data
    },


    async approve(
        actionId: string,
    ): Promise<PendingActionResponse> {

        const response =
            await api.post<PendingActionResponse>(

                `/agent/actions/${encodeURIComponent(actionId)}/approve`,

                undefined,

                {
                    timeout: 120_000,
                }
            )

        return response.data
    },


    async reject(
        actionId: string,
    ): Promise<PendingActionResponse> {

        const response =
            await api.post<PendingActionResponse>(

                `/agent/actions/${encodeURIComponent(actionId)}/reject`
            )

        return response.data
    },
}