import type {
    CalendarEvent,
} from '../types/calendar'


export function dateKey(date: Date): string {

    return date.toISOString().slice(0, 10)
}


export function addDays(
    key: string,
    days: number,
): string {

    const date = new Date(
        `${key}T00:00:00Z`
    )

    date.setUTCDate(
        date.getUTCDate() + days
    )

    return dateKey(date)
}


export function getTodayIST(): string {

    const parts = new Intl.DateTimeFormat(
        'en-IN',
        {
            timeZone: 'Asia/Kolkata',
            year: 'numeric',
            month: '2-digit',
            day: '2-digit',
        }
    ).formatToParts(new Date())

    const get = (type: string) =>
        parts.find(part => part.type === type)?.value

    return `${get('year')}-${get('month')}-${get('day')}`
}


export function getMonthDays(
    month: string,
): string[] {

    const first = new Date(
        `${month}T00:00:00Z`
    )

    const weekday = first.getUTCDay()

    const start = addDays(
        month,
        -weekday
    )

    return Array.from(
        { length: 42 },
        (_, index) => addDays(start, index)
    )
}


export function moveMonth(
    month: string,
    direction: number,
): string {

    const date = new Date(
        `${month}T00:00:00Z`
    )

    date.setUTCMonth(
        date.getUTCMonth() + direction
    )

    return dateKey(date)
}


export function formatMonth(
    key: string,
): string {

    return new Date(
        `${key}T00:00:00Z`
    ).toLocaleDateString('en-IN', {

        month: 'long',

        year: 'numeric',

        timeZone: 'UTC',
    })
}


export function formatDay(
    key: string,
): string {

    return new Date(
        `${key}T00:00:00Z`
    ).toLocaleDateString('en-IN', {

        weekday: 'long',

        day: 'numeric',

        month: 'long',

        year: 'numeric',

        timeZone: 'UTC',
    })
}


export function istTimestamp(
    value: string,
): number {

    return Date.parse(
        `${value}T00:00:00+05:30`
    )
}


export function toISTInput(
    value: string,
): string {

    const date = new Date(value)

    if (Number.isNaN(date.getTime())) {

        return ''
    }

    const parts = new Intl.DateTimeFormat(
        'en-IN',
        {
            timeZone: 'Asia/Kolkata',
            year: 'numeric',
            month: '2-digit',
            day: '2-digit',
            hour: '2-digit',
            minute: '2-digit',
            hourCycle: 'h23',
        }
    ).formatToParts(date)

    const get = (type: string) =>
        parts.find(part => part.type === type)?.value

    return (
        `${get('year')}-${get('month')}-${get('day')}` +
        `T${get('hour')}:${get('minute')}`
    )
}


export function fromISTInput(
    value: string,
): string {

    return new Date(
        `${value}+05:30`
    ).toISOString()
}


export function formatEventTime(
    value: string,
): string {

    return new Date(value).toLocaleString('en-IN', {

        timeZone: 'Asia/Kolkata',

        dateStyle: 'medium',

        timeStyle: 'short',
    })
}


export function eventStart(
    event: CalendarEvent,
): number {

    if (event.start.dateTime) {

        return Date.parse(event.start.dateTime)
    }

    return event.start.date

        ? istTimestamp(event.start.date)

        : Number.NaN
}


export function eventEnd(
    event: CalendarEvent,
): number {

    if (event.end.dateTime) {

        return Date.parse(event.end.dateTime)
    }

    return event.end.date

        ? istTimestamp(event.end.date)

        : Number.NaN
}


export function occursOn(
    event: CalendarEvent,
    day: string,
): boolean {

    if (
        event.start.date &&
        event.end.date
    ) {

        return (

            event.start.date <= day &&

            day < event.end.date
        )
    }

    const start = istTimestamp(day)

    const end = istTimestamp(
        addDays(day, 1)
    )

    return (

        eventStart(event) < end &&

        eventEnd(event) > start
    )
}