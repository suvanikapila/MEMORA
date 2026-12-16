import {
    SlidersHorizontal,
    RotateCcw,
    Info,
} from 'lucide-react'

import type {
    ChatMode,
    ChatSettings,
} from '../../types/chat'

import { DEFAULT_CHAT_SETTINGS } from '../../lib/chatUtils'


interface RetrievalSettingsProps {

    mode: ChatMode

    settings: ChatSettings

    disabled?: boolean

    onChange: (
        changes: Partial<ChatSettings>
    ) => void
}


const SOURCE_OPTIONS = [

    { value: 'all', label: 'All memories' },

    { value: 'note', label: 'Notes' },

    { value: 'email', label: 'Emails' },

    { value: 'document', label: 'Documents' },

    { value: 'calendar', label: 'Calendar' },

    { value: 'task', label: 'Tasks' },

] as const


export default function RetrievalSettings({

    mode,

    settings,

    disabled = false,

    onChange,

}: RetrievalSettingsProps) {

    if (mode === 'agent') return null

    const isRAG = mode === 'rag'


    function resetSettings() {

        onChange({

            retrievalMode:
                DEFAULT_CHAT_SETTINGS.retrievalMode,

            useReranking:
                DEFAULT_CHAT_SETTINGS.useReranking,

            topK:
                DEFAULT_CHAT_SETTINGS.topK,

            minSimilarity:
                DEFAULT_CHAT_SETTINGS.minSimilarity,

            source:
                DEFAULT_CHAT_SETTINGS.source,
        })
    }


    return (

        <details className="memora-card p-4">

            <summary className="cursor-pointer
                text-sm font-semibold">

                <span className="inline-flex
                    items-center gap-2">

                    <SlidersHorizontal size={18} />

                    Retrieval settings

                </span>

            </summary>

            <fieldset
                disabled={disabled}
                className="mt-5 space-y-5
                disabled:opacity-60"
            >

                <div className="flex items-center
                    justify-between gap-3">

                    <p className="text-xs opacity-70">

                        Configure how MEMORA searches
                        your saved information.

                    </p>

                    <button
                        type="button"
                        onClick={resetSettings}
                        className="inline-flex shrink-0
                        items-center gap-1.5 rounded-lg
                        px-2 py-1 text-xs font-semibold
                        hover:bg-[var(--surface-secondary)]"
                    >

                        <RotateCcw size={14} />

                        Reset

                    </button>

                </div>


                {/* RETRIEVAL STRATEGY */}

                {isRAG && (

                    <section className="space-y-3">

                        <h3 className="text-sm font-semibold">

                            Retrieval strategy

                        </h3>

                        <div className="grid gap-3
                            sm:grid-cols-2">

                            <label
                                className={`cursor-pointer
                                rounded-xl border p-3
                                ${settings.retrievalMode ===
                                        'semantic'
                                        ? 'border-[var(--primary)] bg-[var(--surface-secondary)]'
                                        : 'border-[var(--border)]'
                                    }`}
                            >

                                <div className="flex
                                    items-center gap-2">

                                    <input
                                        type="radio"
                                        name="retrieval-strategy"
                                        checked={
                                            settings.retrievalMode ===
                                            'semantic'
                                        }
                                        onChange={() =>
                                            onChange({
                                                retrievalMode:
                                                    'semantic',
                                            })
                                        }
                                        className="accent-[#164a41]"
                                    />

                                    <span className="text-sm
                                        font-semibold">

                                        Semantic

                                    </span>

                                </div>

                                <p className="mt-2 text-xs
                                    leading-relaxed opacity-65">

                                    Finds related memories
                                    using embedding similarity.

                                </p>

                            </label>

                            <label
                                className={`cursor-pointer
                                rounded-xl border p-3
                                ${settings.retrievalMode ===
                                        'hybrid'
                                        ? 'border-[var(--primary)] bg-[var(--surface-secondary)]'
                                        : 'border-[var(--border)]'
                                    }`}
                            >

                                <div className="flex
                                    items-center gap-2">

                                    <input
                                        type="radio"
                                        name="retrieval-strategy"
                                        checked={
                                            settings.retrievalMode ===
                                            'hybrid'
                                        }
                                        onChange={() =>
                                            onChange({
                                                retrievalMode:
                                                    'hybrid',
                                            })
                                        }
                                        className="accent-[#164a41]"
                                    />

                                    <span className="text-sm
                                        font-semibold">

                                        Hybrid

                                    </span>

                                </div>

                                <p className="mt-2 text-xs
                                    leading-relaxed opacity-65">

                                    Combines semantic and
                                    keyword-based retrieval.

                                </p>

                            </label>

                        </div>

                    </section>

                )}


                {/* TOP-K */}

                <section className="space-y-2">

                    <div className="flex items-center
                        justify-between gap-3">

                        <label
                            htmlFor="retrieval-top-k"
                            className="text-sm font-semibold"
                        >

                            Maximum retrieved chunks

                        </label>

                        <span className="rounded-lg
                            bg-[var(--surface-secondary)]
                            px-3 py-1 text-sm font-semibold">

                            {settings.topK}

                        </span>

                    </div>

                    <input
                        id="retrieval-top-k"
                        type="range"
                        min={1}
                        max={20}
                        step={1}
                        value={settings.topK}
                        onChange={(event) =>
                            onChange({
                                topK: Number(
                                    event.target.value
                                ),
                            })
                        }
                        className="w-full
                        accent-[#164a41]"
                    />

                    <div className="flex justify-between
                        text-xs opacity-60">

                        <span>1</span>

                        <span>20</span>

                    </div>

                    <p className="text-xs
                        leading-relaxed opacity-65">

                        Higher values may retrieve more
                        information but can increase
                        processing time.

                    </p>

                </section>


                {/* SIMILARITY THRESHOLD */}

                <section className="space-y-2">

                    <div className="flex items-center
                        justify-between gap-3">

                        <label
                            htmlFor="retrieval-similarity"
                            className="text-sm font-semibold"
                        >

                            Minimum semantic similarity

                        </label>

                        <span className="rounded-lg
                            bg-[var(--surface-secondary)]
                            px-3 py-1 text-sm font-semibold">

                            {Math.round(
                                settings.minSimilarity * 100
                            )}%

                        </span>

                    </div>

                    <input
                        id="retrieval-similarity"
                        type="range"
                        min={0}
                        max={1}
                        step={0.05}
                        value={settings.minSimilarity}
                        onChange={(event) =>
                            onChange({
                                minSimilarity: Number(
                                    event.target.value
                                ),
                            })
                        }
                        className="w-full
                        accent-[#164a41]"
                    />

                    <div className="flex justify-between
                        text-xs opacity-60">

                        <span>Broader search</span>

                        <span>Stricter search</span>

                    </div>

                    <p className="text-xs
                        leading-relaxed opacity-65">

                        Higher thresholds exclude weaker
                        semantic matches. Similarity is
                        not a probability of correctness.

                    </p>

                    {isRAG &&
                        settings.retrievalMode ===
                        'hybrid' && (

                            <p className="text-xs
                                leading-relaxed opacity-65">

                                In hybrid retrieval, keyword
                                matches may also contribute
                                independently of this threshold.

                            </p>

                        )}

                </section>


                {/* CROSS-ENCODER RERANKING */}

                {isRAG && (

                    <section className="rounded-xl
                        border border-[var(--border)] p-3">

                        <label className="flex cursor-pointer
                            items-start gap-3">

                            <input
                                type="checkbox"
                                checked={
                                    settings.useReranking
                                }
                                onChange={(event) =>
                                    onChange({
                                        useReranking:
                                            event.target.checked,
                                    })
                                }
                                className="mt-1 h-4 w-4
                                accent-[#164a41]"
                            />

                            <div>

                                <p className="text-sm
                                    font-semibold">

                                    Enable cross-encoder reranking

                                </p>

                                <p className="mt-1 text-xs
                                    leading-relaxed opacity-65">

                                    Re-evaluate retrieved
                                    candidates for relevance
                                    before generating an answer.
                                    This may increase latency.

                                </p>

                            </div>

                        </label>

                    </section>

                )}


                {/* SOURCE FILTER */}

                <section className="space-y-2">

                    <label
                        htmlFor="retrieval-source"
                        className="text-sm font-semibold"
                    >

                        Memory source

                    </label>

                    <select
                        id="retrieval-source"
                        value={settings.source}
                        onChange={(event) => {

                            const selected =
                                SOURCE_OPTIONS.find(
                                    (option) =>
                                        option.value ===
                                        event.target.value
                                )

                            if (selected) {

                                onChange({
                                    source: selected.value,
                                })
                            }
                        }}
                        className="w-full rounded-xl
                        border border-[var(--border)]
                        bg-[var(--surface)] p-3 text-sm"
                    >

                        {SOURCE_OPTIONS.map((option) => (

                            <option
                                key={option.value}
                                value={option.value}
                            >

                                {option.label}

                            </option>

                        ))}

                    </select>

                </section>


                {/* INFORMATION */}

                <div className="flex items-start gap-2
                    rounded-xl bg-[var(--surface-secondary)]
                    p-3 text-xs leading-relaxed">

                    <Info
                        size={16}
                        className="mt-0.5 shrink-0"
                    />

                    <p>

                        Settings apply to your next request.
                        Resetting retrieval settings does
                        not change your external AI consent.

                    </p>

                </div>

            </fieldset>

        </details>
    )
}