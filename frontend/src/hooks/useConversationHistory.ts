import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'

import { useAuth } from '../context/AuthContext'
import { conversationService } from '../services/conversationService'

import type { ServerConversation } from '../types/conversation'


export function useConversationHistory() {

    const { user } = useAuth()

    const userId = user?.user_id

    const queryClient = useQueryClient()

    const queryKey = ['conversation-history', userId]


    const historyQuery = useQuery({

        queryKey,

        enabled: userId != null,

        staleTime: 10_000,

        refetchOnWindowFocus: true,

        retry: false,

        queryFn: async ({ signal }) => {

            const conversations: ServerConversation[] = []

            const limit = 100

            let offset = 0

            while (true) {

                const page = await conversationService.list(
                    limit,
                    offset,
                    signal
                )

                conversations.push(...page.conversations)

                offset += page.conversations.length

                if (
                    page.conversations.length === 0 ||
                    offset >= page.total
                ) {
                    break
                }
            }

            return Array.from(
                new Map(
                    conversations.map(item => [
                        item.conversation_id,
                        item,
                    ])
                ).values()
            )
        },
    })


    const renameMutation = useMutation({

        mutationFn: ({
            id,
            title,
        }: {
            id: string
            title: string
        }) => conversationService.rename(id, { title }),

        onSuccess: async () => {

            await queryClient.invalidateQueries({
                queryKey,
                exact: true,
            })
        },
    })


    const deleteMutation = useMutation({

        mutationFn: (id: string) =>
            conversationService.remove(id),

        onSuccess: async () => {

            await queryClient.invalidateQueries({
                queryKey,
                exact: true,
            })
        },
    })


    return {

        conversations: historyQuery.data ?? [],

        isLoading: historyQuery.isLoading,

        isRefreshing: historyQuery.isFetching,

        error: historyQuery.error,

        refresh: historyQuery.refetch,

        renameConversation: renameMutation.mutateAsync,

        deleteConversation: deleteMutation.mutateAsync,

        isMutating:
            renameMutation.isPending ||
            deleteMutation.isPending,
    }
}