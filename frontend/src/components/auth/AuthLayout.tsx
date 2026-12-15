
import type { ReactNode } from 'react'

import { motion, useReducedMotion } from 'motion/react'

import {
    Brain,
    Sparkles,
    CalendarDays,
    ShieldCheck,
} from 'lucide-react'

import Logo from '../shared/Logo'
import ThemeSwitcher from '../shared/ThemeSwitcher'

export default function AuthLayout({
    children,
}: {
    children: ReactNode
}) {
    const reducedMotion = useReducedMotion()

    return (
        <main className="grid min-h-screen lg:grid-cols-[1fr_1fr]">

            {/* BRAND PANEL */}

            <aside className="relative m-4 hidden overflow-hidden rounded-[36px] bg-[#164A41] p-10 text-[#F8F5EE] lg:flex lg:flex-col xl:p-14">

                <Logo size={48} inverted />

                <div className="relative flex flex-1 flex-col justify-center py-10">

                    <div className="relative mx-auto mb-12 flex h-64 w-64 items-center justify-center">

                        {[96, 144, 192, 240].map((size) => (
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
                                duration: 35,
                                repeat: Infinity,
                                ease: 'linear',
                            }}
                            className="absolute h-52 w-52"
                            aria-hidden="true"
                        >
                            <div className="absolute -top-2 left-1/2 h-5 w-5 rounded-full bg-[#E87858]" />

                            <div className="absolute bottom-5 right-1 h-4 w-4 rounded-full bg-[#E9CBA7]" />

                            <div className="absolute left-0 top-1/2 h-3 w-3 rounded-full bg-[#D5E88B]" />
                        </motion.div>

                        <motion.div
                            animate={
                                reducedMotion
                                    ? undefined
                                    : { y: [0, -7, 0] }
                            }
                            transition={{
                                duration: 4,
                                repeat: Infinity,
                                ease: 'easeInOut',
                            }}
                            className="z-10 flex h-24 w-24 items-center justify-center rounded-[30px] bg-[#D5E88B] text-[#164A41]"
                        >
                            <Brain size={45} strokeWidth={1.5} />
                        </motion.div>

                        <div className="absolute right-0 top-7 flex h-12 w-12 items-center justify-center rounded-2xl bg-[#E9CBA7] text-[#164A41] shadow-xl">
                            <CalendarDays size={22} />
                        </div>

                        <div className="absolute bottom-4 left-0 flex h-12 w-12 items-center justify-center rounded-2xl bg-[#E87858] text-[#202824] shadow-xl">
                            <Sparkles size={22} />
                        </div>
                    </div>

                    <div className="max-w-lg">
                        <p className="mb-5 text-xs font-extrabold uppercase tracking-[0.2em] text-[#D5E88B]">
                            Your intelligent memory
                        </p>

                        <h1 className="text-5xl font-extrabold leading-[1.12] tracking-[-0.055em] xl:text-6xl">
                            Make room for
                            <span className="block text-[#D5E88B]">
                                what matters.
                            </span>
                        </h1>

                        <p className="mt-6 max-w-md text-base leading-relaxed text-[#C9DCD1]">
                            From your first assignment to your next
                            big decision, MEMORA helps you remember,
                            organize and stay one step ahead.
                        </p>
                    </div>
                </div>

                <div className="flex items-center justify-between border-t border-white/15 pt-6">
                    <span className="text-sm text-[#D5E88B]">
                        Remember more. Worry less.
                    </span>

                    <Sparkles size={20} />
                </div>
            </aside>

            {/* AUTHENTICATION PANEL */}

            <section className="flex min-w-0 flex-col px-6 py-6 md:px-12">

                <header className="flex items-center justify-between lg:justify-end">
                    <div className="lg:hidden">
                        <Logo size={38} />
                    </div>

                    <ThemeSwitcher />
                </header>

                <div className="flex flex-1 items-center justify-center py-12">
                    <motion.div
                        initial={
                            reducedMotion
                                ? false
                                : { opacity: 0, y: 15 }
                        }
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.35 }}
                        className="w-full max-w-[420px]"
                    >
                        {children}
                    </motion.div>
                </div>

                <footer className="flex items-center justify-center gap-2 text-xs font-medium text-[var(--text-muted)]">
                    <ShieldCheck size={17} />

                    Your memories belong to you.
                </footer>
            </section>
        </main>
    )
}
