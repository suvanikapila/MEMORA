
import {
    useQuery,
    useMutation,
    useQueryClient,
} from '@tanstack/react-query'

import { toast } from 'sonner'

import { useAuth } from '../context/AuthContext'
import { memoryService } from '../services/memoryService'
import { getApiError } from '../services/api'

import type {
    MemorySource,
    MemoryInput,
    MemoryUpdate,
    UserCategory,
} from '../types/memory'


// QUERY KEYS

export const memoryKeys = {
    all: (userId?: number) =>
        ['memories', userId] as const,

    list: (
        userId?: number,
        source?: MemorySource
    ) =>
        [
            'memories',
            userId,
            'list',
            source || 'all',
        ] as const,

    detail: (
        userId?: number,
        noteId?: number
    ) =>
        [
            'memories',
            userId,
            'detail',
            noteId,
        ] as const,
}


// LIST QUERY

export function useMemories(
    source?: MemorySource
) {
    const { user, isAuthenticated } = useAuth()

    return useQuery({
        queryKey: memoryKeys.list(
            user?.user_id,
            source
        ),

        queryFn: ({ signal }) =>
            memoryService.list(source, signal),

        enabled:
            isAuthenticated && Boolean(user),

        staleTime: 30_000,

        refetchOnWindowFocus: true,
    })
}


// SINGLE MEMORY QUERY

export function useMemory(
    noteId: number | null
) {
    const { user, isAuthenticated } = useAuth()

    return useQuery({
        queryKey: memoryKeys.detail(
            user?.user_id,
            noteId ?? undefined
        ),

        queryFn: ({ signal }) =>
            memoryService.get(noteId!, signal),

        enabled:
            isAuthenticated &&
            Boolean(user) &&
            noteId !== null &&
            Number.isSafeInteger(noteId) &&
            noteId > 0,

        staleTime: 30_000,
    })
}


// SHARED CACHE INVALIDATION

function useMemoryInvalidation() {
    const queryClient = useQueryClient()
    const { user } = useAuth()

    return async function invalidate() {

        await Promise.all([
            queryClient.invalidateQueries({
                queryKey: memoryKeys.all(
                    user?.user_id
                ),
            }),

            queryClient.invalidateQueries({
                queryKey: [
                    'daily-briefing',
                    user?.user_id,
                ],
            }),
        ])
    }
}


// CREATE MUTATION

export function useCreateMemory() {
    const invalidate = useMemoryInvalidation()

    return useMutation({

        mutationFn: (data: MemoryInput) =>
            memoryService.create(data),

        onSuccess: async () => {

            await invalidate()

            toast.success('Memory captured', {
                description:
                    'Your information has been saved.',
            })
        },

        onError: (error) => {
            toast.error(getApiError(error))
        },
    })
}


// UPDATE MUTATION

export function useUpdateMemory() {
    const invalidate = useMemoryInvalidation()

    return useMutation({

        mutationFn: ({
            noteId,
            data,
        }: {
            noteId: number
            data: MemoryUpdate
        }) =>
            memoryService.update(noteId, data),

        onSuccess: async () => {

            await invalidate()

            toast.success('Memory updated')
        },

        onError: (error) => {
            toast.error(getApiError(error))
        },
    })
}


// DELETE MUTATION

export function useDeleteMemory() {
    const invalidate = useMemoryInvalidation()
    const queryClient = useQueryClient()
    const { user } = useAuth()

    return useMutation({

        mutationFn: (noteId: number) =>
            memoryService.remove(noteId),

        onSuccess: async (_, noteId) => {

            queryClient.removeQueries({
                queryKey: memoryKeys.detail(
                    user?.user_id,
                    noteId
                ),
                exact: true,
            })

            await invalidate()

            toast.success('Memory deleted')
        },

        onError: (error) => {
            toast.error(getApiError(error))
        },
    })
}


// CLASSIFICATION MUTATION

export function useClassifyMemory() {
    const invalidate = useMemoryInvalidation()

    return useMutation({

        mutationFn: (noteId: number) =>
            memoryService.classify(noteId),

        onSuccess: async (memory) => {

            await invalidate()

            const status =
                memory.classification
                    .classification_status

            if (status === 'classified') {

                toast.success(
                    'Memory classified successfully'
                )

            } else if (status === 'abstained') {

                toast.info(
                    'Classification needs your review',
                    {
                        description:
                            'The model could not confidently assign a category.',
                    }
                )

            } else if (status === 'failed') {

                toast.error('Classification failed')

            } else {

                toast.info('Classification pending')
            }
        },

        onError: (error) => {
            toast.error(getApiError(error))
        },
    })
}


// CATEGORY CORRECTION MUTATION

export function useCorrectCategory() {
    const invalidate = useMemoryInvalidation()

    return useMutation({

        mutationFn: ({
            noteId,
            category,
        }: {
            noteId: number
            category: UserCategory | null
        }) =>
            memoryService.correctCategory(
                noteId,
                category
            ),

        onSuccess: async (_, variables) => {

            await invalidate()

            toast.success(
                variables.category === null
                    ? 'Automatic category restored'
                    : 'Category updated'
            )
        },

        onError: (error) => {
            toast.error(getApiError(error))
        },
    })
}
// DOCUMENT UPLOAD MUTATION

export function useUploadDocument() {
    const invalidate = useMemoryInvalidation()

    return useMutation({

        mutationFn: ({
            file,
            onProgress,
        }: {
            file: File
            onProgress?: (progress: number) => void
        }) =>
            memoryService.uploadDocument(
                file,
                onProgress
            ),

        onSuccess: async () => {

            await invalidate()

            toast.success('Document imported', {
                description:
                    'Your document has been added to your memories.',
            })
        },

        onError: (error) => {
            toast.error(getApiError(error))
        },
    })
}