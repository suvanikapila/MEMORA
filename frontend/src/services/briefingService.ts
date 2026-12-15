
import api from './api'

import type {
    DailyBriefing,
} from '../types/briefing'

export const briefingService = {
    async getDailyBriefing(
        signal?: AbortSignal
    ): Promise<DailyBriefing> {
        const response = await api.get<DailyBriefing>(
            '/briefing/daily',
            { signal }
        )

        return response.data
    },
}
