import {
    Sparkles,
    Brain,
    Search,
    Plus,
} from 'lucide-react'

import { CHAT_MODES } from '../../lib/chatUtils'
import type { ChatMode } from '../../types/chat'

interface ChatHeaderProps {
    mode: ChatMode
    isSending: boolean
    onModeChange: (mode: ChatMode) => void
    onNewConversation: () => void
}

const modeIcons = {
    agent: Sparkles,
    rag: Brain,
    semantic: Search,
}

export default function ChatHeader({
    mode,
    isSending,
    onModeChange,
    onNewConversation,
}: ChatHeaderProps) {

    return (
        <header className="space-y-5">

            <div className="flex flex-wrap items-center
                justify-between gap-4">

                <div>
                    <p className="memora-label mb-2">
                        PERSONAL INTELLIGENCE
                    </p>

                    <h1 className="memora-heading text-3xl
                        sm:text-4xl">
                        Ask MEMORA
                    </h1>

                    <p className="mt-2 text-sm opacity-70">
                        Remember more. Think clearly. Act confidently.
                    </p>
                </div>

                <button
                    type="button"
                    disabled={isSending}
                    onClick={onNewConversation}
                    className="flex items-center gap-2 rounded-xl
                    bg-[#164a41] px-4 py-3 text-sm font-semibold
                    text-white disabled:opacity-50"
                >
                    <Plus size={18} />
                    New chat
                </button>

            </div>

            <div
                role="group"
                aria-label="Intelligence mode"
                className="flex flex-wrap gap-2"
            >

                {CHAT_MODES.map((item) => {

                    const Icon = modeIcons[item.value]
                    const active = mode === item.value

                    return (
                        <button
                            key={item.value}
                            type="button"
                            disabled={isSending}
                            aria-pressed={active}
                            onClick={() =>
                                onModeChange(item.value)
                            }
                            className={`flex items-center gap-2
                                rounded-xl border px-4 py-3
                                text-sm font-medium transition-colors
                                disabled:opacity-50
                                ${active
                                    ? 'border-[#164a41] bg-[#164a41] text-white'
                                    : 'border-[var(--border)] bg-[var(--surface)]'
                                }`}
                        >
                            <Icon size={17} />
                            {item.label}
                        </button>
                    )
                })}

            </div>

            <p className="text-xs opacity-65">
                {CHAT_MODES.find(
                    (item) => item.value === mode
                )?.description}
            </p>

        </header>
    )
}