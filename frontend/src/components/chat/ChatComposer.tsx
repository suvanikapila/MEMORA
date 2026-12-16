import {
    useEffect,
    useRef,
    useState,
} from 'react'

import {
    ArrowUp,
    Square,
    ShieldCheck,
    AlertCircle,
} from 'lucide-react'

import { getChatMode } from '../../lib/chatUtils'

import type { ChatMode } from '../../types/chat'


interface ChatComposerProps {

    mode: ChatMode

    isSending: boolean

    allowExternalProcessing: boolean

    onConsentChange: (allowed: boolean) => void

    onSend: (message: string) => void

    onStop: () => void

    error?: string | null

    suggestedPrompt?: {
        text: string
        id: number
    } | null
}


export default function ChatComposer({

    mode,

    isSending,

    allowExternalProcessing,

    onConsentChange,

    onSend,

    onStop,

    error,

    suggestedPrompt,

}: ChatComposerProps) {

    const [message, setMessage] = useState('')

    const textareaRef =
        useRef<HTMLTextAreaElement>(null)

    const configuration = getChatMode(mode)


    // POPULATE SUGGESTED PROMPT

    useEffect(() => {

        if (!suggestedPrompt) return

        setMessage(
            suggestedPrompt.text.slice(
                0,
                configuration.maxLength
            )
        )

        textareaRef.current?.focus()

    }, [
        suggestedPrompt,
        configuration.maxLength,
    ])


    // VALIDATE MESSAGE

    const canSend =
        message.trim().length > 0 &&
        message.length <= configuration.maxLength &&
        allowExternalProcessing &&
        !isSending


    // AUTOMATICALLY RESIZE TEXTAREA

    useEffect(() => {

        const textarea = textareaRef.current

        if (!textarea) return

        textarea.style.height = 'auto'

        textarea.style.height =
            `${Math.min(
                textarea.scrollHeight,
                180
            )}px`

    }, [message])


    // SEND MESSAGE

    function handleSend() {

        if (!canSend) return

        onSend(message.trim())

        setMessage('')
    }


    return (

        <div className="space-y-3">

            {/* ERROR MESSAGE */}

            {error && (

                <div
                    role="alert"
                    className="flex items-start gap-2
                    rounded-xl border border-[var(--danger)]
                    p-3 text-sm text-[var(--danger)]"
                >

                    <AlertCircle
                        size={18}
                        className="shrink-0"
                    />

                    <span>{error}</span>

                </div>
            )}


            {/* CHAT COMPOSER */}

            <form
                onSubmit={(event) => {

                    event.preventDefault()

                    handleSend()
                }}

                className="memora-card overflow-hidden p-4"
            >

                {/* MESSAGE INPUT */}

                <textarea

                    ref={textareaRef}

                    value={message}

                    onChange={(event) =>
                        setMessage(event.target.value)
                    }

                    onKeyDown={(event) => {

                        if (
                            event.key === 'Enter' &&
                            !event.shiftKey &&
                            !event.nativeEvent.isComposing
                        ) {

                            event.preventDefault()

                            handleSend()
                        }
                    }}

                    placeholder={configuration.placeholder}

                    maxLength={configuration.maxLength}

                    rows={2}

                    aria-label="Message MEMORA"

                    className="w-full resize-none
                    bg-transparent text-[15px]
                    leading-relaxed outline-none
                    placeholder:opacity-60"
                />


                {/* COMPOSER TOOLBAR */}

                <div className="mt-3 flex flex-wrap
                    items-center justify-between gap-3">


                    {/* SESSION-BASED AI CONSENT */}

                    <label
                        className={`flex items-center gap-2
                        rounded-lg px-2 py-1.5 text-xs
                        ${isSending
                                ? 'cursor-not-allowed opacity-60'
                                : 'cursor-pointer'
                            }`}
                    >

                        <input

                            type="checkbox"

                            checked={allowExternalProcessing}

                            disabled={isSending}

                            onChange={(event) =>
                                onConsentChange(
                                    event.target.checked
                                )
                            }

                            aria-describedby="ai-consent-description"

                            className="h-4 w-4
                            accent-[#164a41]"
                        />

                        <ShieldCheck
                            size={16}
                            className={
                                allowExternalProcessing
                                    ? 'text-[var(--success)]'
                                    : 'opacity-60'
                            }
                        />

                        <span>

                            {allowExternalProcessing
                                ? 'External AI enabled for this session'
                                : 'Allow external AI for this session'
                            }

                        </span>

                    </label>


                    {/* MESSAGE CONTROLS */}

                    <div className="flex items-center gap-3">


                        {/* CHARACTER COUNTER */}

                        <span className="text-xs opacity-60">

                            {message.length}/
                            {configuration.maxLength}

                        </span>


                        {/* STOP OR SEND BUTTON */}

                        {isSending ? (

                            <button

                                type="button"

                                onClick={onStop}

                                aria-label="Stop waiting for response"

                                title="Stop waiting for response"

                                className="flex h-11 w-11
                                items-center justify-center
                                rounded-xl bg-[#164a41]
                                text-white transition-opacity
                                hover:opacity-90"
                            >

                                <Square size={17} />

                            </button>

                        ) : (

                            <button

                                type="submit"

                                disabled={!canSend}

                                aria-label="Send message"

                                title={
                                    !allowExternalProcessing
                                        ? 'Enable external AI processing first'
                                        : 'Send message'
                                }

                                className="flex h-11 w-11
                                items-center justify-center
                                rounded-xl bg-[#164a41]
                                text-white transition-opacity
                                hover:opacity-90
                                disabled:cursor-not-allowed
                                disabled:opacity-40"
                            >

                                <ArrowUp size={21} />

                            </button>
                        )}

                    </div>

                </div>


                {/* CONSENT GUIDANCE */}

                {!allowExternalProcessing && (

                    <div className="mt-3 flex items-start
                        gap-2 rounded-xl
                        bg-[var(--surface-secondary)]
                        px-3 py-2.5 text-xs leading-relaxed">

                        <ShieldCheck
                            size={16}
                            className="mt-0.5 shrink-0"
                        />

                        <p>

                            Enable external AI processing once
                            to ask questions and search your
                            memories during this browser session.

                        </p>

                    </div>

                )}

            </form>


            {/* KEYBOARD SHORTCUT INFORMATION */}

            <p className="hidden text-center
                text-xs opacity-50 sm:block">

                Enter to send · Shift + Enter for a new line

            </p>


            {/* PRIVACY DISCLAIMER */}

            <p
                id="ai-consent-description"
                className="text-center text-xs
                leading-relaxed opacity-60"
            >

                When enabled, MEMORA may send your questions
                and relevant personal information to external
                AI services. Your preference is remembered
                for this browser session. You can disable
                it when no request is in progress.

            </p>

        </div>
    )
}