
import api from './api'

import type {
    Memory,
    MemorySource,
    MemoryInput,
    MemoryUpdate,
    MemoryListResponse,
    InformationResponse,
    IngestionResponse,
    UserCategory,
} from '../types/memory'

function normalizeMemory(
    response: InformationResponse
): Memory {
    return {
        ...response.data,
        note_id: response.note_id,
    }
}

export const memoryService = {

    // LIST MEMORIES

    async list(
        source?: MemorySource,
        signal?: AbortSignal
    ): Promise<MemoryListResponse> {

        const response =
            await api.get<MemoryListResponse>(
                '/notes',
                {
                    params: {
                        limit: 100,
                        ...(source ? { source } : {}),
                    },
                    signal,
                }
            )

        return response.data
    },

    // GET SINGLE MEMORY

    async get(
        noteId: number,
        signal?: AbortSignal
    ): Promise<Memory> {

        const response =
            await api.get<InformationResponse>(
                `/notes/${noteId}`,
                { signal }
            )

        return normalizeMemory(response.data)
    },

    // CREATE MEMORY

    async create(
        data: MemoryInput
    ): Promise<Memory> {

        const response =
            await api.post<IngestionResponse>(
                '/ingest',
                data
            )

        return normalizeMemory(response.data)
    },
    // UPLOAD DOCUMENT

    async uploadDocument(
        file: File,
        onProgress?: (progress: number) => void
    ): Promise<Memory> {

        const formData = new FormData()

        formData.append('file', file)

        const response =
            await api.post<IngestionResponse>(
                '/documents/upload',
                formData,
                {
                    onUploadProgress: (event) => {
                        if (event.total) {
                            onProgress?.(
                                Math.round(
                                    event.loaded * 100 /
                                    event.total
                                )
                            )
                        }
                    },
                }
            )

        return normalizeMemory(response.data)
    },
    // UPDATE MEMORY

    async update(
        noteId: number,
        data: MemoryUpdate
    ): Promise<Memory> {

        const response =
            await api.patch<InformationResponse>(
                `/notes/${noteId}`,
                data
            )

        return normalizeMemory(response.data)
    },

    // DELETE MEMORY

    async remove(
        noteId: number
    ): Promise<void> {

        await api.delete(
            `/notes/${noteId}`
        )
    },

    // RUN ML CLASSIFICATION

    async classify(
        noteId: number
    ): Promise<Memory> {

        await api.post(
            `/notes/${noteId}/classify`
        )

        return this.get(noteId)
    },

    // CORRECT ML CATEGORY

    async correctCategory(
        noteId: number,
        category: UserCategory | null
    ): Promise<Memory> {

        await api.patch(
            `/notes/${noteId}/category`,
            { category }
        )

        return this.get(noteId)
    },
}
