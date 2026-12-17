import api from './api'

import {
    ProductivityOperationError,
} from './productivityService'

import type {
    GoogleActionResponse,
} from '../types/productivity'

import type {
    CalendarRangeResponse,
    CalendarEventCreate,
    CalendarEventUpdate,
} from '../types/calendar'


const BASE = '/integrations/google/calendar'


function validateAction(
    result: GoogleActionResponse,
): GoogleActionResponse {

    if (result.status !== 'success') {

        throw new ProductivityOperationError(

            result.message ||
            'Calendar operation failed.'
        )
    }

    return result
}


export const calendarService = {

    async list(
        startDate: string,
        endDate: string,
        signal?: AbortSignal,
    ): Promise<CalendarRangeResponse> {

        const response =
            await api.get<CalendarRangeResponse>(

                `${BASE}/range`,

                {
                    params: {

                        start_date: startDate,

                        end_date: endDate,

                        limit: 500,
                    },

                    signal,
                }
            )

        return response.data
    },


    async create(
        data: CalendarEventCreate,
    ): Promise<GoogleActionResponse> {

        const response =
            await api.post<GoogleActionResponse>(

                `${BASE}/events`,

                data
            )

        return validateAction(response.data)
    },


    async update(
        eventId: string,
        data: CalendarEventUpdate,
    ): Promise<GoogleActionResponse> {

        const response =
            await api.patch<GoogleActionResponse>(

                `${BASE}/events/${encodeURIComponent(eventId)}`,

                data
            )

        return validateAction(response.data)
    },


    async remove(
        eventId: string,
    ): Promise<GoogleActionResponse> {

        const response =
            await api.delete<GoogleActionResponse>(

                `${BASE}/events/${encodeURIComponent(eventId)}`
            )

        return validateAction(response.data)
    },
}