import { useMutation } from '@tanstack/react-query'

import { chatService } from '../services/chatService'

import type {
    AgentRequest,
    RAGRequest,
    SemanticSearchRequest,
} from '../types/chat'


// AGENT MUTATION

export function useAgentChat() {

    return useMutation({

        mutationFn: ({
            data,
            signal,
        }: {
            data: AgentRequest
            signal?: AbortSignal
        }) => {

            return chatService.sendAgentMessage(
                data,
                signal
            )
        },

        retry: false,
    })
}


// RAG MUTATION

export function useRAGChat() {

    return useMutation({

        mutationFn: ({
            data,
            signal,
        }: {
            data: RAGRequest
            signal?: AbortSignal
        }) => {

            return chatService.askMemories(
                data,
                signal
            )
        },

        retry: false,
    })
}


// SEMANTIC SEARCH MUTATION

export function useSemanticSearch() {

    return useMutation({

        mutationFn: ({
            data,
            signal,
        }: {
            data: SemanticSearchRequest
            signal?: AbortSignal
        }) => {

            return chatService.semanticSearch(
                data,
                signal
            )
        },

        retry: false,
    })
}