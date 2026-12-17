import { Link } from 'react-router-dom'

import {
    CalendarDays,
    ListTodo,
    Bell,
    ClockAlert,
    Plus,
    AlertCircle,
    RefreshCw,
    Sparkles,
    ArrowRight,
} from 'lucide-react'

import { useAuth } from '../context/AuthContext'
import { useBriefing } from '../hooks/useBriefing'

import CompleteProfile from '../components/auth/CompleteProfile'

import BriefingHero from '../components/dashboard/BriefingHero'
import StatCard from '../components/dashboard/StatCard'
import RecentMemories from '../components/dashboard/RecentMemories'
import UpcomingCommitments from '../components/dashboard/UpcomingCommitments'
import AskMemoraCard from '../components/dashboard/AskMemoraCard'
import DailyFocus from '../components/dashboard/DailyFocus'

import Button from '../components/ui/Button'

import { getApiError } from '../services/api'


function getGreeting() {

    const hour = Number(

        new Intl.DateTimeFormat('en-GB', {

            hour: 'numeric',

            hourCycle: 'h23',

            timeZone: 'Asia/Kolkata',

        }).format(new Date())
    )

    if (hour < 12) {

        return 'Good morning'
    }

    if (hour < 17) {

        return 'Good afternoon'
    }

    return 'Good evening'
}


export default function DashboardPage() {

    const { user } = useAuth()

    const {
        data: briefing,
        isPending,
        isFetching,
        isError,
        error,
        refetch,
    } = useBriefing()


    const fullName =
        user?.full_name?.trim() || ''

    const firstName =
        fullName.split(/\s+/)[0]

    const greeting = getGreeting()


    const today = new Date().toLocaleDateString(
        'en-IN',
        {
            weekday: 'long',
            day: 'numeric',
            month: 'long',
            year: 'numeric',
            timeZone: 'Asia/Kolkata',
        }
    )

    const counts = briefing?.counts


    return (

        <div className="animate-enter space-y-7">

            {/* PERSONALIZED GREETING */}

            <section className="flex flex-wrap
                items-end justify-between gap-5">

                <div>

                    <p className="mb-2 text-xs font-bold
                        text-[var(--text-muted)]">

                        {today}

                    </p>

                    <h1 className="memora-heading
                        break-words text-3xl
                        md:text-4xl xl:text-[42px]">

                        {firstName

                            ? `${greeting}, ${firstName}.`

                            : 'Welcome to MEMORA.'
                        }

                    </h1>

                    <p className="mt-2 text-sm
                        text-[var(--text-secondary)]
                        md:text-base">

                        Here's what matters today.

                    </p>

                </div>

                <Link

                    to="/memories?new=1"

                    className="inline-flex min-h-12
                        items-center gap-2 rounded-2xl
                        bg-[var(--primary)] px-5 py-3
                        text-sm font-extrabold
                        text-[var(--primary-text)]
                        transition-colors
                        hover:bg-[var(--primary-hover)]"
                >

                    <Plus size={20} />

                    Capture a memory

                </Link>

            </section>


            {/* PROFILE COMPLETION */}

            {!fullName && <CompleteProfile />}


            {/* BRIEFING */}

            <BriefingHero

                briefing={briefing}

                refreshing={isFetching}

                onRefresh={() => {

                    void refetch()
                }}

            />


            {/* API ERROR STATE */}

            {isError && (

                <div

                    role="alert"

                    className="flex flex-wrap
                        items-center gap-4 rounded-2xl
                        border border-[var(--danger)]
                        bg-[var(--surface)] p-5"
                >

                    <AlertCircle

                        size={25}

                        className="shrink-0
                            text-[var(--danger)]"

                    />

                    <div className="min-w-0 flex-1">

                        <p className="text-sm
                            font-extrabold">

                            Unable to refresh your briefing.

                        </p>

                        <p className="mt-1 text-xs
                            text-[var(--text-secondary)]">

                            {getApiError(error)}

                        </p>

                        {briefing && (

                            <p className="mt-1 text-xs
                                text-[var(--text-muted)]">

                                Showing your last available
                                briefing.

                            </p>

                        )}

                    </div>

                    <Button

                        variant="outline"

                        loading={isFetching}

                        onClick={() => {

                            void refetch()
                        }}
                    >

                        <RefreshCw size={16} />

                        Try again

                    </Button>

                </div>

            )}


            {/* STATISTICS */}

            <section

                aria-label="Daily overview statistics"

                className="grid grid-cols-2 gap-3
                    md:gap-4 xl:grid-cols-4"
            >

                <StatCard

                    label="Today's meetings"

                    value={counts?.today_meetings}

                    description="Calendar commitments"

                    icon={CalendarDays}

                    tone="lime"

                    to="/calendar"

                />

                <StatCard

                    label="Open tasks"

                    value={counts?.open_tasks}

                    description="Due within 7 days or undated"

                    icon={ListTodo}

                    tone="champagne"

                    to="/reminders?view=tasks"

                />

                <StatCard

                    label="Active reminders"

                    value={counts?.active_reminders}

                    description="In your briefing window"

                    icon={Bell}

                    to="/reminders?view=reminders"

                />

                <StatCard

                    label="Overdue tasks"

                    value={counts?.overdue_tasks}

                    description="Need your attention"

                    icon={ClockAlert}

                    tone={

                        counts?.overdue_tasks

                            ? 'coral'

                            : 'default'
                    }

                    to="/reminders?view=tasks"

                />

            </section>


            {/* PENDING CONFIRMATIONS */}

            {Boolean(counts?.pending_reminders) && (

                <Link

                    to="/reminders?view=reminders"

                    className="flex flex-wrap
                        items-center gap-4 rounded-2xl
                        border border-[var(--border)]
                        bg-[var(--surface)] p-5
                        transition-colors
                        hover:bg-[var(--surface-hover)]"
                >

                    <div className="flex h-12 w-12
                        shrink-0 items-center
                        justify-center rounded-2xl
                        bg-[#E9CBA7] text-[#164A41]">

                        <Sparkles size={24} />

                    </div>

                    <div className="min-w-0 flex-1">

                        <p className="text-sm
                            font-extrabold">

                            {counts?.pending_reminders}
                            {' '}reminders awaiting confirmation

                        </p>

                        <p className="mt-1 text-xs
                            text-[var(--text-secondary)]">

                            Review suggested reminders
                            before activating them.

                        </p>

                    </div>

                    <ArrowRight

                        size={20}

                        className="text-[var(--primary)]"

                    />

                </Link>

            )}


            {/* MAIN DASHBOARD GRID */}

            <div className="grid items-start gap-6
                xl:grid-cols-[1.45fr_1fr]">


                {/* LEFT COLUMN */}

                <div className="min-w-0 space-y-6">

                    {/* INTELLIGENT DAILY FOCUS */}

                    {briefing && (

                        <DailyFocus

                            briefing={briefing}

                        />

                    )}


                    {/* RECENT MEMORIES */}

                    {(briefing || !isError) && (

                        <RecentMemories

                            memories={
                                briefing?.recent_information
                                || []
                            }

                            loading={isPending}

                        />

                    )}


                    {/* UPCOMING COMMITMENTS */}

                    {(briefing || !isError) && (

                        <UpcomingCommitments

                            briefing={briefing}

                            loading={isPending}

                        />

                    )}

                </div>


                {/* RIGHT COLUMN */}

                <div className="min-w-0 space-y-6">

                    <AskMemoraCard />


                    <section className="memora-card p-6">

                        <p className="memora-label">

                            Your memory ecosystem

                        </p>

                        <h2 className="mt-3 text-xl">

                            Bring everything together.

                        </h2>

                        <p className="mt-3 text-sm
                            text-[var(--text-secondary)]">

                            Connect your email, calendar
                            and tasks to keep important
                            information within reach.

                        </p>

                        <Link

                            to="/integrations"

                            className="mt-5 inline-flex
                                items-center gap-2 text-sm
                                font-extrabold
                                text-[var(--primary)]
                                hover:underline"
                        >

                            Manage integrations

                            <ArrowRight size={17} />

                        </Link>

                    </section>

                </div>

            </div>


            {/* FOOTER */}

            <footer className="flex flex-wrap
                items-center justify-between gap-3
                border-t border-[var(--border)]
                py-5 text-xs
                text-[var(--text-muted)]">

                <span>

                    MEMORA — Remember more. Worry less.

                </span>

                <span>

                    Your personal intelligence workspace.

                </span>

            </footer>

        </div>
    )
}