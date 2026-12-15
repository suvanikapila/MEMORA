import api from './api'

import type {
    AgentRequest,
    AgentResponse,
    RAGRequest,
    RAGResponse,
    SemanticSearchRequest,
    SemanticSearchResponse,
} from '../types/chat'


export const chatService = {

    // LANGGRAPH AI AGENT

    async sendAgentMessage(
        data: AgentRequest,
        signal?: AbortSignal
    ): Promise<AgentResponse> {

        const response =
            await api.post<AgentResponse>(
                '/agent/chat',
                data,
                {
                    signal,
                    timeout: 180_000,
                }
            )

        return response.data
    },


    // RETRIEVAL AUGMENTED GENERATION

    async askMemories(
        data: RAGRequest,
        signal?: AbortSignal
    ): Promise<RAGResponse> {

        const response =
            await api.post<RAGResponse>(
                '/rag/ask',
                data,
                {
                    signal,
                    timeout: 180_000,
                }
            )

        return response.data
    },


    // SEMANTIC VECTOR SEARCH

    async semanticSearch(
        data: SemanticSearchRequest,
        signal?: AbortSignal
    ): Promise<SemanticSearchResponse> {

        const response =
            await api.post<SemanticSearchResponse>(
                '/search/semantic',
                data,
                {
                    signal,
                    timeout: 120_000,
                }
            )

        return response.data
    },
}