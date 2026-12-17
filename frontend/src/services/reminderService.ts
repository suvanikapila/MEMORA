import api from './api'

import type {
    ReminderCreate,
    ReminderResponse,
    ReminderListResponse,
    ReminderFilter,
    ReminderDecision,
} from '../types/reminder'


function reminderUrl(id: string): string {

    return `/reminders/${encodeURIComponent(id)}`
}


export const reminderService = {

    async list(
        status: ReminderFilter = 'all',
        signal?: AbortSignal,
    ): Promise<ReminderListResponse> {

        const response =
            await api.get<ReminderListResponse>(

                '/reminders',

                {
                    params: {

                        limit: 100,

                        ...(status !== 'all'
                            ? { status }
                            : {}),
                    },

                    signal,
                }
            )

        return response.data
    },


    async get(
        id: string,
    ): Promise<ReminderResponse> {

        const response =
            await api.get<ReminderResponse>(
                reminderUrl(id)
            )

        return response.data
    },


    async create(
        data: ReminderCreate,
    ): Promise<ReminderResponse> {

        const response =
            await api.post<ReminderResponse>(
                '/reminders',
                data
            )

        return response.data
    },


    async update(
        id: string,
        data: ReminderCreate,
    ): Promise<ReminderResponse> {

        const response =
            await api.put<ReminderResponse>(
                reminderUrl(id),
                data
            )

        return response.data
    },


    async decide(
        id: string,
        decision: ReminderDecision,
    ): Promise<ReminderResponse> {

        const response =
            await api.post<ReminderResponse>(
                `${reminderUrl(id)}/${decision}`
            )

        return response.data
    },


    // Used in Module 7C notification delivery.

    async getDue(
        signal?: AbortSignal,
    ): Promise<ReminderListResponse> {

        const response =
            await api.get<ReminderListResponse>(

                '/reminders/due',

                {
                    params: { limit: 50 },
                    signal,
                }
            )

        return response.data
    },


    async markDelivered(
        id: string,
    ): Promise<ReminderResponse> {

        const response =
            await api.post<ReminderResponse>(
                `${reminderUrl(id)}/delivered`
            )

        return response.data
    },
}