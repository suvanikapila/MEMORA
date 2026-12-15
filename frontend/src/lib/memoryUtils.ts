
import {
    NotebookPen,
    Mail,
    FileText,
    CalendarDays,
    ListTodo,
} from 'lucide-react'

import type {
    Memory,
    MemorySource,
    MemoryFilters,
} from '../types/memory'

export const sourceStyles = {

    note: {
        label: 'Note',
        icon: NotebookPen,
        background: '#D5E88B',
        color: '#164A41',
    },

    email: {
        label: 'Email',
        icon: Mail,
        background: '#E9CBA7',
        color: '#624C36',
    },

    document: {
        label: 'Document',
        icon: FileText,
        background: '#DCE9DE',
        color: '#164A41',
    },

    calendar: {
        label: 'Calendar',
        icon: CalendarDays,
        background: '#F8DED4',
        color: '#8A3C26',
    },

    task: {
        label: 'Task',
        icon: ListTodo,
        background: '#EAE6D9',
        color: '#53635A',
    },
}

export function getSourceStyle(
    source: MemorySource
) {
    return sourceStyles[source] ||
        sourceStyles.note
}

export function formatMemoryDate(
    value: string
) {
    return new Date(value).toLocaleDateString(
        'en-IN',
        {
            day: 'numeric',
            month: 'short',
            year: 'numeric',
            timeZone: 'Asia/Kolkata',
        }
    )
}

export function formatCategory(
    category: string
) {
    if (category === 'unknown') {
        return 'Uncategorized'
    }

    return (
        category.charAt(0).toUpperCase() +
        category.slice(1)
    )
}

export function formatConfidence(
    confidence: number | null
) {
    if (confidence === null) {
        return 'Not available'
    }

    return `${(confidence * 100).toFixed(1)}%`
}

export function isImportedMemory(
    memory: Memory
) {
    return Boolean(memory.external_provider)
}

export function filterMemories(
    memories: Memory[],
    filters: MemoryFilters,
): Memory[] {

    const query = filters.search.trim().toLowerCase()

    const filtered = memories.filter((memory) => {

        const category =
            memory.classification.effective_category

        const matchesSource =
            filters.source === 'all' ||
            memory.source === filters.source

        const matchesCategory =
            filters.category === 'all' ||
            category === filters.category

        const searchableText = [
            memory.title,
            memory.content,
            memory.source,
            category,
            getMemorySender(memory),
        ].join(' ').toLowerCase()

        const matchesSearch =
            !query || searchableText.includes(query)

        return (
            matchesSource &&
            matchesCategory &&
            matchesSearch
        )
    })

    const timestamp = (value: string): number => {
        const result = Date.parse(value)
        return Number.isFinite(result) ? result : 0
    }

    return filtered.sort((a, b) => {

        let difference = 0

        switch (filters.sort) {

            case 'newest':
                difference =
                    timestamp(getMemoryDate(b)) -
                    timestamp(getMemoryDate(a))
                break

            case 'oldest':
                difference =
                    timestamp(getMemoryDate(a)) -
                    timestamp(getMemoryDate(b))
                break

            case 'recent':
                difference =
                    timestamp(b.updated_at) -
                    timestamp(a.updated_at)
                break

            case 'title':
                difference = a.title.localeCompare(
                    b.title,
                    undefined,
                    { sensitivity: 'base' },
                )
                break

            case 'confidence':
                difference =
                    (b.classification.confidence ?? -1) -
                    (a.classification.confidence ?? -1)
                break
        }

        return difference || b.note_id - a.note_id
    })
}
export function getMemoryDate(memory: Memory): string {

    if (memory.source === 'email') {

        const receivedAt =
            memory.external_metadata?.received_at

        if (
            typeof receivedAt === 'string' &&
            Number.isFinite(Date.parse(receivedAt))
        ) {
            return receivedAt
        }
    }

    return memory.created_at
}


export function formatMemoryDateTime(value: string): string {

    const date = new Date(value)

    if (Number.isNaN(date.getTime())) {
        return 'Date unavailable'
    }

    return new Intl.DateTimeFormat('en-IN', {
        day: 'numeric',
        month: 'short',
        year: 'numeric',
        hour: 'numeric',
        minute: '2-digit',
        hour12: true,
        timeZone: 'Asia/Kolkata',
    }).format(date)
}


export function getMemorySender(memory: Memory): string {

    if (memory.source !== 'email') {
        return ''
    }

    const sender = memory.external_metadata?.sender

    if (typeof sender === 'string' && sender.trim()) {
        return sender
    }

    const match = memory.content.match(
        /^Sender:\s*([^\r\n]+)/i
    )

    return match?.[1]?.trim() || ''
}


export function getMemoryPreview(memory: Memory): string {

    if (memory.source !== 'email') {
        return memory.content
    }

    return memory.content
        .replace(/^Sender:[^\r\n]*\r?\n/i, '')
        .replace(/^Received:[^\r\n]*\r?\n/i, '')
        .trim()
}