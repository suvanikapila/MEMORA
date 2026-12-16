import {
    Sparkles,
    Mail,
    CalendarDays,
    Brain,
    Bell,
    FileText,
    Search,
    ListTodo,
    GraduationCap,
} from 'lucide-react'

import { motion } from 'motion/react'

import type { ChatMode } from '../../types/chat'


interface ChatWelcomeProps {
    mode: ChatMode
    displayName?: string
    onPromptSelect: (prompt: string) => void
    disabled?: boolean
}


const prompts = {

    agent: [

        {
            icon: CalendarDays,
            title: 'Plan a meeting',
            description: 'Create a calendar event',
            prompt: 'Help me schedule a meeting tomorrow.',
        },

        {
            icon: Bell,
            title: 'Set a reminder',
            description: 'Remember something important',
            prompt: 'Remind me to review my tasks tomorrow at 9 AM.',
        },

        {
            icon: ListTodo,
            title: 'Create a task',
            description: 'Turn thoughts into actions',
            prompt: 'Create a task to review my project documentation.',
        },

        {
            icon: Brain,
            title: 'Recall information',
            description: 'Explore your personal memory',
            prompt: 'What information have I saved about my projects?',
        },
    ],


    rag: [

        {
            icon: Mail,
            title: 'Recall emails',
            description: 'Find relevant email information',
            prompt: 'What important deadlines are mentioned in my emails?',
        },

        {
            icon: GraduationCap,
            title: 'Academic information',
            description: 'Recall your learning material',
            prompt: 'What academic information have I saved?',
        },

        {
            icon: FileText,
            title: 'Explore documents',
            description: 'Ask about saved documents',
            prompt: 'What are the key points in my saved documents?',
        },

        {
            icon: CalendarDays,
            title: 'Recall commitments',
            description: 'Find important dates',
            prompt: 'What upcoming commitments are mentioned in my memories?',
        },
    ],


    semantic: [

        {
            icon: GraduationCap,
            title: 'Career opportunities',
            description: 'Find related information',
            prompt: 'Internships and job opportunities',
        },

        {
            icon: CalendarDays,
            title: 'Important meetings',
            description: 'Discover relevant commitments',
            prompt: 'Meetings appointments and deadlines',
        },

        {
            icon: Brain,
            title: 'Project information',
            description: 'Search technical memories',
            prompt: 'Project development and technical documentation',
        },

        {
            icon: Search,
            title: 'Personal commitments',
            description: 'Find personal information',
            prompt: 'Personal plans reminders and commitments',
        },
    ],
}


export default function ChatWelcome({
    mode,
    displayName,
    onPromptSelect,
    disabled = false,
}: ChatWelcomeProps) {

    const firstName =
        displayName?.trim().split(/\s+/)[0]


    return (

        <motion.div
            key={mode}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="mx-auto w-full max-w-3xl py-8"
        >

            <div className="mb-9 text-center">

                <div className="mx-auto mb-6 flex h-20 w-20
                    items-center justify-center rounded-[28px]
                    bg-[#164a41] text-[#d5e88b]">

                    <Sparkles size={36} />

                </div>


                <p className="memora-label mb-3">

                    YOUR PERSONAL INTELLIGENCE

                </p>


                <h2 className="text-3xl font-bold
                    tracking-tight sm:text-4xl">

                    {firstName
                        ? `What's on your mind, ${firstName}?`
                        : "What's on your mind?"}

                </h2>


                <p className="mx-auto mt-4 max-w-lg
                    text-sm leading-relaxed opacity-70">

                    {mode === 'agent' &&
                        'Ask questions, recall information and turn your thoughts into meaningful actions.'}

                    {mode === 'rag' &&
                        'Get answers grounded in relevant information from your personal memory.'}

                    {mode === 'semantic' &&
                        'Discover related memories through meaning rather than exact keyword matches.'}

                </p>

            </div>


            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">

                {prompts[mode].map((item) => {

                    const Icon = item.icon

                    return (

                        <button
                            key={item.title}
                            type="button"
                            disabled={disabled}
                            onClick={() =>
                                onPromptSelect(item.prompt)
                            }
                            className="memora-card memora-interactive
                            flex items-start gap-4 p-4 text-left
                            disabled:opacity-50"
                        >

                            <div className="flex h-11 w-11 shrink-0
                                items-center justify-center rounded-xl
                                bg-[#d5e88b] text-[#164a41]">

                                <Icon size={21} />

                            </div>


                            <div>

                                <h3 className="text-sm font-semibold">

                                    {item.title}

                                </h3>


                                <p className="mt-1 text-xs opacity-65">

                                    {item.description}

                                </p>

                            </div>

                        </button>
                    )
                })}

            </div>

        </motion.div>
    )
}