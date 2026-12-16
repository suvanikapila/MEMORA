import { useState } from 'react'

import {
    Plus,
    Search,
    Sparkles,
    Brain,
    MessageSquare,
    Pencil,
    Trash2,
    RefreshCw,
    LoaderCircle,
    PanelLeftClose,
    History,
    Check,
    X,
} from 'lucide-react'

import { getApiError } from '../../services/api'

import type {
    ServerConversation,
} from '../../types/conversation'


interface ConversationSidebarProps {

    conversations: ServerConversation[]

    activeId: string | null

    isLoading: boolean

    isRefreshing: boolean

    isMutating: boolean

    disabled: boolean

    error?: string | null

    onSelect: (id: string) => void

    onNew: () => void

    onRename: (
        id: string,
        title: string
    ) => Promise<unknown>

    onDelete: (id: string) => Promise<unknown>

    onRefresh: () => void

    onClose: () => void
}


const modeIcons = {
    agent: Sparkles,
    rag: Brain,
    semantic: Search,
}


const modeLabels = {
    agent: 'AI Assistant',
    rag: 'Ask My Memories',
    semantic: 'Semantic Search',
}


const GROUPS = [
    'Today',
    'Yesterday',
    'Previous 7 Days',
    'Older',
] as const


type ConversationGroup = typeof GROUPS[number]


function getDateGroup(
    timestamp: string
): ConversationGroup {

    const now = new Date()

    const date = new Date(timestamp)

    if (Number.isNaN(date.getTime())) {
        return 'Older'
    }

    const today = Date.UTC(
        now.getFullYear(),
        now.getMonth(),
        now.getDate()
    )

    const conversationDay = Date.UTC(
        date.getFullYear(),
        date.getMonth(),
        date.getDate()
    )

    const difference = Math.floor(
        (today - conversationDay) / 86_400_000
    )

    if (difference <= 0) return 'Today'

    if (difference === 1) return 'Yesterday'

    if (difference <= 7) return 'Previous 7 Days'

    return 'Older'
}


export default function ConversationSidebar({

    conversations,

    activeId,

    isLoading,

    isRefreshing,

    isMutating,

    disabled,

    error,

    onSelect,

    onNew,

    onRename,

    onDelete,

    onRefresh,

    onClose,

}: ConversationSidebarProps) {


    // LOCAL STATE

    const [search, setSearch] = useState('')

    const [editingId, setEditingId] =
        useState<string | null>(null)

    const [title, setTitle] = useState('')

    const [actionError, setActionError] =
        useState<string | null>(null)


    const blocked = disabled || isMutating


    // SEARCH AND SORT

    const filtered = [...conversations]

        .filter(item =>
            item.title.toLowerCase().includes(
                search.trim().toLowerCase()
            )
        )

        .sort(
            (a, b) =>
                new Date(b.updated_at).getTime() -
                new Date(a.updated_at).getTime()
        )


    // START RENAME

    function startRename(
        conversation: ServerConversation
    ) {

        setActionError(null)

        setEditingId(conversation.conversation_id)

        setTitle(conversation.title)
    }


    // CANCEL RENAME

    function cancelRename() {

        setEditingId(null)

        setTitle('')
    }


    // SAVE CONVERSATION TITLE

    async function saveRename() {

        const nextTitle = title.trim()

        if (
            !editingId ||
            !nextTitle ||
            blocked
        ) return

        try {

            setActionError(null)

            await onRename(
                editingId,
                nextTitle
            )

            cancelRename()

        } catch (requestError) {

            setActionError(
                getApiError(requestError)
            )
        }
    }


    // DELETE CONVERSATION

    async function handleDelete(
        conversation: ServerConversation
    ) {

        if (blocked) return

        const confirmed = window.confirm(

            `Delete "${conversation.title}"?\n\n` +

            'This permanently deletes the conversation ' +

            'and its messages. Saved memories and existing ' +

            'actions will not be deleted or cancelled.'
        )

        if (!confirmed) return

        try {

            setActionError(null)

            await onDelete(
                conversation.conversation_id
            )

            if (
                editingId === conversation.conversation_id
            ) {

                cancelRename()
            }

        } catch (requestError) {

            setActionError(
                getApiError(requestError)
            )
        }
    }


    return (

        <aside

            aria-label="Conversation history"

            className="flex min-w-0 flex-col gap-4
                rounded-2xl border border-[var(--border)]
                bg-[var(--surface)] p-3"
        >


            {/* SIDEBAR HEADER */}

            <div className="flex items-center
                justify-between gap-2 px-1">

                <div className="flex items-center gap-2">

                    <History size={18} />

                    <span className="text-sm font-bold">

                        Chat history

                    </span>

                </div>

                <div className="flex items-center gap-1">

                    <button

                        type="button"

                        title="Refresh history"

                        aria-label="Refresh history"

                        disabled={
                            isRefreshing || blocked
                        }

                        onClick={onRefresh}

                        className="rounded-lg p-2
                            hover:bg-[var(--surface-hover)]
                            disabled:opacity-50"
                    >

                        <RefreshCw

                            size={15}

                            className={
                                isRefreshing
                                    ? 'animate-spin'
                                    : ''
                            }

                        />

                    </button>


                    <button

                        type="button"

                        title="Collapse history"

                        aria-label="Collapse history"

                        onClick={onClose}

                        className="rounded-lg p-2
                            hover:bg-[var(--surface-hover)]"
                    >

                        <PanelLeftClose size={17} />

                    </button>

                </div>

            </div>


            {/* NEW CHAT BUTTON */}

            <button

                type="button"

                disabled={blocked}

                onClick={onNew}

                className="flex items-center justify-center
                    gap-2 rounded-xl bg-[var(--primary)]
                    px-4 py-3 text-sm font-semibold
                    text-[var(--primary-text)]
                    transition-opacity disabled:opacity-50"
            >

                <Plus size={17} />

                New chat

            </button>


            {/* SEARCH CONVERSATIONS */}

            <div className="flex items-center gap-2
                rounded-xl border border-[var(--border)]
                bg-[var(--background)] px-3 py-2
                transition-colors
                focus-within:border-[var(--primary)]
                focus-within:ring-1
                focus-within:ring-[var(--primary)]">

                <Search

                    size={16}

                    className="shrink-0 opacity-60"

                />

                <input

                    type="search"

                    aria-label="Search conversations"

                    placeholder="Search chats..."

                    value={search}

                    onChange={event =>
                        setSearch(event.target.value)
                    }

                    className="w-full min-w-0
                        !border-0 !bg-transparent
                        !p-0 text-xs
                        !outline-none !shadow-none
                        !ring-0
                        focus:!outline-none
                        focus:!ring-0
                        focus-visible:!outline-none"

                />

                {search && (

                    <button

                        type="button"

                        aria-label="Clear search"

                        title="Clear search"

                        onClick={() => setSearch('')}

                        className="shrink-0 rounded-md
                            p-1 opacity-60
                            hover:opacity-100"
                    >

                        <X size={14} />

                    </button>
                )}

            </div>


            {/* ERROR MESSAGES */}

            {(error || actionError) && (

                <div

                    role="alert"

                    className="rounded-lg border
                        border-[var(--border)] p-3
                        text-xs text-[var(--danger)]"
                >

                    {actionError || error}

                </div>
            )}


            {/* CONVERSATION LIST */}

            <div className="max-h-[55dvh]
                space-y-5 overflow-y-auto pr-1
                xl:max-h-[65dvh]">

                {isLoading ? (

                    <div className="flex items-center
                        justify-center gap-2 py-8
                        text-xs opacity-70">

                        <LoaderCircle

                            size={17}

                            className="animate-spin"

                        />

                        Loading history...

                    </div>

                ) : filtered.length === 0 ? (

                    <div className="space-y-2 py-8
                        text-center text-xs opacity-65">

                        <MessageSquare

                            size={24}

                            className="mx-auto"

                        />

                        <p>

                            {search.trim()

                                ? 'No matching conversations.'

                                : 'Your saved chats will appear here.'
                            }

                        </p>

                    </div>

                ) : (

                    GROUPS.map(group => {

                        const items = filtered.filter(

                            item =>

                                getDateGroup(
                                    item.updated_at
                                ) === group
                        )

                        if (!items.length) return null

                        return (

                            <section

                                key={group}

                                className="space-y-1"
                            >

                                {/* DATE GROUP LABEL */}

                                <p className="px-2 pb-2
                                    text-[10px] font-bold
                                    uppercase tracking-wider
                                    text-[var(--text-muted)]">

                                    {group}

                                </p>


                                {/* GROUP CONVERSATIONS */}

                                {items.map(item => {

                                    const id =
                                        item.conversation_id

                                    const active =
                                        id === activeId

                                    const Icon =
                                        modeIcons[item.mode]

                                    const editing =
                                        editingId === id


                                    return (

                                        <div

                                            key={id}

                                            className={`rounded-xl
                                                border p-1
                                                transition-colors

                                                ${active

                                                    ? 'border-[var(--primary)] bg-[var(--surface-secondary)]'

                                                    : 'border-transparent hover:bg-[var(--surface-hover)]'
                                                }`}
                                        >

                                            {editing ? (

                                                /* RENAME FORM */

                                                <form

                                                    onSubmit={event => {

                                                        event.preventDefault()

                                                        void saveRename()
                                                    }}

                                                    className="space-y-2 p-2"
                                                >

                                                    <input

                                                        autoFocus

                                                        aria-label="Conversation title"

                                                        value={title}

                                                        maxLength={200}

                                                        disabled={blocked}

                                                        onChange={event =>

                                                            setTitle(
                                                                event.target.value
                                                            )
                                                        }

                                                        onKeyDown={event => {

                                                            if (
                                                                event.key === 'Escape' &&
                                                                !blocked
                                                            ) {

                                                                cancelRename()
                                                            }
                                                        }}

                                                        className="w-full rounded-lg
                                                            border border-[var(--border)]
                                                            bg-[var(--surface)]
                                                            px-2 py-2 text-xs"

                                                    />


                                                    <div className="flex
                                                        justify-end gap-2">

                                                        <button

                                                            type="button"

                                                            aria-label="Cancel rename"

                                                            title="Cancel rename"

                                                            onClick={cancelRename}

                                                            disabled={blocked}

                                                            className="rounded-lg p-2
                                                                hover:bg-[var(--surface-hover)]"
                                                        >

                                                            <X size={15} />

                                                        </button>


                                                        <button

                                                            type="submit"

                                                            aria-label="Save title"

                                                            title="Save title"

                                                            disabled={
                                                                blocked ||
                                                                !title.trim()
                                                            }

                                                            className="rounded-lg
                                                                bg-[var(--primary)]
                                                                p-2
                                                                text-[var(--primary-text)]
                                                                disabled:opacity-50"
                                                        >

                                                            <Check size={15} />

                                                        </button>

                                                    </div>

                                                </form>

                                            ) : (

                                                /* CONVERSATION ITEM */

                                                <div className="flex
                                                    items-start gap-0.5">


                                                    {/* OPEN CONVERSATION */}

                                                    <button

                                                        type="button"

                                                        disabled={blocked}

                                                        aria-current={
                                                            active
                                                                ? 'page'
                                                                : undefined
                                                        }

                                                        title={item.title}

                                                        onClick={() =>
                                                            onSelect(id)
                                                        }

                                                        className="flex min-w-0
                                                            flex-1 items-start
                                                            gap-2 rounded-lg
                                                            px-2 py-2.5
                                                            text-left
                                                            disabled:opacity-50"
                                                    >

                                                        <Icon

                                                            size={16}

                                                            className="mt-0.5
                                                                shrink-0
                                                                text-[var(--primary)]"

                                                        />


                                                        <div className="min-w-0
                                                            flex-1">


                                                            {/* FULL CONVERSATION TITLE */}

                                                            <p className="whitespace-normal
                                                                break-words
                                                                [overflow-wrap:anywhere]
                                                                text-xs font-semibold
                                                                leading-relaxed">

                                                                {item.title}

                                                            </p>


                                                            {/* INTELLIGENCE MODE */}

                                                            <p className="mt-0.5
                                                                whitespace-normal
                                                                break-words
                                                                text-[10px]
                                                                leading-relaxed
                                                                opacity-60">

                                                                {modeLabels[item.mode]}

                                                            </p>

                                                        </div>

                                                    </button>


                                                    {/* RENAME BUTTON */}

                                                    <button

                                                        type="button"

                                                        disabled={blocked}

                                                        title="Rename conversation"

                                                        aria-label={
                                                            `Rename ${item.title}`
                                                        }

                                                        onClick={() =>
                                                            startRename(item)
                                                        }

                                                        className="mt-1 shrink-0
                                                            rounded-lg p-1.5
                                                            opacity-60
                                                            hover:opacity-100
                                                            hover:bg-[var(--surface-hover)]
                                                            disabled:opacity-30"
                                                    >

                                                        <Pencil size={13} />

                                                    </button>


                                                    {/* DELETE BUTTON */}

                                                    <button

                                                        type="button"

                                                        disabled={blocked}

                                                        title="Delete conversation"

                                                        aria-label={
                                                            `Delete ${item.title}`
                                                        }

                                                        onClick={() =>
                                                            void handleDelete(item)
                                                        }

                                                        className="mt-1 shrink-0
                                                            rounded-lg p-1.5
                                                            text-[var(--danger)]
                                                            opacity-60
                                                            hover:opacity-100
                                                            hover:bg-[var(--surface-hover)]
                                                            disabled:opacity-30"
                                                    >

                                                        <Trash2 size={13} />

                                                    </button>

                                                </div>
                                            )}

                                        </div>
                                    )
                                })}

                            </section>
                        )
                    })
                )}

            </div>


            {/* HISTORY FOOTER */}

            <div className="border-t
                border-[var(--border)] pt-3
                text-center text-[10px]
                text-[var(--text-muted)]">

                {search.trim()

                    ? `${filtered.length} of ${conversations.length} conversations`

                    : `${conversations.length} saved conversations`
                }

            </div>

        </aside>
    )
}