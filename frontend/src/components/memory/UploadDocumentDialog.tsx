import { useEffect, useRef, useState } from 'react'
import { UploadCloud, FileText, X, LoaderCircle } from 'lucide-react'
import { useUploadDocument } from '../../hooks/useMemories'
import { getApiError } from '../../services/api'

interface Props {
    open: boolean
    onClose: () => void
    onCreated: (noteId: number) => void
}

const MAX_SIZE = 5 * 1024 * 1024

export default function UploadDocumentDialog({ open, onClose, onCreated }: Props) {
    const dialog = useRef<HTMLDialogElement>(null)
    const input = useRef<HTMLInputElement>(null)
    const [file, setFile] = useState<File | null>(null)
    const [error, setError] = useState('')
    const [progress, setProgress] = useState(0)
    const [dragging, setDragging] = useState(false)
    const upload = useUploadDocument()

    useEffect(() => {
        const element = dialog.current
        if (!element) return
        if (open && !element.open) element.showModal()
        if (!open && element.open) element.close()
        if (!open) return
        const previous = document.body.style.overflow
        document.body.style.overflow = 'hidden'
        return () => { document.body.style.overflow = previous }
    }, [open])

    function choose(next?: File) {
        if (!next || upload.isPending) return
        upload.reset()
        setFile(null)
        setProgress(0)
        setError('')
        if (!/\.(pdf|txt)$/i.test(next.name)) {
            setError('Choose a PDF or TXT document.')
        } else if (next.size > MAX_SIZE) {
            setError('The document must not exceed 5 MB.')
        } else if (!next.size) {
            setError('The document is empty.')
        } else {
            setFile(next)
        }
    }

    function close() {
        if (upload.isPending) return
        setFile(null)
        setError('')
        setProgress(0)
        setDragging(false)
        upload.reset()
        onClose()
    }

    function submit() {
        if (!file || upload.isPending) return
        setProgress(0)
        upload.mutate({ file, onProgress: setProgress }, {
            onSuccess: (memory) => {
                setFile(null)
                setError('')
                setProgress(0)
                onCreated(memory.note_id)
            },
        })
    }

    return (
        <dialog ref={dialog} aria-labelledby="upload-document-title"
            onCancel={event => { event.preventDefault(); close() }}
            className="m-auto max-h-[90dvh] w-[calc(100%-2rem)] max-w-xl overflow-y-auto rounded-3xl border border-[var(--border)] bg-[var(--surface)] p-6 text-[var(--text-primary)] shadow-2xl backdrop:bg-black/50 md:p-8">
            <div className="space-y-5">
                <header className="flex items-start justify-between gap-4">
                    <div>
                        <p className="memora-label">Grow your knowledge space</p>
                        <h2 id="upload-document-title" className="memora-heading mt-2 text-2xl">Upload a document</h2>
                        <p className="mt-2 text-sm text-[var(--text-secondary)]">Turn a PDF or text file into a searchable memory.</p>
                    </div>
                    <button type="button" aria-label="Close upload" disabled={upload.isPending} onClick={close} className="rounded-xl bg-[var(--surface-secondary)] p-3 disabled:opacity-50"><X size={20} /></button>
                </header>
                <input ref={input} type="file" accept=".pdf,.txt" className="hidden" disabled={upload.isPending} onChange={event => { choose(event.target.files?.[0]); event.target.value = '' }} />
                <button type="button" disabled={upload.isPending} onClick={() => input.current?.click()}
                    onDragOver={event => { event.preventDefault(); if (!upload.isPending) setDragging(true) }}
                    onDragLeave={() => setDragging(false)}
                    onDrop={event => { event.preventDefault(); setDragging(false); choose(event.dataTransfer.files[0]) }}
                    className={`flex w-full flex-col items-center gap-3 rounded-2xl border-2 border-dashed p-8 text-center transition-colors ${dragging ? 'border-[var(--primary)] bg-[var(--surface-hover)]' : 'border-[var(--border)] bg-[var(--background)]'}`}>
                    <span className="rounded-2xl bg-[#D5E88B] p-4 text-[#164A41]"><UploadCloud size={30} /></span>
                    <span className="font-bold">Drop your document here or browse files</span>
                    <span className="text-xs text-[var(--text-muted)]">PDF or TXT · Maximum 5 MB · One file at a time</span>
                </button>
                {file && <div className="flex items-center gap-3 rounded-xl bg-[var(--surface-secondary)] p-4"><FileText size={24} className="shrink-0" /><div className="min-w-0 flex-1"><p className="break-all text-sm font-bold">{file.name}</p><p className="text-xs text-[var(--text-muted)]">{(file.size / 1024).toFixed(1)} KB</p></div><button type="button" aria-label="Remove selected file" disabled={upload.isPending} onClick={() => { setFile(null); upload.reset() }}><X size={18} /></button></div>}
                {(error || upload.isError) && <p role="alert" className="text-sm text-[var(--danger)]">{error || getApiError(upload.error)}</p>}
                {upload.isPending && <div aria-live="polite" className="space-y-2"><p className="flex items-center gap-2 text-sm"><LoaderCircle size={18} className="animate-spin" />{progress === 100 ? 'Extracting and saving your document…' : `Uploading document… ${progress}%`}</p><progress className="w-full" max={100} value={progress} /></div>}
                <p className="rounded-xl bg-[var(--surface-secondary)] p-4 text-xs text-[var(--text-secondary)]">Text is extracted and stored in MEMORA. Automatic AI indexing may process the extracted text externally if enabled. Scanned PDFs without selectable text are not supported.</p>
                <footer className="flex justify-end gap-3"><button type="button" disabled={upload.isPending} onClick={close} className="rounded-xl border border-[var(--border)] px-5 py-3 text-sm font-bold disabled:opacity-50">Cancel</button><button type="button" disabled={!file || upload.isPending} onClick={submit} className="rounded-xl bg-[var(--primary)] px-5 py-3 text-sm font-bold text-[var(--primary-text)] disabled:opacity-50">{upload.isPending ? 'Importing…' : 'Import document'}</button></footer>
            </div>
        </dialog>
    )
}
