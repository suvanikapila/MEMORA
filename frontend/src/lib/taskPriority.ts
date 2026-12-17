export type TaskPriorityLevel =
    | 'critical'
    | 'high'
    | 'medium'
    | 'low'
    | 'completed'


export interface PriorityTaskInput {
    title: string
    due: string | null
    status: string | null
}


export interface TaskPriority {
    score: number
    level: TaskPriorityLevel
    reason: string
    daysRemaining: number | null
}


const DAY_MS = 86_400_000


function parseDateKey(
    value: string,
): number | null {

    const key = value.slice(0, 10)

    if (!/^\d{4}-\d{2}-\d{2}$/.test(key)) {
        return null
    }

    const timestamp = Date.parse(
        `${key}T00:00:00Z`
    )

    if (!Number.isFinite(timestamp)) {
        return null
    }

    if (
        new Date(timestamp)
            .toISOString()
            .slice(0, 10) !== key
    ) {
        return null
    }

    return timestamp
}


export function getTaskPriority(
    task: PriorityTaskInput,
    today: string,
): TaskPriority {

    if (task.status === 'completed') {

        return {
            score: 0,
            level: 'completed',
            reason: 'Task already completed',
            daysRemaining: null,
        }
    }

    const due = task.due
        ? parseDateKey(task.due)
        : null

    const current = parseDateKey(today)

    if (due === null || current === null) {

        return {
            score: 10,
            level: 'low',
            reason: task.due
                ? 'Deadline could not be evaluated'
                : 'No deadline specified',
            daysRemaining: null,
        }
    }

    const daysRemaining = Math.round(
        (due - current) / DAY_MS
    )

    if (daysRemaining < 0) {

        const overdueDays =
            Math.abs(daysRemaining)

        return {
            score: 90 + Math.min(overdueDays, 10),
            level: 'critical',
            reason: `Overdue by ${overdueDays} ${overdueDays === 1 ? 'day' : 'days'
                }`,
            daysRemaining,
        }
    }

    if (daysRemaining === 0) {

        return {
            score: 90,
            level: 'critical',
            reason: 'Due today',
            daysRemaining,
        }
    }

    if (daysRemaining === 1) {

        return {
            score: 75,
            level: 'high',
            reason: 'Due tomorrow',
            daysRemaining,
        }
    }

    if (daysRemaining <= 3) {

        return {
            score: 65,
            level: 'high',
            reason: `Due in ${daysRemaining} days`,
            daysRemaining,
        }
    }

    if (daysRemaining <= 7) {

        return {
            score: 45,
            level: 'medium',
            reason: `Due in ${daysRemaining} days`,
            daysRemaining,
        }
    }

    return {
        score: 20,
        level: 'low',
        reason: `Due in ${daysRemaining} days`,
        daysRemaining,
    }
}


export function compareTaskPriority(
    a: PriorityTaskInput,
    b: PriorityTaskInput,
    today: string,
): number {

    const first =
        getTaskPriority(a, today)

    const second =
        getTaskPriority(b, today)

    return (

        second.score - first.score

    ) || (

            (
                first.daysRemaining ??
                Number.MAX_SAFE_INTEGER
            ) -

            (
                second.daysRemaining ??
                Number.MAX_SAFE_INTEGER
            )

        ) || a.title.localeCompare(b.title)
}


export function getPriorityTasks<
    T extends PriorityTaskInput
>(
    tasks: T[],
    today: string,
    limit = 3,
): T[] {

    return tasks

        .filter(
            task => task.status !== 'completed'
        )

        .sort(
            (a, b) =>
                compareTaskPriority(a, b, today)
        )

        .slice(0, limit)
}


export const PRIORITY_STYLES:
    Record<TaskPriorityLevel, string> = {

    critical: 'bg-red-500/10 text-red-600',

    high: 'bg-orange-500/10 text-orange-600',

    medium: 'bg-yellow-500/10 text-yellow-600',

    low: 'bg-blue-500/10 text-blue-600',

    completed: 'bg-emerald-500/10 text-emerald-600',
}