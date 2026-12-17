export type GoogleTaskStatus =
    | 'needsAction'
    | 'completed'


export interface GoogleTask {

    external_id: string

    task_list_id: string

    task_list: string | null

    title: string

    content: string

    due: string | null

    status: GoogleTaskStatus | null

    updated_at: string | null

    source: 'task'
}


export interface GoogleTasksResponse {

    status: string

    count: number

    tasks: GoogleTask[]
}


export interface GoogleTaskCreate {

    title: string

    notes?: string

    due_date?: string | null

    task_list_id?: string
}


export interface GoogleTaskUpdate {

    title?: string

    notes?: string

    due_date?: string | null

    status?: GoogleTaskStatus
}


export interface GoogleActionResponse {

    status: 'success' | 'failed'

    provider: 'google'

    resource: 'calendar' | 'task'

    action:
    | 'create'
    | 'update'
    | 'delete'
    | 'complete'

    external_id?: string | null

    data?: Record<string, unknown> | null

    message: string
}


export interface TaskFormData {

    title: string

    notes: string

    due_date: string | null
}


export type TaskFilter =
    | 'all'
    | 'active'
    | 'completed'
    | 'overdue'


export type TaskSort =
    'priority'
    | 'due_date'
    | 'recent'
    | 'title'