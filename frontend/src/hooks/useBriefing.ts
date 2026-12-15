
import { useQuery } from '@tanstack/react-query'

import { useAuth } from '../context/AuthContext'
import { briefingService } from '../services/briefingService'

export function useBriefing() {
    const { user, isAuthenticated } = useAuth()

    return useQuery({
        queryKey: [
            'daily-briefing',
            user?.user_id,
        ],

        queryFn: ({ signal }) =>
            briefingService.getDailyBriefing(signal),

        enabled: isAuthenticated && Boolean(user),

        staleTime: 60_000,

        refetchInterval: 60_000,

        refetchOnWindowFocus: true,
    })
}
