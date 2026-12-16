import { motion } from 'motion/react'

import {
    Sparkles,
    LoaderCircle,
} from 'lucide-react'

import type {
    ChatMode,
} from '../../types/chat'


interface TypingIndicatorProps {

    mode: ChatMode

    preview?: string
}


const processingMessages: Record<ChatMode, string> = {

    agent: 'Processing your request...',

    rag: 'Searching your memories and preparing an answer...',

    semantic: 'Finding semantically relevant memories...',
}


export default function TypingIndicator({

    mode,

    preview,

}: TypingIndicatorProps) {

    const hasPreview = Boolean(
        preview?.trim()
    )


    return (

        <div
            aria-busy="true"
            className="flex items-start gap-3 py-4"
        >

            {/* MEMORA AVATAR */}

            <div
                className="flex h-10 w-10 shrink-0
                items-center justify-center rounded-xl
                bg-[#164a41] text-[#d5e88b]"
            >

                <Sparkles size={19} />

            </div>


            {/* LIVE RESPONSE */}

            <div
                className="memora-card min-w-0
                space-y-3 p-4"
            >

                {hasPreview ? (

                    <>

                        <div
                            role="status"
                            className="flex items-center
                            gap-2 text-xs font-medium
                            opacity-65"
                        >

                            <LoaderCircle
                                size={14}
                                className="animate-spin"
                            />

                            Generating response

                        </div>


                        {/* PROVISIONAL GENERATED TEXT */}

                        <p
                            className="whitespace-pre-wrap
                            break-words text-sm
                            leading-relaxed"
                        >

                            {preview}

                            <motion.span

                                aria-hidden="true"

                                className="ml-1 inline-block
                                h-4 w-0.5 align-middle
                                bg-[#8ba879]"

                                animate={{
                                    opacity: [1, 0.2, 1],
                                }}

                                transition={{
                                    duration: 0.9,
                                    repeat: Infinity,
                                }}

                            />

                        </p>

                    </>

                ) : (

                    <>

                        {/* INITIAL PROCESSING */}

                        <p
                            role="status"
                            aria-live="polite"
                            className="text-sm opacity-75"
                        >

                            {processingMessages[mode]}

                        </p>


                        <div
                            aria-hidden="true"
                            className="flex items-center
                            gap-1.5"
                        >

                            {[0, 1, 2].map(index => (

                                <motion.span

                                    key={index}

                                    className="h-2 w-2
                                    rounded-full
                                    bg-[#8ba879]"

                                    animate={{

                                        opacity: [

                                            0.4,

                                            1,

                                            0.4,
                                        ],

                                        y: [0, -4, 0],
                                    }}

                                    transition={{

                                        duration: 0.9,

                                        repeat: Infinity,

                                        delay: index * 0.15,
                                    }}

                                />

                            ))}

                        </div>

                    </>

                )}

            </div>

        </div>
    )
}