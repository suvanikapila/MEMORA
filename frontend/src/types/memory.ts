
import type { MemorySource } from './briefing'

export type { MemorySource }

export type UserCategory =
    | 'academic'
    | 'career'
    | 'finance'
    | 'meeting'
    | 'personal'
    | 'general'

export type Category =
    | UserCategory
    | 'unknown'

export type ClassificationStatus =
    | 'pending'
    | 'classified'
    | 'abstained'
    | 'failed'

export interface ClassificationData {
    predicted_category: Category | null
    confidence: number | null
    confidence_margin: number | null
    classification_status: ClassificationStatus
    classification_reason: string | null
    recognized_features: number | null
    model_version: string | null
    classified_at: string | null
    inference_latency_ms: number | null
    user_category: UserCategory | null
    effective_category: Category
}

export interface InformationData {
    title: string
    content: string
    source: MemorySource

    created_at: string
    updated_at: string

    external_provider: string | null
    external_account: string | null
    external_id: string | null
    external_metadata: Record<string, unknown> | null
    synced_at: string | null

    classification: ClassificationData
}

export interface Memory extends InformationData {
    note_id: number
}

export interface InformationResponse {
    note_id: number
    data: InformationData
}

export interface IngestionResponse
    extends InformationResponse {
    message: string
}

export interface MemoryListResponse {
    count: number
    data: Memory[]
}

export interface MemoryInput {
    title: string
    content: string
    source: MemorySource
}

export type MemoryUpdate = Partial<MemoryInput>

export interface CategoryCorrection {
    category: UserCategory | null
}

export type MemoryView = 'grid' | 'list'

export type MemorySort =
    | 'newest'
    | 'oldest'
    | 'recent'
    | 'title'
    | 'confidence'
export interface MemoryFilters {
    search: string
    source: MemorySource | 'all'
    category: Category | 'all'
    sort: MemorySort
}

export const MEMORY_SOURCES: {
    value: MemorySource
    label: string
}[] = [
        { value: 'note', label: 'Notes' },
        { value: 'email', label: 'Emails' },
        { value: 'document', label: 'Documents' },
        { value: 'calendar', label: 'Calendar' },
        { value: 'task', label: 'Tasks' },
    ]

export const MEMORY_CATEGORIES: UserCategory[] = [
    'academic',
    'career',
    'finance',
    'meeting',
    'personal',
    'general',
]
