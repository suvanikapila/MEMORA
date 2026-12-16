import {
    useEffect,
    useRef,
    useState,
} from 'react'

import {
    useLocation,
    useSearchParams,
} from 'react-router-dom'

import {
    Info,
    RefreshCw,
    LoaderCircle,
    AlertCircle,
    Database,
    PanelLeftOpen,
} from 'lucide-react'

import ChatHeader from '../components/chat/ChatHeader'
import ChatWelcome from '../components/chat/ChatWelcome'
import ChatComposer from '../components/chat/ChatComposer'
import ChatBubble from '../components/chat/ChatBubble'
import RetrievalSettings from '../components/chat/RetrievalSettings'
import ConversationSidebar from '../components/chat/ConversationSidebar'

import { useConversation } from '../hooks/useConversation'
import { useConversationHistory } from '../hooks/useConversationHistory'

import { useAuth } from '../context/AuthContext'

import { getApiError } from '../services/api'

import type { ChatMode } from '../types/chat'


interface SuggestedPrompt {
    text: string
    id: number
}


// ==========================================
// ACCOUNT-ISOLATED CHAT WORKSPACE
// ==========================================

export default function AskPage() {

    const { user } = useAuth()

    return (
        <AskWorkspace
            key={user?.user_id ?? 'anonymous'}
        />
    )
}


function AskWorkspace() {

    const { user } = useAuth()

    const location = useLocation()

    const [searchParams, setSearchParams] =
        useSearchParams()


    // ==========================================
    // INITIAL QUESTION
    // ==========================================

    const initialQuestion =

        searchParams.get('conversation')

            ? ''

            : (
                searchParams.get('q') ||

                (
                    typeof location.state?.initialQuestion
                        === 'string'

                        ? location.state.initialQuestion

                        : ''
                )
            )


    const [suggestedPrompt, setSuggestedPrompt] =
        useState<SuggestedPrompt | null>(

            () => initialQuestion

                ? {
                    text: initialQuestion,
                    id: Date.now(),
                }

                : null
        )


    // ==========================================
    // WORKSPACE STATE
    // ==========================================

    const [historyOpen, setHistoryOpen] =
        useState(
            () => window.innerWidth >= 1280
        )


    const bottomRef =
        useRef<HTMLDivElement>(null)


    // ==========================================
    // CONVERSATION CONTROLLER
    // ==========================================

    const {

        conversation,

        messages,

        mode,

        persistedId,

        settings,

        isSending,

        isLoading,

        isServerProcessing,

        needsRefresh,

        error,

        pendingRequest,

        hasPendingRequest,

        canRetry,

        retryPendingRequest,

        discardPendingRequest,

        sendMessage,

        stopResponse,

        refreshConversation,

        newConversation,

        changeMode,

        updateSettings,

        clearError,

    } = useConversation()


    // ==========================================
    // CONVERSATION HISTORY CONTROLLER
    // ==========================================

    const {

        conversations,

        isLoading: historyLoading,

        isRefreshing: historyRefreshing,

        isMutating,

        error: historyError,

        refresh: refreshHistory,

        renameConversation,

        deleteConversation,

    } = useConversationHistory()


    // ==========================================
    // DERIVED WORKSPACE STATE
    // ==========================================

    const hasMessages =
        messages.length > 0


    const inputBlocked =

        isLoading ||

        isServerProcessing ||

        needsRefresh ||

        hasPendingRequest


    const navigationBlocked =

        isSending ||

        isLoading ||

        isMutating


    // ==========================================
    // REFRESH SIDEBAR ON SERVER STATE CHANGES
    // ==========================================

    useEffect(() => {

        if (
            persistedId &&
            !isSending &&
            !isLoading
        ) {

            void refreshHistory()
        }

    }, [
        persistedId,
        conversation.updatedAt,
        isSending,
        isLoading,
        refreshHistory,
    ])


    // ==========================================
    // SCROLL TO LATEST MESSAGE
    // ==========================================

    useEffect(() => {

        if (!hasMessages) return

        bottomRef.current?.scrollIntoView({

            behavior: 'instant',

            block: 'end',
        })

    }, [messages, hasMessages])


    // ==========================================
    // RESPONSIVE HISTORY SIDEBAR
    // ==========================================

    function closeHistoryOnSmallScreen() {

        if (window.innerWidth < 1280) {

            setHistoryOpen(false)
        }
    }


    // ==========================================
    // START NEW CONVERSATION
    // ==========================================

    function handleNewConversation() {

        if (navigationBlocked) return

        setSuggestedPrompt(null)

        newConversation()

        closeHistoryOnSmallScreen()
    }


    // ==========================================
    // SWITCH INTELLIGENCE MODE
    // ==========================================

    function handleModeChange(nextMode: ChatMode) {

        if (
            navigationBlocked ||
            nextMode === mode
        ) return

        setSuggestedPrompt(null)

        changeMode(nextMode)
    }


    // ==========================================
    // OPEN SAVED CONVERSATION
    // ==========================================

    function handleSelectConversation(id: string) {

        if (navigationBlocked) return

        setSuggestedPrompt(null)

        closeHistoryOnSmallScreen()

        if (id === persistedId) return

        setSearchParams(previous => {

            const next =
                new URLSearchParams(previous)

            next.set('conversation', id)

            next.delete('q')

            return next

        }, {
            replace: true,
        })
    }


    // ==========================================
    // RENAME SAVED CONVERSATION
    // ==========================================

    async function handleRenameConversation(
        id: string,
        title: string,
    ) {

        await renameConversation({
            id,
            title,
        })

        if (id === persistedId) {

            await refreshConversation()
        }
    }


    // ==========================================
    // DELETE SAVED CONVERSATION
    // ==========================================

    async function handleDeleteConversation(
        id: string,
    ) {

        await deleteConversation(id)

        if (
            id === persistedId ||
            id === searchParams.get('conversation')
        ) {

            setSuggestedPrompt(null)

            newConversation()
        }
    }


    // ==========================================
    // SELECT SUGGESTED PROMPT
    // ==========================================

    function handlePromptSelect(prompt: string) {

        if (
            inputBlocked ||
            navigationBlocked
        ) return

        clearError()

        setSuggestedPrompt({

            text: prompt,

            id: Date.now(),
        })
    }


    // ==========================================
    // SEND NEW MESSAGE
    // ==========================================

    function handleSend(message: string) {

        if (
            inputBlocked ||
            navigationBlocked
        ) return

        setSuggestedPrompt(null)

        void sendMessage(message)
    }


    // ==========================================
    // RENDER WORKSPACE
    // ==========================================

    return (

        <main className="mx-auto w-full
            max-w-[1600px] space-y-5">


            {/* ==================================
                PAGE HEADER
            ================================== */}

            <ChatHeader

                mode={mode}

                isSending={navigationBlocked}

                onModeChange={handleModeChange}

                onNewConversation={
                    handleNewConversation
                }

            />


            {/* ==================================
                HISTORY TOGGLE
            ================================== */}

            {!historyOpen && (

                <button
                    type="button"

                    onClick={() =>
                        setHistoryOpen(true)
                    }

                    className="flex items-center gap-2
                        rounded-xl border border-[var(--border)]
                        bg-[var(--surface)] px-4 py-2
                        text-sm font-medium"
                >

                    <PanelLeftOpen size={17} />

                    Chat history

                    <span className="text-xs opacity-60">

                        ({conversations.length})

                    </span>

                </button>
            )}


            {/* ==================================
                CHAT WORKSPACE GRID
            ================================== */}

            <div className={`grid items-start gap-5
                ${historyOpen
                    ? 'grid-cols-1 xl:grid-cols-[310px_minmax(0,1fr)]'
                    : 'grid-cols-1'
                }`}>


                {/* ==============================
                    CONVERSATION HISTORY
                ============================== */}

                {historyOpen && (

                    <ConversationSidebar

                        conversations={conversations}

                        activeId={persistedId}

                        isLoading={historyLoading}

                        isRefreshing={historyRefreshing}

                        isMutating={isMutating}

                        disabled={
                            isSending || isLoading
                        }

                        error={
                            historyError
                                ? getApiError(historyError)
                                : null
                        }

                        onSelect={
                            handleSelectConversation
                        }

                        onNew={
                            handleNewConversation
                        }

                        onRename={
                            handleRenameConversation
                        }

                        onDelete={
                            handleDeleteConversation
                        }

                        onRefresh={() =>
                            void refreshHistory()
                        }

                        onClose={() =>
                            setHistoryOpen(false)
                        }

                    />
                )}


                {/* ==============================
                    MAIN CHAT PANEL
                ============================== */}

                <div className="flex min-h-[65dvh]
                    min-w-0 flex-col gap-5">


                    {/* ==========================
                        PERSISTENCE STATUS
                    ========================== */}

                    <div className="flex flex-wrap
                        items-center justify-between
                        gap-3 text-xs opacity-75">

                        <div className="flex
                            items-center gap-2">

                            <Database size={15} />

                            <span>

                                {persistedId

                                    ? 'Saved conversation'

                                    : 'New conversation'
                                }

                            </span>

                        </div>


                        {(
                            persistedId ||
                            searchParams.get('conversation')
                        ) && (

                                <button
                                    type="button"

                                    disabled={navigationBlocked}

                                    onClick={() =>
                                        void refreshConversation()
                                    }

                                    className="flex items-center
                                    gap-2 rounded-lg border
                                    border-[var(--border)]
                                    px-3 py-2
                                    disabled:cursor-not-allowed
                                    disabled:opacity-50"
                                >

                                    <RefreshCw

                                        size={14}

                                        className={
                                            isLoading
                                                ? 'animate-spin'
                                                : ''
                                        }

                                    />

                                    Refresh conversation

                                </button>
                            )}

                    </div>


                    {/* ==========================
                        MODE INFORMATION
                    ========================== */}

                    <div className="flex items-start
                        gap-3 rounded-xl border
                        border-[var(--border)]
                        bg-[var(--surface)] p-3">

                        <Info
                            size={18}
                            className="mt-0.5 shrink-0
                                opacity-70"
                        />

                        <p className="text-xs
                            leading-relaxed opacity-75">

                            {mode === 'agent' && (

                                'AI Assistant recalls information, answers questions and prepares actions using recent conversation context. Proposed actions require explicit approval.'

                            )}

                            {mode === 'rag' && (

                                'Ask My Memories generates answers grounded in your saved information, with supporting evidence and contextual follow-up questions.'

                            )}

                            {mode === 'semantic' && (

                                'Semantic Search retrieves relevant memory chunks using embedding similarity without generating a synthesized answer.'

                            )}

                        </p>

                    </div>


                    {/* ==========================
                        RETRIEVAL SETTINGS
                    ========================== */}

                    {mode !== 'agent' && (

                        <RetrievalSettings

                            mode={mode}

                            settings={settings}

                            disabled={
                                isSending ||
                                inputBlocked ||
                                isMutating
                            }

                            onChange={updateSettings}

                        />
                    )}


                    {/* ==========================
                        SERVER PROCESSING STATUS
                    ========================== */}

                    {isServerProcessing && (

                        <div className="flex items-start
                            gap-3 rounded-xl border
                            border-[var(--border)]
                            bg-[var(--surface)] p-4">

                            <LoaderCircle
                                size={18}
                                className="mt-0.5
                                    shrink-0 animate-spin"
                            />

                            <div className="space-y-1">

                                <p className="text-sm
                                    font-semibold">

                                    Response is being processed

                                </p>

                                <p className="text-xs
                                    leading-relaxed opacity-70">

                                    Refresh the conversation to
                                    check whether the server
                                    has completed this response.

                                </p>

                            </div>

                        </div>
                    )}


                    {/* ==========================
                        SYNCHRONIZATION WARNING
                    ========================== */}

                    {needsRefresh &&
                        !hasPendingRequest &&
                        !isSending && (

                            <div className="flex items-start
                                gap-3 rounded-xl border
                                border-amber-500/30
                                bg-amber-500/5 p-4">

                                <AlertCircle
                                    size={18}
                                    className="mt-0.5 shrink-0
                                        text-amber-600"
                                />

                                <div className="space-y-1">

                                    <p className="text-sm
                                        font-semibold">

                                        Conversation needs synchronization

                                    </p>

                                    <p className="text-xs
                                        leading-relaxed opacity-75">

                                        Refresh this conversation
                                        before sending another message.

                                    </p>

                                </div>

                            </div>
                        )}


                    {/* ==========================
                        PENDING REQUEST RECOVERY
                    ========================== */}

                    {hasPendingRequest &&
                        pendingRequest &&
                        !isSending && (

                            <div
                                role="region"
                                aria-label="Pending request recovery"
                                className="space-y-4 rounded-2xl
                                    border border-amber-500/30
                                    bg-amber-500/5 p-4"
                            >

                                <div className="flex
                                    items-start gap-3">

                                    <AlertCircle
                                        size={20}
                                        className="mt-0.5 shrink-0
                                            text-amber-600"
                                    />

                                    <div className="min-w-0
                                        flex-1 space-y-2">

                                        <p className="text-sm
                                            font-semibold">

                                            Previous request needs confirmation

                                        </p>

                                        <p className="text-xs
                                            leading-relaxed opacity-75">

                                            MEMORA has retained the original
                                            request identifier. Retrying will
                                            recover the saved response if it
                                            already exists, rather than
                                            process the same request twice.

                                        </p>


                                        {/* ORIGINAL MESSAGE */}

                                        <div className="rounded-lg
                                            border border-[var(--border)]
                                            bg-[var(--surface)] p-3">

                                            <p className="mb-1 text-xs
                                                font-medium opacity-60">

                                                Original message

                                            </p>

                                            <p className="whitespace-pre-wrap
                                                break-words text-sm
                                                [overflow-wrap:anywhere]">

                                                {pendingRequest.payload.message}

                                            </p>

                                        </div>

                                    </div>

                                </div>


                                {/* EXTERNAL AI CONSENT */}

                                <label className="flex
                                    items-start gap-2 text-xs
                                    leading-relaxed">

                                    <input
                                        type="checkbox"

                                        checked={
                                            settings.allowExternalProcessing
                                        }

                                        onChange={event =>
                                            updateSettings({
                                                allowExternalProcessing:
                                                    event.target.checked,
                                            })
                                        }

                                        disabled={navigationBlocked}

                                        className="mt-0.5"
                                    />

                                    <span>

                                        Allow external AI processing
                                        for this retry.

                                    </span>

                                </label>


                                {/* ACTIVE SERVER REQUEST */}

                                {isServerProcessing && (

                                    <div className="flex
                                        items-start gap-2
                                        text-xs opacity-75">

                                        <LoaderCircle
                                            size={15}
                                            className="mt-0.5
                                                shrink-0 animate-spin"
                                        />

                                        <p>

                                            The server is still processing a
                                            response. Check its status
                                            before retrying.

                                        </p>

                                    </div>
                                )}


                                {/* RECOVERY ACTIONS */}

                                <div className="flex
                                    flex-wrap gap-2">


                                    {/* SAFE RETRY */}

                                    <button
                                        type="button"

                                        disabled={
                                            !canRetry ||
                                            navigationBlocked
                                        }

                                        onClick={() =>
                                            void retryPendingRequest()
                                        }

                                        className="flex items-center gap-2
                                            rounded-xl bg-[var(--primary)]
                                            px-4 py-2.5 text-sm font-semibold
                                            text-[var(--primary-text)]
                                            disabled:cursor-not-allowed
                                            disabled:opacity-50"
                                    >

                                        <RefreshCw size={16} />

                                        Retry safely

                                    </button>


                                    {/* CHECK SERVER STATUS */}

                                    <button
                                        type="button"

                                        disabled={navigationBlocked}

                                        onClick={() =>
                                            void refreshConversation()
                                        }

                                        className="rounded-xl border
                                            border-[var(--border)]
                                            px-4 py-2.5 text-sm
                                            disabled:cursor-not-allowed
                                            disabled:opacity-50"
                                    >

                                        Check status

                                    </button>


                                    {/* DISCARD LOCAL RETRY */}

                                    <button
                                        type="button"

                                        disabled={navigationBlocked}

                                        onClick={discardPendingRequest}

                                        className="rounded-xl
                                            px-4 py-2.5 text-sm
                                            opacity-70
                                            hover:opacity-100
                                            disabled:cursor-not-allowed
                                            disabled:opacity-50"
                                    >

                                        Discard retry

                                    </button>

                                </div>


                                {/* RECOVERY SAFETY INFORMATION */}

                                <p className="text-xs
                                    leading-relaxed opacity-60">

                                    Retrying reuses the original request.
                                    Discarding the retry does not cancel
                                    server processing or pending actions.

                                </p>

                            </div>
                        )}


                    {/* ==========================
                        CHAT MESSAGES
                    ========================== */}

                    <section
                        aria-label="Conversation"
                        className="flex min-w-0
                            flex-1 flex-col"
                    >

                        {isLoading ? (

                            <div className="flex min-h-60
                                items-center justify-center
                                gap-3">

                                <LoaderCircle
                                    size={24}
                                    className="animate-spin
                                        opacity-70"
                                />

                                <p className="text-sm opacity-70">

                                    Loading conversation...

                                </p>

                            </div>

                        ) : !hasMessages ? (

                            <ChatWelcome

                                mode={mode}

                                displayName={
                                    user?.full_name || undefined
                                }

                                onPromptSelect={
                                    handlePromptSelect
                                }

                                disabled={
                                    isSending ||
                                    inputBlocked ||
                                    isMutating
                                }

                            />

                        ) : (

                            <div
                                role="log"
                                aria-label="Chat messages"
                                aria-live="polite"
                                className="min-w-0 space-y-7 py-5"
                            >


                                {/* CONVERSATION TITLE */}

                                <div className="text-center">

                                    <span className="inline-block
                                        max-w-full break-words
                                        rounded-full
                                        bg-[var(--surface-secondary)]
                                        px-4 py-2 text-xs opacity-75">

                                        {conversation.title}

                                    </span>

                                </div>


                                {/* MESSAGE BUBBLES */}

                                {messages.map(message => (

                                    <ChatBubble

                                        key={message.id}

                                        message={message}

                                    />
                                ))}


                                {/* RETRY PROCESSING INDICATOR */}

                                {isSending &&
                                    hasPendingRequest &&
                                    !messages.some(
                                        message =>
                                            message.status === 'sending'
                                    ) && (

                                        <div className="flex
                                            items-center gap-3
                                            rounded-xl border
                                            border-[var(--border)]
                                            bg-[var(--surface)] p-4">

                                            <LoaderCircle
                                                size={18}
                                                className="shrink-0
                                                    animate-spin opacity-70"
                                            />

                                            <p className="text-sm
                                                opacity-75">

                                                Resolving your previous request...

                                            </p>

                                        </div>
                                    )}


                                <div ref={bottomRef} />

                            </div>
                        )}

                    </section>


                    {/* ==========================
                        MESSAGE COMPOSER
                    ========================== */}

                    <section
                        aria-label="Message composer"
                        className="min-w-0 space-y-3
                            bg-[var(--background)] pb-5 pt-3"
                    >

                        {(inputBlocked || isMutating) &&
                            !isSending ? (

                            <div className="rounded-xl
                                    border border-[var(--border)]
                                    bg-[var(--surface)] p-4">

                                <p className="text-sm opacity-75">

                                    {isLoading

                                        ? 'Loading your saved conversation...'

                                        : isMutating

                                            ? 'Updating conversation history...'

                                            : hasPendingRequest

                                                ? 'Resolve the previous request before sending another message.'

                                                : isServerProcessing

                                                    ? 'The server is processing your previous message. Refresh to check its status.'

                                                    : 'Refresh the conversation before sending another message.'
                                    }

                                </p>


                                {/* REQUEST ERROR */}

                                {error && (

                                    <p
                                        role="alert"
                                        className="mt-2 text-xs
                                                text-[var(--danger)]"
                                    >

                                        {error}

                                    </p>
                                )}

                            </div>

                        ) : (

                            <ChatComposer

                                key={conversation.id}

                                mode={mode}

                                isSending={isSending}

                                allowExternalProcessing={
                                    settings.allowExternalProcessing
                                }

                                onConsentChange={allowed =>
                                    updateSettings({
                                        allowExternalProcessing:
                                            allowed,
                                    })
                                }

                                onSend={handleSend}

                                onStop={stopResponse}

                                error={error}

                                suggestedPrompt={
                                    suggestedPrompt
                                }

                            />
                        )}

                    </section>

                </div>

            </div>

        </main>
    )
}