import {
    useCallback,
    useEffect,
    useMemo,
    useRef,
    useState,
} from 'react'

import {
    AlertCircle,
    CheckCircle2,
    Clock,
    ListTodo,
    Loader2,
    Plus,
    RefreshCw,
    Search,
} from 'lucide-react'

import TaskForm from '../components/productivity/TaskForm'
import TaskCard from '../components/productivity/TaskCard'
import TaskPriorities from '../components/productivity/TaskPriorities'

import {
    productivityService,
} from '../services/productivityService'

import { getApiError } from '../services/api'

import {
    compareTaskPriority,
} from '../lib/taskPriority'

import type {
    GoogleTask,
    GoogleActionResponse,
    TaskFormData,
    TaskFilter,
    TaskSort,
} from '../types/productivity'


// ==========================================
// TASK FILTERS
// ==========================================

const FILTERS: {
    value: TaskFilter
    label: string
}[] = [

        { value: 'all', label: 'All tasks' },

        { value: 'active', label: 'Active' },

        { value: 'completed', label: 'Completed' },

        { value: 'overdue', label: 'Overdue' },
    ]


// ==========================================
// DATE UTILITIES
// ==========================================

function getToday(): string {

    const parts = new Intl.DateTimeFormat(
        'en-GB',
        {
            timeZone: 'Asia/Kolkata',
            year: 'numeric',
            month: '2-digit',
            day: '2-digit',
        }
    ).formatToParts(new Date())

    const year = parts.find(
        part => part.type === 'year'
    )?.value

    const month = parts.find(
        part => part.type === 'month'
    )?.value

    const day = parts.find(
        part => part.type === 'day'
    )?.value

    return `${year}-${month}-${day}`
}


function isOverdue(
    task: GoogleTask,
    today: string,
): boolean {

    return (
        task.status !== 'completed' &&
        Boolean(task.due) &&
        (task.due ?? '').slice(0, 10) < today
    )
}


function taskError(error: unknown): string {

    if (
        error instanceof Error &&
        error.name === 'ProductivityOperationError'
    ) {
        return error.message
    }

    return getApiError(error)
}


// ==========================================
// TASKS PAGE
// ==========================================

export default function TasksPage() {

    const [tasks, setTasks] =
        useState<GoogleTask[]>([])

    const [loading, setLoading] =
        useState(true)

    const [busy, setBusy] =
        useState(false)

    const [readError, setReadError] =
        useState<string | null>(null)

    const [operationError, setOperationError] =
        useState<string | null>(null)

    const [notice, setNotice] =
        useState<string | null>(null)

    const [query, setQuery] =
        useState('')

    const [filter, setFilter] =
        useState<TaskFilter>('all')

    const [sort, setSort] =
        useState<TaskSort>('priority')

    const [listFilter, setListFilter] =
        useState('all')

    const [editor, setEditor] =
        useState<GoogleTask | 'new' | null>(null)

    const [today, setToday] =
        useState(getToday)

    const mountedRef = useRef(false)

    const busyRef = useRef(false)

    const requestVersion = useRef(0)

    const editorRef =
        useRef<HTMLDivElement>(null)


    // ======================================
    // LOAD TASKS
    // ======================================

    const loadTasks = useCallback(async (
        signal?: AbortSignal,
    ) => {

        if (!mountedRef.current) return

        const version = ++requestVersion.current

        setLoading(true)

        setReadError(null)

        try {

            const result =
                await productivityService.getTasks(
                    signal
                )

            if (
                !mountedRef.current ||
                version !== requestVersion.current
            ) {
                return
            }

            setTasks(result.tasks)

        } catch (error) {

            if (
                mountedRef.current &&
                version === requestVersion.current &&
                !signal?.aborted
            ) {

                setReadError(taskError(error))
            }

        } finally {

            if (
                mountedRef.current &&
                version === requestVersion.current
            ) {

                setLoading(false)
            }
        }

    }, [])


    // ======================================
    // INITIAL LOAD
    // ======================================

    useEffect(() => {

        mountedRef.current = true

        const controller = new AbortController()

        void loadTasks(controller.signal)

        const timer = window.setInterval(() => {

            setToday(getToday())

        }, 60_000)

        return () => {

            mountedRef.current = false

            requestVersion.current += 1

            controller.abort()

            window.clearInterval(timer)
        }

    }, [loadTasks])


    // ======================================
    // SCROLL TO TASK EDITOR
    // ======================================

    useEffect(() => {

        if (!editor) return

        editorRef.current?.scrollIntoView({
            behavior: 'smooth',
            block: 'start',
        })

    }, [editor])


    // ======================================
    // TASK COUNTS
    // ======================================

    const activeCount = tasks.filter(

        task => task.status !== 'completed'

    ).length

    const completedCount = tasks.filter(

        task => task.status === 'completed'

    ).length

    const overdueCount = tasks.filter(

        task => isOverdue(task, today)

    ).length


    // ======================================
    // TASK LISTS
    // ======================================

    const taskLists = useMemo(() => {

        const lists = new Map<string, string>()

        for (const task of tasks) {

            lists.set(
                task.task_list_id,
                task.task_list || 'Google Tasks'
            )
        }

        return Array.from(lists.entries())

    }, [tasks])


    const effectiveListFilter =

        listFilter === 'all' ||
            taskLists.some(
                ([id]) => id === listFilter
            )

            ? listFilter

            : 'all'


    // ======================================
    // SEARCH, FILTER AND SMART SORT
    // ======================================

    const visibleTasks = useMemo(() => {

        const normalizedQuery =
            query.trim().toLowerCase()

        const filtered = tasks.filter(task => {

            if (
                normalizedQuery &&
                !`${task.title} ${task.content} ${task.task_list ?? ''}`
                    .toLowerCase()
                    .includes(normalizedQuery)
            ) {

                return false
            }

            if (
                effectiveListFilter !== 'all' &&
                task.task_list_id !== effectiveListFilter
            ) {

                return false
            }

            if (filter === 'active') {

                return task.status !== 'completed'
            }

            if (filter === 'completed') {

                return task.status === 'completed'
            }

            if (filter === 'overdue') {

                return isOverdue(task, today)
            }

            return true
        })


        return filtered.sort((a, b) => {

            // INTELLIGENT PRIORITIZATION

            if (sort === 'priority') {

                return compareTaskPriority(
                    a,
                    b,
                    today,
                )
            }

            // ALPHABETICAL

            if (sort === 'title') {

                return a.title.localeCompare(
                    b.title
                )
            }

            // RECENTLY UPDATED

            if (sort === 'recent') {

                return (

                    (Date.parse(b.updated_at || '') || 0) -

                    (Date.parse(a.updated_at || '') || 0)
                )
            }

            // DUE DATE

            return (

                a.due?.slice(0, 10) || '9999-12-31'

            ).localeCompare(

                b.due?.slice(0, 10) || '9999-12-31'

            ) || a.title.localeCompare(b.title)

        })

    }, [
        tasks,
        query,
        filter,
        sort,
        effectiveListFilter,
        today,
    ])


    const disabled =
        busy || loading || Boolean(readError)


    // ======================================
    // SAFE MUTATION HANDLER
    // ======================================

    async function runOperation(

        operation: () => Promise<GoogleActionResponse>,

        onSuccess?: () => void,
    ) {

        if (
            busyRef.current ||
            disabled ||
            !mountedRef.current
        ) {

            return
        }

        busyRef.current = true

        setBusy(true)

        setOperationError(null)

        setNotice(null)

        try {

            const result = await operation()

            if (!mountedRef.current) return

            if (result.status !== 'success') {

                setOperationError(result.message)

                await loadTasks()

                return
            }

            setNotice(result.message)

            onSuccess?.()

            await loadTasks()

        } catch (error) {

            if (!mountedRef.current) return

            setOperationError(

                `${taskError(error)} ` +

                'Check the refreshed task list before retrying.'
            )

            // Verify current server state.
            // Never repeat mutations automatically.

            await loadTasks()

        } finally {

            busyRef.current = false

            if (mountedRef.current) {

                setBusy(false)
            }
        }
    }


    // ======================================
    // CREATE / UPDATE
    // ======================================

    function saveTask(data: TaskFormData) {

        if (!editor) return

        const current = editor

        if (current === 'new') {

            void runOperation(

                () => productivityService.createTask({

                    ...data,

                    task_list_id: '@default',
                }),

                () => {

                    setEditor(null)

                    setFilter('all')

                    setListFilter('all')

                    setQuery('')
                }
            )

        } else {

            void runOperation(

                () => productivityService.updateTask(
                    current,
                    data
                ),

                () => setEditor(null)
            )
        }
    }


    // ======================================
    // COMPLETE / REOPEN
    // ======================================

    function toggleTask(task: GoogleTask) {

        void runOperation(

            () =>

                task.status === 'completed'

                    ? productivityService.reopenTask(
                        task
                    )

                    : productivityService.completeTask(
                        task
                    )
        )
    }


    // ======================================
    // DELETE
    // ======================================

    function deleteTask(task: GoogleTask) {

        if (disabled || busyRef.current) return

        const confirmed = window.confirm(

            `Delete "${task.title}" from Google Tasks?`
        )

        if (!confirmed) return

        void runOperation(

            () => productivityService.deleteTask(task),

            () => {

                setEditor(current => {

                    if (
                        current &&
                        current !== 'new' &&
                        current.external_id ===
                        task.external_id &&
                        current.task_list_id ===
                        task.task_list_id
                    ) {

                        return null
                    }

                    return current
                })
            }
        )
    }


    // ======================================
    // PAGE
    // ======================================

    return (

        <main className="mx-auto w-full
            max-w-6xl space-y-6">

            {/* PAGE HEADER */}

            <header className="flex flex-wrap
                items-start justify-between gap-4">

                <div>

                    <p className="memora-label mb-2">
                        PRODUCTIVITY
                    </p>

                    <h1 className="memora-heading
                        text-3xl sm:text-4xl">

                        Tasks & Reminders

                    </h1>

                    <p className="mt-2
                        text-sm opacity-70">

                        Manage your Google Tasks,
                        prioritize deadlines and stay
                        on top of your commitments.

                    </p>

                </div>

                <div className="flex gap-2">

                    <button
                        type="button"
                        disabled={loading || busy}
                        onClick={() => void loadTasks()}
                        className="flex items-center
                            gap-2 rounded-xl border
                            border-[var(--border)]
                            px-4 py-3 text-sm
                            disabled:opacity-50"
                    >

                        <RefreshCw
                            size={17}
                            className={
                                loading
                                    ? 'animate-spin'
                                    : ''
                            }
                        />

                        Refresh

                    </button>

                    <button
                        type="button"
                        disabled={disabled}
                        onClick={() => setEditor('new')}
                        className="flex items-center
                            gap-2 rounded-xl
                            bg-[#164a41] px-4 py-3
                            text-sm font-semibold
                            text-white disabled:opacity-50"
                    >

                        <Plus size={18} />

                        New task

                    </button>

                </div>

            </header>


            {/* SUMMARY CARDS */}

            <section className="grid grid-cols-1
                gap-3 sm:grid-cols-3">

                <div className="memora-card
                    space-y-3 p-5">

                    <div className="flex items-center
                        gap-2 text-sm opacity-70">

                        <ListTodo size={18} />

                        Active tasks

                    </div>

                    <p className="text-3xl font-semibold">

                        {activeCount}

                    </p>

                </div>

                <div className="memora-card
                    space-y-3 p-5">

                    <div className="flex items-center
                        gap-2 text-sm opacity-70">

                        <CheckCircle2
                            size={18}
                            className="text-emerald-600"
                        />

                        Completed

                    </div>

                    <p className="text-3xl font-semibold">

                        {completedCount}

                    </p>

                </div>

                <div className="memora-card
                    space-y-3 p-5">

                    <div className="flex items-center
                        gap-2 text-sm opacity-70">

                        <Clock
                            size={18}
                            className="text-red-600"
                        />

                        Overdue

                    </div>

                    <p className="text-3xl font-semibold">

                        {overdueCount}

                    </p>

                </div>

            </section>


            {/* INTELLIGENT TASK PRIORITIES */}

            {!loading && !readError && (

                <TaskPriorities

                    tasks={tasks}

                    today={today}

                />

            )}


            {/* SUCCESS MESSAGE */}

            {notice && (

                <div
                    role="status"
                    className="flex items-start
                        gap-2 rounded-xl
                        bg-emerald-500/10 p-4
                        text-sm text-emerald-600"
                >

                    <CheckCircle2
                        size={19}
                        className="shrink-0"
                    />

                    {notice}

                </div>

            )}


            {/* ERROR MESSAGE */}

            {(readError || operationError) && (

                <div
                    role="alert"
                    className="space-y-2 rounded-xl
                        bg-red-500/10 p-4
                        text-sm text-[var(--danger)]"
                >

                    <div className="flex items-center
                        gap-2 font-semibold">

                        <AlertCircle size={19} />

                        Task operation incomplete

                    </div>

                    {readError && (

                        <p>

                            {readError}

                            {' '}Check your Google account
                            connection and refresh.

                        </p>

                    )}

                    {operationError && (

                        <p>{operationError}</p>

                    )}

                </div>

            )}


            {/* CREATE / EDIT FORM */}

            {editor && (

                <div
                    ref={editorRef}
                    className="scroll-mt-24"
                >

                    <TaskForm

                        key={
                            editor === 'new'
                                ? 'new'
                                : `${editor.task_list_id}:${editor.external_id}`
                        }

                        task={
                            editor === 'new'
                                ? undefined
                                : editor
                        }

                        disabled={disabled}

                        onSave={saveTask}

                        onCancel={() => setEditor(null)}

                    />

                </div>

            )}


            {/* SEARCH AND FILTERS */}

            <section className="memora-card
                space-y-4 p-4">

                <div className="flex flex-wrap gap-3">

                    {/* SEARCH */}

                    <div className="flex min-w-[180px]
                        flex-1 items-center gap-2
                        rounded-xl border
                        border-[var(--border)]
                        px-3 py-2.5">

                        <Search
                            size={18}
                            className="shrink-0 opacity-60"
                        />

                        <input

                            aria-label="Search tasks"

                            value={query}

                            onChange={event =>
                                setQuery(event.target.value)
                            }

                            placeholder="Search tasks..."

                            className="w-full bg-transparent
                                text-sm outline-none"

                        />

                    </div>


                    {/* TASK LIST FILTER */}

                    <select

                        aria-label="Filter task list"

                        value={effectiveListFilter}

                        onChange={event =>
                            setListFilter(event.target.value)
                        }

                        className="rounded-xl border
                            border-[var(--border)]
                            bg-[var(--surface)]
                            px-3 py-2.5 text-sm"
                    >

                        <option value="all">

                            All task lists

                        </option>

                        {taskLists.map(([id, name]) => (

                            <option
                                key={id}
                                value={id}
                            >

                                {name}

                            </option>

                        ))}

                    </select>


                    {/* SORT OPTIONS */}

                    <select

                        aria-label="Sort tasks"

                        value={sort}

                        onChange={event =>
                            setSort(
                                event.target.value as TaskSort
                            )
                        }

                        className="rounded-xl border
                            border-[var(--border)]
                            bg-[var(--surface)]
                            px-3 py-2.5 text-sm"
                    >

                        <option value="priority">

                            Smart priority

                        </option>

                        <option value="due_date">

                            Due date

                        </option>

                        <option value="recent">

                            Recently updated

                        </option>

                        <option value="title">

                            Title A–Z

                        </option>

                    </select>

                </div>


                {/* STATUS FILTERS */}

                <div className="flex flex-wrap gap-2">

                    {FILTERS.map(item => (

                        <button

                            key={item.value}

                            type="button"

                            aria-pressed={
                                filter === item.value
                            }

                            onClick={() =>
                                setFilter(item.value)
                            }

                            className={`rounded-full
                                px-4 py-2 text-xs
                                font-medium transition-colors
                                ${filter === item.value

                                    ? 'bg-[#164a41] text-white'

                                    : 'bg-[var(--surface-secondary)]'
                                }`}
                        >

                            {item.label}

                        </button>

                    ))}

                </div>

            </section>


            {/* TASK LIST */}

            <section className="space-y-3">

                <div className="flex flex-wrap
                    items-center justify-between gap-2">

                    <h2 className="text-lg font-semibold">

                        Google Tasks

                    </h2>

                    <p className="text-xs opacity-65">

                        Showing {visibleTasks.length}

                        {' '}of {tasks.length} loaded tasks

                    </p>

                </div>


                {/* SMART SORT INFORMATION */}

                {sort === 'priority' &&
                    visibleTasks.length > 0 && (

                        <p className="text-xs opacity-65">

                            Tasks are ranked by deadline urgency.
                            Completed tasks appear last.

                        </p>

                    )}


                {/* TASK LIMIT */}

                {tasks.length >= 100 && (

                    <p className="text-xs opacity-65">

                        The current workspace loads up to
                        100 tasks. Additional tasks may
                        exist in Google Tasks.

                    </p>

                )}


                {/* LOADING */}

                {loading && (

                    <div
                        role="status"
                        className="flex items-center
                            justify-center gap-2 py-5
                            text-sm opacity-65"
                    >

                        <Loader2
                            size={20}
                            className="animate-spin"
                        />

                        Loading tasks...

                    </div>

                )}


                {/* EMPTY STATE */}

                {!loading &&
                    !readError &&
                    visibleTasks.length === 0 && (

                        <div className="memora-card
                            flex flex-col items-center
                            gap-3 p-10 text-center">

                            <ListTodo
                                size={40}
                                className="opacity-40"
                            />

                            <h3 className="font-semibold">

                                No matching tasks

                            </h3>

                            <p className="text-sm opacity-65">

                                Create a task or change
                                your search filters.

                            </p>

                        </div>

                    )}


                {/* TASK CARDS */}

                {visibleTasks.map(task => (

                    <TaskCard

                        key={`${task.task_list_id}:${task.external_id}`}

                        task={task}

                        today={today}

                        disabled={disabled}

                        onToggle={() => toggleTask(task)}

                        onEdit={() => setEditor(task)}

                        onDelete={() => deleteTask(task)}

                    />

                ))}

            </section>

        </main>
    )
}