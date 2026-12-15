
import {
    Search,
    LayoutGrid,
    List,
    X,
} from 'lucide-react'

import {
    MEMORY_SOURCES,
    MEMORY_CATEGORIES,
} from '../../types/memory'

import type {
    MemoryFilters as Filters,
    MemoryView,
} from '../../types/memory'

import {
    formatCategory,
} from '../../lib/memoryUtils'

import { cn } from '../../lib/utils'

interface MemoryFiltersProps {
    filters: Filters
    view: MemoryView
    onChange: (filters: Filters) => void
    onViewChange: (view: MemoryView) => void
}

export default function MemoryFilters({
    filters,
    view,
    onChange,
    onViewChange,
}: MemoryFiltersProps) {

    const selectClass =
        'rounded-xl border border-[var(--border)] bg-[var(--surface)] px-4 py-3 text-sm font-semibold text-[var(--text-primary)]'

    return (
        <div className="space-y-5">

            {/* SEARCH AND CONTROLS */}

            <div className="flex flex-wrap items-center gap-3">

                <div className="relative min-w-[200px] flex-1">

                    <Search
                        size={19}
                        className="absolute left-4 top-1/2 -translate-y-1/2 text-[var(--text-muted)]"
                    />

                    <input
                        type="search"
                        aria-label="Search memories"
                        placeholder="Search your memories..."
                        value={filters.search}
                        onChange={(event) =>
                            onChange({
                                ...filters,
                                search: event.target.value,
                            })
                        }
                        className="w-full rounded-2xl border border-[var(--border)] bg-[var(--surface)] py-3.5 pl-12 pr-12 text-sm text-[var(--text-primary)]"
                    />

                    {filters.search && (
                        <button
                            type="button"
                            aria-label="Clear search"
                            onClick={() =>
                                onChange({
                                    ...filters,
                                    search: '',
                                })
                            }
                            className="absolute right-4 top-1/2 -translate-y-1/2 text-[var(--text-muted)]"
                        >
                            <X size={17} />
                        </button>
                    )}

                </div>

                {/* CATEGORY */}

                <select
                    aria-label="Filter by category"
                    value={filters.category}
                    className={selectClass}
                    onChange={(event) =>
                        onChange({
                            ...filters,
                            category:
                                event.target.value as Filters['category'],
                        })
                    }
                >

                    <option value="all">
                        All categories
                    </option>

                    {MEMORY_CATEGORIES.map((category) => (
                        <option
                            key={category}
                            value={category}
                        >
                            {formatCategory(category)}
                        </option>
                    ))}

                    <option value="unknown">
                        Uncategorized
                    </option>

                </select>

                {/* SORT */}

                <select
                    aria-label="Sort memories"
                    value={filters.sort}
                    className={selectClass}
                    onChange={(event) =>
                        onChange({
                            ...filters,
                            sort:
                                event.target.value as Filters['sort'],
                        })
                    }
                >

                    <option value="newest">
                        Newest first
                    </option>

                    <option value="oldest">
                        Oldest first
                    </option>

                    <option value="recent">
                        Recently updated
                    </option>

                    <option value="title">
                        Title A-Z
                    </option>

                    <option value="confidence">
                        Highest AI confidence
                    </option>

                </select>

                {/* VIEW SWITCHER */}

                <div className="flex gap-1 rounded-xl border border-[var(--border)] bg-[var(--surface)] p-1">

                    {([
                        {
                            value: 'grid',
                            icon: LayoutGrid,
                        },
                        {
                            value: 'list',
                            icon: List,
                        },
                    ] as const).map((item) => {

                        const Icon = item.icon

                        return (
                            <button
                                key={item.value}
                                type="button"
                                aria-label={`${item.value} view`}
                                aria-pressed={view === item.value}
                                onClick={() =>
                                    onViewChange(item.value)
                                }
                                className={cn(
                                    'rounded-lg p-3 transition-colors',
                                    view === item.value
                                        ? 'bg-[#D5E88B] text-[#164A41]'
                                        : 'text-[var(--text-muted)] hover:bg-[var(--surface-hover)]'
                                )}
                            >
                                <Icon size={19} />
                            </button>
                        )
                    })}

                </div>

            </div>

            {/* SOURCE FILTERS */}

            <div className="flex flex-wrap gap-2">

                {[
                    {
                        value: 'all' as const,
                        label: 'All memories',
                    },
                    ...MEMORY_SOURCES,
                ].map((source) => (

                    <button
                        key={source.value}
                        type="button"
                        aria-pressed={
                            filters.source === source.value
                        }
                        onClick={() =>
                            onChange({
                                ...filters,
                                source: source.value,
                            })
                        }
                        className={cn(
                            'rounded-full px-5 py-2.5 text-sm font-bold transition-colors',
                            filters.source === source.value
                                ? 'bg-[var(--primary)] text-[var(--primary-text)]'
                                : 'bg-[var(--surface-secondary)] text-[var(--text-secondary)] hover:bg-[var(--surface-hover)]'
                        )}
                    >
                        {source.label}
                    </button>

                ))}

            </div>

        </div>
    )
}
