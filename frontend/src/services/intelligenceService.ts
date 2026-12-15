import api from './api'

import type {
    SemanticIndexInfo,
    MemoryIndexRequest,
    MemoryIndexResponse,
    RemoveIndexResponse,
    AutomationExtractionResponse,
} from '../types/intelligence'

export const intelligenceService = {

    // GET SEMANTIC INDEX STATUS

    async getIndexStatus(
        noteId: number,
        signal?: AbortSignal
    ): Promise<SemanticIndexInfo> {

        const response =
            await api.get<SemanticIndexInfo>(
                `/notes/${noteId}/memory`,
                { signal }
            )

        return response.data
    },

    // GENERATE EMBEDDINGS

    async indexMemory(
        noteId: number,
        data: MemoryIndexRequest
    ): Promise<MemoryIndexResponse> {

        const response =
            await api.post<MemoryIndexResponse>(
                `/notes/${noteId}/memory`,
                data
            )

        return response.data
    },

    // REMOVE EMBEDDINGS

    async removeIndex(
        noteId: number
    ): Promise<RemoveIndexResponse> {

        const response =
            await api.delete<RemoveIndexResponse>(
                `/notes/${noteId}/memory`
            )

        return response.data
    },

    // EXTRACT REMINDERS

    async extractReminders(
        noteId: number,
        allowExternalProcessing: boolean
    ): Promise<AutomationExtractionResponse> {

        const response =
            await api.post<AutomationExtractionResponse>(
                `/automation/notes/${noteId}/extract-reminders`,
                {
                    allow_external_processing:
                        allowExternalProcessing,
                }
            )

        return response.data
    },
}