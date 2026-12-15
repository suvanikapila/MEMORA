
export type MemorySource =
    | 'note'
    | 'email'
    | 'document'
    | 'calendar'
    | 'task'

export interface BriefingCounts {
    today_meetings: number
    upcoming_meetings: number
    open_tasks: number
    overdue_tasks: number
    active_reminders: number
    pending_reminders: number
}

export interface BriefingMeeting {
    note_id: number
    title: string
    start: string
    end: string | null
    location: string | null
}

export interface BriefingTask {
    note_id: number
    title: string
    due_date: string | null
    status: string
}

export interface BriefingReminder {
    reminder_id: string
    title: string
    priority: 'low' | 'medium' | 'high'
    status: string
    remind_at: string
    source: 'manual' | 'agent' | 'extraction'
}

export interface RecentMemory {
    note_id: number
    title: string
    source: MemorySource
    category: string
    created_at: string
}

export interface DailyBriefing {
    status: 'success'
    date: string
    timezone: string
    generated_at: string
    summary: string

    counts: BriefingCounts

    today_meetings: BriefingMeeting[]
    upcoming_meetings: BriefingMeeting[]

    open_tasks: BriefingTask[]
    overdue_tasks: BriefingTask[]

    active_reminders: BriefingReminder[]
    pending_reminders: BriefingReminder[]

    recent_information: RecentMemory[]
}
