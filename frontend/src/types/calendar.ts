export interface CalendarDateValue {

    date?: string

    dateTime?: string

    timeZone?: string
}


export interface CalendarEvent {

    external_id: string

    title: string

    description: string

    start: CalendarDateValue

    end: CalendarDateValue

    location: string

    status: string | null

    source: 'calendar'

    event_type: string

    can_modify: boolean

    recurring_event_id: string | null
}


export interface CalendarRangeResponse {

    status: string

    count: number

    events: CalendarEvent[]

    truncated: boolean
}


export interface CalendarEventCreate {

    title: string

    description: string

    location: string

    start: string

    end: string
}


export interface CalendarEventUpdate {

    title?: string

    description?: string

    location?: string

    start?: string

    end?: string
}