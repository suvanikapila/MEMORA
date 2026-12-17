import fs from 'node:fs'
import path from 'node:path'
import { performance } from 'node:perf_hooks'
import assert from 'node:assert/strict'

import {
    getTaskPriority,
    getPriorityTasks,
    compareTaskPriority,
} from '../.priority-benchmark/taskPriority.js'


const TODAY = '2026-12-17'


function task(
    title,
    due,
    status = 'needsAction'
) {

    return {
        title,
        due,
        status,
    }
}


const CASES = [

    ['T01', task('Completed', '2026-12-16', 'completed'),
        0, 'completed', null],

    ['T02', task('No deadline', null),
        10, 'low', null],

    ['T03', task('Invalid deadline', '2026-02-30'),
        10, 'low', null],

    ['T04', task('Invalid reference date', '2026-12-18'),
        10, 'low', null, 'invalid'],

    ['T05', task('Overdue one day', '2026-12-16'),
        91, 'critical', -1],

    ['T06', task('Overdue ten days', '2026-12-07'),
        100, 'critical', -10],

    ['T07', task('Overdue fifteen days', '2026-12-02'),
        100, 'critical', -15],

    ['T08', task('Due today', '2026-12-17'),
        90, 'critical', 0],

    ['T09', task('Due tomorrow', '2026-12-18'),
        75, 'high', 1],

    ['T10', task('Due in two days', '2026-12-19'),
        65, 'high', 2],

    ['T11', task('Due in three days', '2026-12-20'),
        65, 'high', 3],

    ['T12', task('Due in four days', '2026-12-21'),
        45, 'medium', 4],

    ['T13', task('Due in seven days', '2026-12-24'),
        45, 'medium', 7],

    ['T14', task('Due in eight days', '2026-12-25'),
        20, 'low', 8],

    ['T15', task('Google UTC date', '2026-12-18T00:00:00.000Z'),
        75, 'high', 1],
]


const results = []


function record(id, operation) {

    const started = performance.now()

    let passed = true
    let error = null

    try {

        operation()

    } catch (exception) {

        passed = false
        error = exception.message
    }

    const latencyMs =
        performance.now() - started

    results.push({
        id,
        passed,
        error,
        latency_ms: latencyMs,
    })

    console.log(
        `${id}: ${passed ? 'PASS' : 'FAIL'}`
    )
}


for (const [
    id,
    input,
    score,
    level,
    daysRemaining,
    referenceDate = TODAY,
] of CASES) {

    record(id, () => {

        const result = getTaskPriority(
            input,
            referenceDate,
        )

        assert.equal(result.score, score)

        assert.equal(result.level, level)

        assert.equal(
            result.daysRemaining,
            daysRemaining,
        )
    })
}


// ==========================================
// RANKING EVALUATION
// ==========================================

record('T16', () => {

    const tasks = [

        task('No deadline', null),

        task('Due tomorrow', '2026-12-18'),

        task('Completed', '2026-12-01', 'completed'),

        task('Due today', '2026-12-17'),

        task('Overdue', '2026-12-15'),
    ]

    const ranked = getPriorityTasks(
        tasks,
        TODAY,
        3,
    )

    assert.deepEqual(

        ranked.map(item => item.title),

        [
            'Overdue',
            'Due today',
            'Due tomorrow',
        ],
    )
})


// Same score: alphabetical tie-breaking

record('T17', () => {

    const first = task(
        'Assignment A',
        '2026-12-19',
    )

    const second = task(
        'Assignment B',
        '2026-12-19',
    )

    assert.ok(
        compareTaskPriority(
            first,
            second,
            TODAY,
        ) < 0
    )
})


// Ensure sorting does not mutate input

record('T18', () => {

    const original = [

        task('Later', '2026-12-25'),

        task('Urgent', '2026-12-17'),
    ]

    const snapshot =
        JSON.stringify(original)

    const ranked = getPriorityTasks(
        original,
        TODAY,
        1,
    )

    assert.equal(
        ranked.length,
        1,
    )

    assert.equal(
        ranked[0].title,
        'Urgent',
    )

    assert.equal(
        JSON.stringify(original),
        snapshot,
    )
})


// ==========================================
// EVALUATION SUMMARY
// ==========================================

const passed = results.filter(
    result => result.passed
).length

const metrics = {

    algorithm: 'Rule-based urgency scoring',

    reference_date: TODAY,

    total_cases: results.length,

    passed,

    failed: results.length - passed,

    rule_compliance_accuracy:
        passed / results.length,

    classification_cases: 15,

    ranking_cases: 3,

    ranking_test_accuracy:

        results
            .slice(15)
            .filter(result => result.passed)
            .length / 3,

    mean_test_latency_ms:

        results.reduce(
            (sum, result) =>
                sum + result.latency_ms,

            0,
        ) / results.length,
}


console.log(
    '\nSMART PRIORITY EVALUATION RESULTS'
)

console.log(
    JSON.stringify(metrics, null, 4)
)


const reportsDirectory = path.resolve(
    process.cwd(),
    '../ml/reports',
)

fs.mkdirSync(
    reportsDirectory,
    { recursive: true },
)

fs.writeFileSync(

    path.join(
        reportsDirectory,
        'task_priority_metrics.json',
    ),

    JSON.stringify(metrics, null, 4),
)

fs.writeFileSync(

    path.join(
        reportsDirectory,
        'task_priority_predictions.json',
    ),

    JSON.stringify(results, null, 4),
)

console.log('\nReports saved:', reportsDirectory)

if (metrics.failed > 0) {

    process.exitCode = 1
}