
import { useEffect, useRef } from 'react'

import MemoryForm from './MemoryForm'

import { useCreateMemory } from '../../hooks/useMemories'
import { getApiError } from '../../services/api'

import type { MemoryInput } from '../../types/memory'

interface CaptureMemoryDialogProps {
    open: boolean
    onClose: () => void
    onCreated: (noteId: number) => void
}

export default function CaptureMemoryDialog({
    open,
    onClose,
    onCreated,
}: CaptureMemoryDialogProps) {

    const dialogRef = useRef<HTMLDialogElement>(null)

    const createMemory = useCreateMemory()

    useEffect(() => {

        const dialog = dialogRef.current

        if (!dialog) return

        if (open && !dialog.open) {
            dialog.showModal()
        }

        if (!open && dialog.open) {
            dialog.close()
        }

    }, [open])

    useEffect(() => {

        if (!open) return

        const previousOverflow =
            document.body.style.overflow

        document.body.style.overflow = 'hidden'

        return () => {
            document.body.style.overflow =
                previousOverflow
        }

    }, [open])

    function closeDialog() {

        if (createMemory.isPending) return

        createMemory.reset()

        onClose()
    }

    function handleSubmit(data: MemoryInput) {

        if (createMemory.isPending) return

        createMemory.mutate(data, {

            onSuccess: (memory) => {

                createMemory.reset()

                onCreated(memory.note_id)

            },

        })
    }

    return (
        <dialog
            ref={dialogRef}
            aria-label="Capture a memory"
            onCancel={(event) => {

                event.preventDefault()

                closeDialog()

            }}
            className="
                fixed inset-0 m-auto
                max-h-[90dvh]
                w-[calc(100%-2rem)]
                max-w-[680px]
                overflow-y-auto
                rounded-[28px]
                border border-[var(--border)]
                bg-[var(--surface)]
                p-0
                text-[var(--text-primary)]
                shadow-2xl
                backdrop:bg-black/50
                backdrop:backdrop-blur-sm
            "
        >

            {open && (

                <div className="p-5 sm:p-8">

                    <MemoryForm
                        isSaving={createMemory.isPending}
                        error={
                            createMemory.isError
                                ? getApiError(createMemory.error)
                                : null
                        }
                        onSubmit={handleSubmit}
                        onCancel={closeDialog}
                    />

                </div>

            )}

        </dialog>
    )
}
