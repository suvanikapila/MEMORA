
import { useState } from 'react'

import type { FormEvent } from 'react'

import { useNavigate } from 'react-router-dom'

import {
    Sparkles,
    ArrowRight,
    MessageCircle,
} from 'lucide-react'

import Button from '../ui/Button'

const suggestions = [
    'What do I need to do today?',
    'Summarize my recent memories.',
    'What deadlines are coming up?',
]

export default function AskMemoraCard() {
    const navigate = useNavigate()

    const [question, setQuestion] =
        useState('')

    function openChat(message: string) {
        const text = message.trim()

        if (!text) return

        navigate('/ask', {
            state: {
                initialQuestion: text,
            },
        })
    }

    function handleSubmit(
        event: FormEvent<HTMLFormElement>
    ) {
        event.preventDefault()

        openChat(question)
    }

    return (
        <section className="memora-card relative overflow-hidden p-5 md:p-6">

            <div
                aria-hidden="true"
                className="pointer-events-none absolute -right-10 -top-10 h-40 w-40 rounded-full border-[24px] border-[#D5E88B]/20"
            />

            <div className="relative">

                <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-[#D5E88B] text-[#164A41]">
                    <Sparkles size={25} />
                </div>

                <h2 className="mt-5 text-2xl">
                    Ask MEMORA
                </h2>

                <p className="mt-2 text-sm text-[var(--text-secondary)]">
                    Your memories are more than stored information. Ask questions and discover useful connections.
                </p>

                <form
                    onSubmit={handleSubmit}
                    className="mt-5 space-y-3"
                >
                    <textarea
                        value={question}
                        onChange={(event) =>
                            setQuestion(event.target.value)
                        }
                        aria-label="Ask MEMORA a question"
                        placeholder="What would you like to remember?"
                        maxLength={1000}
                        rows={3}
                        className="w-full resize-none rounded-2xl border border-[var(--border)] bg-[var(--background)] p-4 text-sm placeholder:text-[var(--text-muted)]"
                    />

                    <Button
                        type="submit"
                        className="w-full"
                        disabled={!question.trim()}
                    >
                        Start a conversation

                        <ArrowRight size={17} />
                    </Button>
                </form>

                <p className="mb-3 mt-6 text-[10px] font-extrabold uppercase tracking-widest text-[var(--text-muted)]">
                    Try asking
                </p>

                <div className="space-y-2">

                    {suggestions.map((suggestion) => (
                        <button
                            key={suggestion}
                            onClick={() =>
                                openChat(suggestion)
                            }
                            className="flex w-full items-center gap-2 rounded-xl border border-[var(--border)] p-3 text-left text-xs font-semibold transition-colors hover:bg-[var(--surface-hover)]"
                        >
                            <MessageCircle
                                size={15}
                                className="shrink-0 text-[var(--primary)]"
                            />

                            {suggestion}
                        </button>
                    ))}
                </div>
            </div>
        </section>
    )
}
