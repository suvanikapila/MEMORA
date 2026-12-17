import {
    ListTodo,
    Bell,
} from 'lucide-react'

import { useSearchParams } from 'react-router-dom'

import TasksPage from './TasksPage'

import RemindersPage from './RemindersPage'


type ProductivityView =
    | 'tasks'
    | 'reminders'


export default function ProductivityPage() {

    const [searchParams, setSearchParams] =
        useSearchParams()

    const view: ProductivityView =
        searchParams.get('view') === 'reminders'

            ? 'reminders'

            : 'tasks'


    function changeView(
        nextView: ProductivityView
    ) {

        const params =
            new URLSearchParams(searchParams)

        params.set('view', nextView)

        setSearchParams(params)
    }


    return (

        <div className="mx-auto w-full
            max-w-6xl space-y-6">

            <nav
                aria-label="Productivity workspace"
                className="flex flex-wrap gap-2
                    border-b border-[var(--border)]
                    pb-4"
            >

                <button
                    type="button"
                    aria-pressed={view === 'tasks'}
                    onClick={() => changeView('tasks')}
                    className={`flex items-center
                        gap-2 rounded-xl px-5 py-3
                        text-sm font-semibold
                        ${view === 'tasks'

                            ? 'bg-[#164a41] text-white'

                            : 'bg-[var(--surface-secondary)]'
                        }`}
                >

                    <ListTodo size={18} />

                    Tasks

                </button>


                <button
                    type="button"
                    aria-pressed={view === 'reminders'}
                    onClick={() => changeView('reminders')}
                    className={`flex items-center
                        gap-2 rounded-xl px-5 py-3
                        text-sm font-semibold
                        ${view === 'reminders'

                            ? 'bg-[#164a41] text-white'

                            : 'bg-[var(--surface-secondary)]'
                        }`}
                >

                    <Bell size={18} />

                    Reminders

                </button>

            </nav>


            {view === 'tasks'

                ? <TasksPage />

                : <RemindersPage />

            }

        </div>
    )
}