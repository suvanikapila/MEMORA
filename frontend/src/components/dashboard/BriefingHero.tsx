
import {
    motion,
    useReducedMotion,
} from 'motion/react'

import {
    Sparkles,
    Brain,
    CalendarDays,
    Bell,
    RefreshCw,
    ArrowDown,
} from 'lucide-react'

import type {
    DailyBriefing,
} from '../../types/briefing'

import Button from '../ui/Button'

interface BriefingHeroProps {
    briefing?: DailyBriefing
    refreshing: boolean
    onRefresh: () => void
}

export default function BriefingHero({
    briefing,
    refreshing,
    onRefresh,
}: BriefingHeroProps) {
    const reducedMotion = useReducedMotion()

    return (
        <section className="relative isolate overflow-hidden rounded-[30px] bg-[#164A41] p-7 text-[#F8F5EE] md:p-10">

            <div className="relative z-10 max-w-2xl lg:max-w-[68%]">

                <div className="mb-5 flex items-center gap-2 text-xs font-extrabold uppercase tracking-[0.16em] text-[#D5E88B]">
                    <Sparkles size={17} />

                    Your daily briefing
                </div>

                <h2 className="max-w-xl text-3xl font-extrabold leading-tight tracking-[-0.045em] md:text-4xl">
                    A clearer day starts here.
                </h2>

                <p className="mt-4 max-w-xl text-sm leading-relaxed text-[#D1E2D8] md:text-base">
                    {briefing?.summary ||
                        'Your commitments, memories and priorities, brought together in one place.'}
                </p>

                <div className="mt-7 flex flex-wrap gap-3">

                    <Button
                        variant="secondary"
                        onClick={() =>
                            document
                                .getElementById('commitments')
                                ?.scrollIntoView({
                                    behavior: reducedMotion
                                        ? 'auto'
                                        : 'smooth',
                                    block: 'start',
                                })
                        }
                    >
                        Explore your day

                        <ArrowDown size={16} />
                    </Button>

                    <button
                        onClick={onRefresh}
                        disabled={refreshing}
                        className="inline-flex items-center gap-2 rounded-xl border border-white/20 px-4 py-2.5 text-sm font-bold transition-colors hover:bg-white/10 disabled:opacity-50"
                    >
                        <RefreshCw
                            size={16}
                            className={
                                refreshing
                                    ? 'animate-spin'
                                    : ''
                            }
                        />

                        Refresh
                    </button>
                </div>

                {briefing && (
                    <p className="mt-5 text-xs text-[#AAC8B8]">
                        Updated at {
                            new Date(
                                briefing.generated_at
                            ).toLocaleTimeString('en-IN', {
                                hour: 'numeric',
                                minute: '2-digit',
                                timeZone: briefing.timezone,
                            })
                        }
                    </p>
                )}
            </div>

            {/* ORBITAL MEMORY GRAPHIC */}

            <div
                aria-hidden="true"
                className="absolute right-5 top-1/2 hidden h-64 w-64 -translate-y-1/2 items-center justify-center xl:flex"
            >
                {[90, 140, 190, 240].map((size) => (
                    <div
                        key={size}
                        className="absolute rounded-full border border-[#D5E88B]/25"
                        style={{
                            width: size,
                            height: size,
                        }}
                    />
                ))}

                <motion.div
                    animate={
                        reducedMotion
                            ? undefined
                            : { rotate: 360 }
                    }
                    transition={{
                        duration: 40,
                        repeat: Infinity,
                        ease: 'linear',
                    }}
                    className="absolute h-52 w-52"
                >
                    <span className="absolute -top-2 left-1/2 h-4 w-4 rounded-full bg-[#E87858]" />

                    <span className="absolute bottom-5 right-1 h-3 w-3 rounded-full bg-[#E9CBA7]" />

                    <span className="absolute left-0 top-1/2 h-3 w-3 rounded-full bg-[#D5E88B]" />
                </motion.div>

                <motion.div
                    animate={
                        reducedMotion
                            ? undefined
                            : { y: [0, -6, 0] }
                    }
                    transition={{
                        duration: 4,
                        repeat: Infinity,
                        ease: 'easeInOut',
                    }}
                    className="z-10 flex h-24 w-24 items-center justify-center rounded-[30px] bg-[#D5E88B] text-[#164A41]"
                >
                    <Brain
                        size={44}
                        strokeWidth={1.5}
                    />
                </motion.div>

                <div className="absolute right-0 top-8 flex h-11 w-11 items-center justify-center rounded-2xl bg-[#E9CBA7] text-[#164A41]">
                    <CalendarDays size={22} />
                </div>

                <div className="absolute bottom-4 left-0 flex h-11 w-11 items-center justify-center rounded-2xl bg-[#E87858] text-[#202824]">
                    <Bell size={22} />
                </div>
            </div>
        </section>
    )
}
