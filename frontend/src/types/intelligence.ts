export type SemanticIndexStatus =
    | 'pending'
    | 'embedded'
    | 'stale'
    | 'not_found'

export interface SemanticIndexInfo {
    status: SemanticIndexStatus
    note_id: number
    chunk_count: number
    model?: string
    dimension?: number
}

export interface MemoryIndexRequest {
    allow_external_processing: boolean
    force: boolean
}

export interface MemoryIndexResponse {
    status:
    | 'embedded'
    | 'already_embedded'
    | 'stale'
    | 'failed'
    | 'not_found'

    note_id: number
    chunk_count: number
    model: string
    dimension: number
    latency_ms: number | null
    error: string | null
}

export interface RemoveIndexResponse {
    status: string
    deleted_chunks?: number
}

export type ReminderStatus =
    | 'pending'
    | 'scheduled'
    | 'triggered'
    | 'delivered'
    | 'dismissed'
    | 'cancelled'
    | 'failed'

export interface ExtractedReminder {
    reminder_id: string
    note_id?: number | null
    action_id?: string | null
    title: string
    description?: string | null

    source: 'manual' | 'agent' | 'extraction'
    priority: 'low' | 'medium' | 'high'
    status: ReminderStatus

    remind_at: string
    deadline_at?: string | null
    timezone: string
    evidence?: string | null

    attempt_count: number
    last_error?: string | null

    created_at: string
    updated_at: string
}

export interface AutomationExtractionRequest {
    allow_external_processing: boolean
}

export interface AutomationExtractionResponse {
    status:
    | 'completed'
    | 'consent_required'
    | 'extraction_failed'
    | 'source_changed'
    | 'failed'

    note_id: number
    count: number
    reminders: ExtractedReminder[]
    skipped?: number
}