import {
    useQuery,
    useMutation,
    useQueryClient,
} from '@tanstack/react-query'

import { toast } from 'sonner'

import { useAuth } from '../context/AuthContext'
import { intelligenceService } from '../services/intelligenceService'
import { getApiError } from '../services/api'

import type {
    MemoryIndexRequest,
} from '../types/intelligence'


export const intelligenceKeys = {

    index: (
        userId: number | undefined,
        noteId: number
    ) => [
        'semantic-index',
        userId,
        noteId,
    ] as const,
}


// GET INDEX STATUS

export function useIndexStatus(
    noteId: number
) {

    const { user, isAuthenticated } = useAuth()

    return useQuery({

        queryKey: intelligenceKeys.index(
            user?.user_id,
            noteId
        ),

        queryFn: ({ signal }) =>
            intelligenceService.getIndexStatus(
                noteId,
                signal
            ),

        enabled:
            isAuthenticated &&
            Boolean(user) &&
            Number.isSafeInteger(noteId) &&
            noteId > 0,

        staleTime: 10_000,

        refetchInterval: 15_000,

        refetchOnWindowFocus: true,
    })
}


// GENERATE EMBEDDINGS

export function useIndexMemory(
    noteId: number
) {

    const queryClient = useQueryClient()
    const { user } = useAuth()

    return useMutation({

        mutationFn: (data: MemoryIndexRequest) =>
            intelligenceService.indexMemory(
                noteId,
                data
            ),

        onSuccess: async (result) => {

            await queryClient.invalidateQueries({
                queryKey: intelligenceKeys.index(
                    user?.user_id,
                    noteId
                ),
            })

            if (result.status === 'embedded') {

                toast.success('Memory indexed', {
                    description:
                        `${result.chunk_count} searchable chunks generated.`,
                })

            } else if (
                result.status === 'already_embedded'
            ) {

                toast.info('Memory is already indexed')

            } else {

                toast.error(
                    result.error ||
                    'Unable to index memory'
                )
            }
        },

        onError: (error) => {
            toast.error(getApiError(error))
        },
    })
}


// REMOVE EMBEDDINGS

export function useRemoveIndex(
    noteId: number
) {

    const queryClient = useQueryClient()
    const { user } = useAuth()

    return useMutation({

        mutationFn: () =>
            intelligenceService.removeIndex(noteId),

        onSuccess: async (result) => {

            await queryClient.invalidateQueries({
                queryKey: intelligenceKeys.index(
                    user?.user_id,
                    noteId
                ),
            })

            if (result.status === 'deleted') {

                toast.success('Semantic index removed', {
                    description:
                        'Your original memory remains saved.',
                })

            } else {

                toast.error('Unable to remove semantic index')
            }
        },

        onError: (error) => {
            toast.error(getApiError(error))
        },
    })
}


// EXTRACT REMINDERS

export function useExtractReminders(
    noteId: number
) {

    const queryClient = useQueryClient()
    const { user } = useAuth()

    return useMutation({

        mutationFn: (
            allowExternalProcessing: boolean
        ) =>
            intelligenceService.extractReminders(
                noteId,
                allowExternalProcessing
            ),

        onSuccess: async (result) => {

            if (result.status === 'completed') {

                await Promise.all([

                    queryClient.invalidateQueries({
                        queryKey: [
                            'reminders',
                            user?.user_id,
                        ],
                    }),

                    queryClient.invalidateQueries({
                        queryKey: [
                            'daily-briefing',
                            user?.user_id,
                        ],
                    }),
                ])

                if (result.count > 0) {

                    toast.success(
                        `${result.count} reminder(s) identified`,
                        {
                            description:
                                'Review the extracted reminders before scheduling.',
                        }
                    )

                } else {

                    toast.info(
                        'No actionable reminders identified'
                    )
                }

            } else if (
                result.status === 'consent_required'
            ) {

                toast.error(
                    'External processing permission is required'
                )

            } else if (
                result.status === 'source_changed'
            ) {

                toast.error(
                    'Memory changed during extraction. Please retry.'
                )

            } else {

                toast.error('Reminder extraction failed')
            }
        },

        onError: (error) => {
            toast.error(getApiError(error))
        },
    })
}