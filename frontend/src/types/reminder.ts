export type ReminderStatus =
    | 'pending'
    | 'scheduled'
    | 'triggered'
    | 'delivered'
    | 'dismissed'
    | 'cancelled'
    | 'failed'


export type ReminderPriority =
    | 'low'
    | 'medium'
    | 'high'


export type ReminderSource =
    | 'manual'
    | 'agent'
    | 'extraction'


export interface ReminderCreate {

    title: string

    description: string | null

    remind_at: string

    deadline_at: string | null

    priority: ReminderPriority

    timezone: string
}


export interface ReminderResponse {

    reminder_id: string

    note_id: number | null

    action_id: string | null

    title: string

    description: string | null

    source: ReminderSource

    priority: ReminderPriority

    status: ReminderStatus

    remind_at: string

    deadline_at: string | null

    timezone: string

    evidence: string | null

    attempt_count: number

    last_error: string | null

    triggered_at: string | null

    delivered_at: string | null

    dismissed_at: string | null

    created_at: string

    updated_at: string
}


export interface ReminderListResponse {

    count: number

    reminders: ReminderResponse[]
}


export type ReminderFilter =
    | 'all'
    | ReminderStatus


export type ReminderDecision =
    | 'confirm'
    | 'cancel'
    | 'dismiss'